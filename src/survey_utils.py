"""Design-based helpers for analysing the Malawi IHPS 2024 (IHPS5) household data.

The IHPS is a stratified, clustered sample: enumeration areas (EAs) are the
primary sampling units (PSUs) and ``strata`` are region x urban/rural at
baseline. Point estimates use the cross-sectional weight ``wt_cross``; standard
errors use Taylor-series linearisation with EAs as PSUs within strata
(with-replacement approximation), which is what Stata's ``svy:`` would do.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


# --------------------------------------------------------------------------
# Basic weighted statistics
# --------------------------------------------------------------------------
def wmean(x, w):
    x = np.asarray(x, dtype=float)
    w = np.asarray(w, dtype=float)
    m = ~np.isnan(x) & ~np.isnan(w)
    return np.sum(x[m] * w[m]) / np.sum(w[m]) if m.any() else np.nan


def wquantile(x, w, q):
    """Weighted quantile(s) using the cumulative-weight definition."""
    x = np.asarray(x, dtype=float)
    w = np.asarray(w, dtype=float)
    m = ~np.isnan(x) & ~np.isnan(w)
    x, w = x[m], w[m]
    order = np.argsort(x)
    x, w = x[order], w[order]
    cw = (np.cumsum(w) - 0.5 * w) / np.sum(w)
    return np.interp(q, cw, x)


def wquantile_groups(x, w, n=5, labels=None):
    """Assign weighted n-tiles (e.g. quintiles) so each group holds ~1/n of the weighted population."""
    x = pd.Series(x, dtype=float)
    cuts = wquantile(x.values, np.asarray(w, dtype=float), np.linspace(0, 1, n + 1)[1:-1])
    groups = np.searchsorted(cuts, x.values, side="right") + 1
    out = pd.Series(groups, index=x.index, dtype="float")
    out[x.isna()] = np.nan
    if labels is not None:
        out = out.map(dict(zip(range(1, n + 1), labels)))
    return out


# --------------------------------------------------------------------------
# Design-based mean / proportion with linearised standard errors
# --------------------------------------------------------------------------
def svy_mean(df, var, weight="wt_cross", psu="ea_id", strata="strata"):
    """Weighted mean of ``var`` with a linearised SE (ratio estimator).

    Returns a dict with estimate, se, 95% CI, unweighted n and the design effect.
    """
    d = df[[var, weight, psu, strata]].dropna()
    y = d[var].astype(float).values
    w = d[weight].astype(float).values
    W = w.sum()
    est = np.sum(w * y) / W
    # influence values of the ratio estimator
    z = w * (y - est) / W
    zt = pd.DataFrame({"z": z, "psu": d[psu].values, "h": d[strata].values})
    psu_tot = zt.groupby(["h", "psu"])["z"].sum().reset_index()
    var_est = 0.0
    for _, g in psu_tot.groupby("h"):
        nh = len(g)
        if nh > 1:
            var_est += nh / (nh - 1) * np.sum((g["z"] - g["z"].mean()) ** 2)
    se = np.sqrt(var_est)
    # design effect relative to a simple random sample of the same size
    srs_var = np.var(y, ddof=1) / len(y) if len(y) > 1 else np.nan
    deff = var_est / srs_var if srs_var and srs_var > 0 else np.nan
    return {
        "estimate": est,
        "se": se,
        "ci_low": est - 1.96 * se,
        "ci_high": est + 1.96 * se,
        "n": len(d),
        "deff": deff,
    }


def svy_table(df, var, by=None, weight="wt_cross", psu="ea_id", strata="strata", scale=100):
    """Design-based means of ``var`` overall and by one grouping variable.

    The SE for a sub-population is computed on the full design (domain estimation),
    so that strata/PSUs with no members of the domain still count.
    """
    rows = []
    groups = [("All", df.index)]
    if by is not None:
        groups += [(k, g.index) for k, g in df.groupby(by, observed=True)]
    for name, idx in groups:
        dom = df.copy()
        # domain estimation: zero weight outside the domain keeps the full design
        dom["_w"] = np.where(dom.index.isin(idx), dom[weight], 0.0)
        dom = dom[dom[var].notna() | ~dom.index.isin(idx)].copy()
        dom[var] = dom[var].fillna(0)
        r = _svy_domain(dom, var, "_w", psu, strata)
        r["n"] = int(df.loc[idx, var].notna().sum())
        rows.append({"group": name, **r})
    out = pd.DataFrame(rows).set_index("group")
    for c in ["estimate", "se", "ci_low", "ci_high"]:
        out[c] = out[c] * scale
    return out


def _svy_domain(d, var, weight, psu, strata):
    y = d[var].astype(float).values
    w = d[weight].astype(float).values
    W = w.sum()
    est = np.sum(w * y) / W
    z = w * (y - est) / W
    zt = pd.DataFrame({"z": z, "psu": d[psu].values, "h": d[strata].values})
    psu_tot = zt.groupby(["h", "psu"])["z"].sum().reset_index()
    v = 0.0
    for _, g in psu_tot.groupby("h"):
        nh = len(g)
        if nh > 1:
            v += nh / (nh - 1) * np.sum((g["z"] - g["z"].mean()) ** 2)
    se = np.sqrt(v)
    return {"estimate": est, "se": se, "ci_low": est - 1.96 * se, "ci_high": est + 1.96 * se}


def svy_distribution(df, cat, by=None, weight="wt_cross", psu="ea_id", strata="strata"):
    """Weighted percentage distribution of a categorical variable (with SEs)."""
    levels = [l for l in pd.Series(df[cat]).dropna().unique()]
    frames = []
    for lev in levels:
        tmp = df.copy()
        tmp["_ind"] = (tmp[cat] == lev).astype(float)
        tmp.loc[tmp[cat].isna(), "_ind"] = np.nan
        t = svy_table(tmp, "_ind", by=by, weight=weight, psu=psu, strata=strata)
        t["category"] = lev
        frames.append(t.reset_index())
    return pd.concat(frames, ignore_index=True)


# --------------------------------------------------------------------------
# Inequality of access
# --------------------------------------------------------------------------
def concentration_index(y, rank_var, w):
    """Weighted concentration index of a (binary or continuous) outcome y
    ranked by ``rank_var`` (e.g. a welfare index). Positive = pro-rich.

    Uses the 'convenient covariance' formula: C = 2 cov_w(y, R) / mean_w(y),
    where R is the weighted fractional rank.
    """
    d = pd.DataFrame({"y": y, "r": rank_var, "w": w}).dropna().sort_values("r")
    wn = d["w"] / d["w"].sum()
    R = wn.cumsum() - 0.5 * wn
    mu = np.sum(wn * d["y"])
    cov = np.sum(wn * (d["y"] - mu) * (R - np.sum(wn * R)))
    return 2 * cov / mu


def concentration_curve(y, rank_var, w, points=101):
    d = pd.DataFrame({"y": y, "r": rank_var, "w": w}).dropna().sort_values("r")
    cw = d["w"].cumsum() / d["w"].sum()
    cy = (d["y"] * d["w"]).cumsum() / (d["y"] * d["w"]).sum()
    grid = np.linspace(0, 1, points)
    return grid, np.interp(grid, np.r_[0, cw.values], np.r_[0, cy.values])


# --------------------------------------------------------------------------
# Misc
# --------------------------------------------------------------------------
def winsorize(s, lower=0.01, upper=0.99):
    lo, hi = s.quantile([lower, upper])
    return s.clip(lo, hi)


def icc_binary(y, cluster):
    """One-way ANOVA estimator of the intra-cluster correlation for a binary outcome."""
    d = pd.DataFrame({"y": y, "c": cluster}).dropna()
    k = d.groupby("c").size()
    n = len(d)
    g = len(k)
    n0 = (n - np.sum(k**2) / n) / (g - 1)
    grand = d["y"].mean()
    msb = np.sum(k * (d.groupby("c")["y"].mean() - grand) ** 2) / (g - 1)
    msw = np.sum((d["y"] - d.groupby("c")["y"].transform("mean")) ** 2) / (n - g)
    return (msb - msw) / (msb + (n0 - 1) * msw)
