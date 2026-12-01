# Methodology Plan

## Clean Cooking Access in Malawi: Patterns, Determinants, Burdens and Targeting
### Evidence from the Fifth Integrated Household Panel Survey (IHPS5, 2024)

| | |
|---|---|
| **Data** | National Statistical Office (NSO) & World Bank LSMS, *Malawi IHPS 2024 (IHPS-V), v01*, CSV release (`MWI_2024_IHPS-V_v01_M_CSV.zip`) |
| **Unit of analysis** | Household (n = 2,763), plus person-level files for time use and health (n ≈ 9,600–10,500) |
| **Software** | Python 3.11+: `pandas`, `numpy`, `statsmodels`, `scikit-learn`, `scipy`, `matplotlib`, `seaborn`; `jupyter` for the analysis notebook |
| **Implementation** | `notebooks/cooking_access_analysis.ipynb` (analysis) · `src/survey_utils.py` (design-based estimators) |

---

## 1. Purpose and research questions

The project produces evidence to guide the design of a **cooking-energy access project** in Malawi.
The IHPS5 report shows that 98% of households still cook with solid fuels. It does not explain
*why*, it does not show *who* bears the costs, and it does not say *where* an intervention would work.
This plan addresses those gaps with four research questions.

| # | Research question | Main method | Output |
|---|---|---|---|
| RQ1 | How unequal is access to cleaner cooking fuels across welfare, location and household-head characteristics? | Design-based estimation; concentration index | Fuel-mix tables with 95% CIs; energy-ladder plot; concentration curves |
| RQ2 | Which household and community factors predict cooking with gathered biomass, purchased firewood, charcoal or electricity/LPG? | Multinomial logit (MNL) + binary logit; ML benchmark | Relative-risk ratios, average marginal effects (AMEs), diagnostics |
| RQ3 | What time, money and health burdens are associated with polluting fuels, and who bears them? | Person-level weighted means; budget shares; person-level logit | Time burden by sex/age; fuel budget shares; odds ratios |
| RQ4 | Which segments should a cooking project target first, and is e-cooking affordable for grid-connected charcoal users? | Rule-based segmentation; break-even tariff analysis | Segment sizes (households nationally); EPC break-even curves |

**Objectives (checkable):**
1. Estimate the national, urban and rural fuel mix with 95% confidence intervals. Reproduce the NSO's
   published 2024 figures to within 0.1 percentage points (pp), and report concentration indices for
   clean and transitional fuels.
2. Estimate a multinomial model of fuel choice that passes the stated diagnostics (VIF < 5, IIA test,
   calibration). Report AMEs, with cluster-robust standard errors (SEs), for every covariate.
3. Quantify the daily fuel-collection time by sex and age, and cooking-fuel spending as a share of cash
   expenditure by fuel and area. Test whether fuel type is associated with respiratory symptoms.
4. Divide all households into mutually exclusive intervention segments, size each one nationally, and
   estimate the share of grid-connected charcoal buyers for whom an electric pressure cooker (EPC) is
   cheaper across a range of tariffs.

---

## 2. Data

### 2.1 Source and access
- **Survey:** IHPS5, fielded July 2024 to January 2025 by the NSO with World Bank LSMS support. Computer-assisted
  personal interviewing (CAPI) on Survey Solutions.
- **Access:** World Bank Microdata Library (https://microdata.worldbank.org/) or the NSO website
  (https://www.nsomalawi.mw/), after accepting a data-access agreement. Under that agreement users must
  **cite the NSO**, **send copies of outputs to the NSO**, and **not pass the data to third parties**.
  For this reason the raw and processed microdata are excluded from version control (`.gitignore`).
  `data/README.md` explains how to obtain them.
- **Documentation used:** the Basic Information Document (BID), the IHPS5 main report, the household,
  agriculture, fisheries and community questionnaires, and the household and agriculture enumerator manuals.

### 2.2 Sample design (from the BID and report)
- Stratified two-stage cluster sample. **102 enumeration areas (EAs)** are the primary sampling units
  (PSUs), in **6 strata** (region × urban/rural at baseline).
- 2024 is a **partial refresh**: 50% of the 102 baseline EAs were retired and replaced. The 2,763 households
  are 1,948 *panel-retained* households (tracked from 2010, including split-offs) and 815 *refreshed*
  households.
- Weights: `wt_cross` (cross-sectional, calibrated) is used for all 2024 estimates. `wt_long`
  (longitudinal) is reserved for future panel work. The sum of `wt_cross` is about 4.93 million households.
- Precision: weight CV = 1.13, so the Kish weighting design effect is about 2.3. With clustering, the overall design effects for
  fuel shares are about 6–7. The effective sample size is therefore far below 2,763, and **design-based SEs are essential**.

### 2.3 Modules and variables

| Concept | Module / variable | Construction |
|---|---|---|
| **Main cooking fuel (outcome)** | F12 | 4 categories: *Gathered biomass* (1 collected firewood, 7 crop residue, 8 sawdust, 9 dung); *Purchased firewood* (2); *Charcoal* (6); *Electricity/LPG* (4, 5; 3 paraffin has no cases) |
| Binary outcomes | F12 | `clean` = electricity/LPG; `charcoal_plus` = charcoal or cleaner; `solid` (report definition) for validation |
| Firewood use and collection | F13–F18 | F15 source; F16 walk time (see §4.2 routing issue); F18 value of firewood used last week |
| Electricity | F19, F19_1, F24, F25–F26, F27, F29, F20b | `grid` = working electricity from national grid; blackout frequency; monthly bill; grid in village; backup cooking fuel |
| Stoves | L02 = 512, 513, 535 (+533 kettle) | Ownership dummies. **Excluded from the welfare index** (they are part of the outcome) |
| Welfare (main) | Module L durables + F07–F10, F36, F41 housing/services | Asset index = PC1 of standardised 0/1 indicators (Filmer & Pritchett, 2001); weighted quintiles |
| Welfare (robustness) | G05, I1, I2, J, K1, K2 | Annualised cash expenditure per capita, **excluding all energy items** (charcoal, paraffin, LPG, candles, matches, battery charging, paraffin lamps) |
| Household head | B03, B04, B05a; C06, C09 | Sex, age, highest qualification (none / primary / secondary / tertiary) |
| Demographics | Module B | Household size, dependency ratio, number of women aged 15–64 |
| Tenure | F01 | Renter (code 6) |
| Location and season | Module A | Urban/rural (`reside`), region, district, strata, interview month (lean season Nov–Mar) |
| Time burden | E06 (age 5+) | Hours *yesterday* collecting firewood/fuel. Person-level and summed per household (× 7 for weekly) |
| Health | D04, D05a/b | Acute respiratory symptom (codes 5 sore throat, 6–7 respiratory, 8 flu, 9 asthma, 30 cough) in past 2 weeks |
| Fuel spending | I1 (101 charcoal, 102 paraffin; 7-day), I2 (226 LPG; month), F18 (purchased firewood), F25–F26 (electricity) | Converted to MK per month |
| Community | `com_cd` (merged on `ea_id`) | Distance to boma (km), tar-road access, daily market. Set to missing for households > 5 km from their baseline EA |

### 2.4 Unit of observation and linkage
- Household files are keyed by `y5_hhid` and person files by `y5_hhid` + `PID`. Community files are keyed by `ea_id`.
- Item-level files (G, I, J, K, L) are aggregated to the household before merging.
- Integrity checks: unique keys, exactly one head per household, and every household present in both A and F.

---

## 3. Analysis workflow

```
raw CSV modules ──► audit & linkage ──► variable construction ──► validation vs. published report
                                                                       │
        ┌──────────────────────────────────────────────────────────────┘
        ▼
  data quality (missingness, routing, outliers, retained-vs-refresh comparison)
        │
        ├─► RQ1 descriptive & inequality (design-based)  ─┐
        ├─► §5 electrified-but-not-electric-cooking gap   │
        ├─► RQ2 determinants (MNL, binary logit, ML)      ├─► synthesis → project recommendations
        ├─► RQ3 burdens (time, money, health)             │
        └─► RQ4 segmentation & EPC break-even ────────────┘
```

### Step 1. Data audit and construction
1. Inventory all 82 files (rows, columns, key, unique keys), and record which questionnaire module each one maps to.
2. Build the person file (B + C + D + E) and the household file (A + F + head + demographics + welfare + electricity +
   stoves + time + spending + community).
3. Construct the asset index:
   - binary ownership of each durable (excluding stoves, kettle and ultra-rare items such as minibuses, lorries and AC);
   - housing quality (brick/concrete walls, metal/tile roof, cement/tile floor, rooms per capita, improved toilet, piped water);
   - standardise each indicator, run a PCA, keep PC1, and orient it so that a higher value means richer;
   - report the explained variance and the top loadings, and form **weighted** quintiles.
4. Construct cash expenditure from the recall-period-specific modules (×52 weekly, ×12 monthly, ×4 quarterly, ×1 annual),
   excluding energy items. Take the log per capita.

### Step 2. Validation (a hard gate)
Reproduce the NSO's published 2024 indicators (report Tables 8.8–8.10, 8.13): firewood, charcoal, electricity
for cooking, solid fuel, and electricity in the dwelling, for Malawi, urban and rural.
**Acceptance criterion:** an absolute difference of no more than 0.1 pp. If any check fails, the analysis stops until the coding or weights are fixed.

### Step 3. Data quality
- **Missingness** table for every analysis variable, classified as structural (skip pattern) or item non-response.
- **Routing audit**: cross-tabulate F12 against whether F15/F16 were answered, and compare with the paper
  questionnaire's skip instructions.
- **Outliers**: winsorise monetary variables at P1/P99 among positive values, and report medians alongside means.
- **Sample comparability**: compare the fuel mix of retained and refreshed households within each area type.
- **Cleaning rules**: 9999 in F25 → missing (skip code); unit codes converted (days/weeks/months/years; m/km/miles);
  zero household size impossible (checked); dependency ratio capped at 6.

### Step 4. RQ1: Patterns and inequality
- **Estimator:** weighted proportions $\hat p = \sum w_i y_i / \sum w_i$ with **Taylor-linearised SEs**. PSUs are EAs
  within strata, using the with-replacement approximation. Sub-populations use domain estimation, which keeps the full
  design. Implemented in `src/survey_utils.py` (`svy_table`, `svy_distribution`).
- **Breakdowns:** area, region, asset quintile, sex and education of the head.
- **Energy ladder:** kernel-smoothed weighted fuel shares along the national asset-index percentile, by area.
- **Concentration index:** $C = 2\,\mathrm{cov}_w(y, R)/\bar y$, where $R$ is the weighted fractional welfare rank
  (O'Donnell et al., 2008), for clean fuel, charcoal-or-cleaner, grid electricity and gathered biomass.
  The 95% CIs come from a **cluster bootstrap** (EAs resampled within strata, B = 300). Robustness: rank by cash expenditure.
- **Clustering of choice:** the EA-level ICC, estimated by one-way ANOVA, and design effects.
- **Context:** the 2010–2024 trend, using figures published in the report (no earlier microdata are in the release).

### Step 5. The "electrified but not electric-cooking" gap
Restrict to grid-connected households (n ≈ 515) and estimate:
- the fuel mix (with CIs);
- electric cooking by blackout frequency (F24);
- electric/gas stove ownership by main fuel (fuel stacking);
- the backup cooking fuel used during blackouts (F20b);
- a parsimonious logit of electric cooking on the asset index, frequent blackouts, secondary+ education,
  log household size, renting and urban residence, with cluster-robust SEs and AMEs. The model is kept small
  because there are only about 60 events (roughly 10 events per parameter).

### Step 6. RQ2: Determinants of fuel choice

**Main model: multinomial logit**

$$\Pr(F_i=j\mid x_i)=\frac{\exp(x_i'\beta_j)}{\sum_{k=1}^{4}\exp(x_i'\beta_k)},\quad \beta_{\text{Gathered}}=0$$

$x_i$ = asset index, grid, renter, female head, head age/10, head education (3 dummies), ln household size,
dependency ratio, number of adult women, urban, North, Central, lean-season interview.

| Assumption / issue | How it is addressed or tested |
|---|---|
| Independence across households | Violated within EAs → **cluster-robust SEs by EA** |
| Survey weights | Design variables (region × urban) are included as regressors, so unweighted estimation is consistent and efficient (Solon et al., 2015). Weighted vs unweighted coefficients are compared in the binary model |
| Multicollinearity | VIF for every regressor (threshold 5) |
| Independence of irrelevant alternatives (IIA) | Hausman–McFadden test, omitting *Purchased firewood* and, separately, *Electricity/LPG*. The binary logit serves as an IIA-free check |
| Functional form of welfare | AIC comparison of the linear asset index with quintile dummies |
| Sparse category (Electricity/LPG, n = 61) | Wide CIs are reported honestly. Conclusions about this category also rest on the binary and grid-only models |
| Interpretation | AMEs in pp (`get_margeff(at="overall")`). The AMEs for each covariate sum to zero across fuels |
| Fit | McFadden pseudo-R², LR test, confusion matrix against the modal-class baseline |

**Robustness (binary logit, charcoal or cleaner):** (a) unweighted; (b) survey-weighted pseudo-ML; (c) log cash
expenditure in place of the asset index; (d) adding community covariates (non-movers only). Calibration is checked
with Hosmer–Lemeshow on deciles and a calibration plot, and discrimination with the AUC.

**Machine-learning benchmark:** gradient boosting (`HistGradientBoostingClassifier`, depth 3) against a logistic
regression, with **EA-grouped 5-fold cross-validation** so that no community appears in both the training and test
data. Compare the out-of-sample AUCs. If the ML model does no better, the parametric specification is not
missing important non-linear structure. Permutation importance (20 repeats) ranks the predictors.

### Step 7. RQ3: Burdens
- **Time:** for persons aged 5 and older, compute the weighted share who collected fuel yesterday, the mean hours
  (all persons) and the mean hours among collectors, by sex × age group (5–14, 15–24, 25–49, 50+). Gross up to
  national person-hours per day and per year, and give the female share. At household level, compute weekly hours by fuel and area.
- **Money:** monthly cooking-fuel cash spending (charcoal + LPG + purchased firewood) and its **share of cash
  expenditure**, as weighted medians by fuel and area, and by asset quintile for charcoal buyers.
- **Health:** a person-level logit

  $$\mathrm{logit}\,\Pr(\text{resp}_{ih}=1)=\alpha+\gamma'\text{Fuel}_h+\delta_1\text{age group}+\delta_2\text{female}+\delta_3\text{asset}+\delta_4\text{urban}+\delta_5\text{head edu}+\text{month FE}$$

  with SEs clustered by EA, plus sub-group models for children under 5 and women aged 15–49. The health results are
  reported as **associations**. Expected biases are reporting (richer households report more illness) and missing
  exposure data (cooking location, stove type).

### Step 8. RQ4: Targeting and affordability
- **Segmentation** (mutually exclusive, applied in order): S0 already clean; S1 grid-connected but cooking with biomass;
  S2 grid in village, not connected, buys fuel; S3 off-grid fuel buyers; S4 gathered biomass with grid in village;
  S5 gathered biomass, no grid. Each segment is profiled (weighted households, % urban, % female head, welfare,
  collection hours, fuel spending) and matched to an intervention (e-cooking; connection plus appliance;
  efficient charcoal stoves or LPG; improved biomass stoves).
- **EPC break-even tariff** for S1 charcoal buyers: $T^*_i = \text{charcoal}_i/(E\times30.4)$, with
  $E \in \{0.6, 1.0, 1.5\}$ kWh/day. This is an **explicit assumption**, because the IHPS does not measure EPC
  consumption; it should be replaced with metered data from a Malawian pilot. The output is the share of households
  that would save at each tariff from MK 25 to MK 800/kWh, which does not depend on any one assumed tariff.
  The ESCOM/MERA tariff in force is checked separately.

### Step 8c. Government support areas and district maps (notebook §9)
- Define four support areas from the segments: **A1** grid-connected biomass users (S1), **A2** grid in the village but
  not connected (S2+S4), **A3** off-grid fuel buyers (S3), **A4** off-grid households that gather fuel (S5); the A4
  indicator map uses weekly collection hours.
- District estimates use empirical-Bayes shrinkage towards the national mean, because districts have 6–483 sample
  households and Likoma has none:

  $$\tilde p_d = \frac{n_{eff,d}\,\hat p_d + k\,\bar p}{n_{eff,d}+k}, \qquad n_{eff,d} = \frac{(\sum_{i\in d} w_i)^2}{\sum_{i\in d} w_i^2}, \qquad k = 20 .$$
- Comparative need is measured by the location quotient $LQ_{d,a} = \tilde p_{d,a} / \bar p_a$. Each district is mapped
  to the area with the highest LQ, districts with $n_{eff} < 20$ are hatched, and the four cities are estimated
  separately as sampling domains.
- Boundaries: Natural Earth 1:10m (public domain), with the Karonga label corrected (`data/geo/README.md`).

### Step 8b. Benchmarking against recent literature
- Recompute the IHPS estimate for the same four cities surveyed by Chiumia, Tchereni & Chamdimba (2026)
  (district codes 107, 210, 314, 315) with a design-based CI, and compare it with their 82.8% biomass figure.
  Explain any gap through differences in definition (main fuel vs fuel use/stacking) and sampling.
- Compare the national solid-fuel share with the >97% reported by Chiumia et al. (2026), and set the
  determinants found in the MNL against those reported in recent Malawian and regional studies
  (affordability/income, availability, stacking norms).

### Step 9. Synthesis and reporting
- A summary table of headline indicators, generated programmatically so it stays in sync with the code.
- Every table goes to `outputs/tables/*.csv` and every figure to `outputs/figures/*.png` (200 dpi).
- A final report: introduction, data, methods, results by RQ, implications for project design, limitations.

---

## 4. Anticipated limitations and how they are handled

| Limitation | Consequence | Mitigation |
|---|---|---|
| Cross-sectional 2024 data | No causal claims; no observed transitions | Associational language throughout; future work links earlier waves (`y4_hhid`, `case_id`) |
| **F16 routing error**: walk time to firewood missing for all 1,716 main collectors | Cannot measure the distance burden directly | Use Module E time use (E06) as the burden measure; document the issue for the NSO |
| No consumption aggregate in the release | Welfare ranking is a proxy | Asset index as the main measure, cash expenditure as robustness; results compared |
| Few clean-fuel users (n = 61) | Imprecise estimates for that category | Report CIs; rely on binary and grid-only models; avoid over-interpreting |
| One-day time recall (E06), two-week illness recall | Noisy at individual level | Population means remain unbiased; use group averages, not individual predictions |
| Self-reported illness, no exposure data | Health association confounded and biased | Treat as exploratory; recommend PM2.5/CO monitoring in the pilot |
| Community data describe baseline EAs | Mismatch for movers | Community variables are set to missing for households > 5 km from their baseline EA |
| Regional precision (half the EAs replaced; small North sample) | Wide regional CIs | Report unweighted n and CIs; avoid district-level claims |

---

## 5. Ethics, data governance and use of AI tools
- **Data:** anonymised public-use microdata, used under the NSO/World Bank access agreement. They are not
  redistributed, the NSO is cited as the data collector, and outputs will be shared with the NSO as required.
- **No re-identification:** no attempt is made to identify households. Results are reported in aggregate only,
  with unweighted n given for small cells.
- **AI tools:** an AI coding assistant (Claude) helped draft code, documentation and prose.
  All code is executed and checked against the NSO's published figures. All interpretations, modelling choices and
  conclusions are reviewed by the author, who is responsible for them. No microdata are shared with AI services
  beyond the local analysis environment, and no AI-generated text is presented as a literature finding without a
  verified source.

---

## 6. Reproducibility

```bash
pip install -r requirements.txt
```

```bash
unzip MWI_2024_IHPS-V_v01_M_CSV.zip -d data/raw/
```

```bash
jupyter nbconvert --to notebook --execute --inplace notebooks/cooking_access_analysis.ipynb
```

- Random seeds are fixed (`RNG = 20240701`) for the PCA, bootstrap, cross-validation and permutation importance.
- The full run takes about one minute on a laptop.

---

## 7. Timeline (indicative, 8 weeks)

| Week | Task | Deliverable |
|---|---|---|
| 1 | Data access, documentation review, audit | Module inventory, linkage checks |
| 2 | Variable construction, validation gate | Analysis file; validation table |
| 3 | Data quality and RQ1 descriptives | Fuel-mix tables, ladder, concentration indices |
| 4 | Electrified gap; RQ2 models and diagnostics | MNL/logit tables, AME plot |
| 5 | Robustness and ML benchmark | Robustness table, CV AUCs |
| 6 | RQ3 burdens | Time, spending and health results |
| 7 | RQ4 segmentation and break-even | Segment table, EPC curves |
| 8 | Write-up and presentation | Final report and slides |

---

## 8. Key references
All entries were checked against their DOI records (Crossref) or the publisher's page. Recent literature (2019–2027) is listed first.

**Recent, Malawi-specific and regional**
- Beach, K. E., Goel, V., Wu, Y., Entwisle, B., & Jagger, P. (2027). Do coupled population, economic, and land use dynamics explain household energy transitions in Malawi? *World Development, 209*, 107542. https://doi.org/10.1016/j.worlddev.2026.107542
- Chiumia, A. S., Tchereni, B. H. M., Robinson, B. L., Clifford, M., Chivunga, J. N., & Chamdimba, H. B. (2026). Malawi's energy dilemma: Can alternative cooking fuels offset traditional charcoal dependence? *Environmental Research Communications, 8*(7), 075030. https://doi.org/10.1088/2515-7620/ae6042
- Chiumia, S. A., Tchereni, B., & Chamdimba, H. B. (2026). Why rising charcoal prices fail to drive clean cooking transitions: Evidence from urban Malawi. *Frontiers in Sustainable Cities, 8*, 1850587. https://doi.org/10.3389/frsc.2026.1850587
- Choumert-Nkolo, J., Combes Motel, P., & Le Roux, L. (2019). Stacking up the ladder: A panel data analysis of Tanzanian household energy choices. *World Development, 115*, 222–235. https://doi.org/10.1016/j.worlddev.2018.11.016
- IEA, IRENA, UNSD, World Bank, & WHO. (2025). *Tracking SDG 7: The energy progress report 2025*. World Bank.
- Leary, J., Menyeh, B., Chapungu, V., & Troncoso, K. (2021). eCooking: Challenges and opportunities from a consumer behaviour perspective. *Energies, 14*(14), 4345. https://doi.org/10.3390/en14144345
- Shankar, A. V., Quinn, A. K., Dickinson, K. L., et al. (2020). Everybody stacks: Lessons from household energy case studies to inform design principles for clean energy transitions. *Energy Policy, 141*, 111468. https://doi.org/10.1016/j.enpol.2020.111468
- Stoner, O., Lewis, J., Martínez, I. L., Gumy, S., Economou, T., & Adair-Rohani, H. (2021). Household cooking fuel estimates at global and country level for 1990 to 2030. *Nature Communications, 12*, 5793. https://doi.org/10.1038/s41467-021-26036-x
- Mortimer, K., Ndamala, C. B., Naunje, A. W., et al. (2017). A cleaner burning biomass-fuelled cookstove intervention to prevent pneumonia in children under 5 years old in rural Malawi (the Cooking and Pneumonia Study): A cluster randomised controlled trial. *The Lancet, 389*(10065), 167–175. https://doi.org/10.1016/S0140-6736(16)32507-7
- Jagger, P., & Perez-Heydrich, C. (2016). Land use and household energy dynamics in Malawi. *Environmental Research Letters, 11*(12), 125004. https://doi.org/10.1088/1748-9326/11/12/125004

**Data sources**
- National Statistical Office. (2026a). *The Fifth Integrated Household Panel Survey (IHPS5) 2024: Main report*. NSO.
- National Statistical Office. (2026b). *The Fifth Integrated Household Panel Survey (IHPS) 2024: Basic information document* (Version 1). NSO.
- World Health Organization. (2014). *WHO guidelines for indoor air quality: Household fuel combustion*. WHO.

**Methods**
- Filmer, D., & Pritchett, L. H. (2001). Estimating wealth effects without expenditure data—or tears. *Demography, 38*(1), 115–132. https://doi.org/10.1353/dem.2001.0003
- Hausman, J., & McFadden, D. (1984). Specification tests for the multinomial logit model. *Econometrica, 52*(5), 1219–1240. https://doi.org/10.2307/1910997
- Long, J. S., & Freese, J. (2014). *Regression models for categorical dependent variables using Stata* (3rd ed.). Stata Press.
- O'Donnell, O., van Doorslaer, E., Wagstaff, A., & Lindelow, M. (2008). *Analyzing health equity using household survey data*. World Bank. https://doi.org/10.1596/978-0-8213-6933-3
- Solon, G., Haider, S. J., & Wooldridge, J. M. (2015). What are we weighting for? *Journal of Human Resources, 50*(2), 301–316. https://doi.org/10.3368/jhr.50.2.301
