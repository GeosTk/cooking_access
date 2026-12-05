# cooking_access

**Household Cooking-Fuel Choice in Malawi: Determinants, Inequality, Burdens and Targeting for Clean-Cooking Access Using the 2024 Integrated Household Panel Survey**  
Okonkwo Ebuka Godwin (eokonkwo) · Energy Data Analysis · Supervisor: Prof. Nathan Williams

**Cooking energy access in Malawi: patterns, determinants, burdens and targeting.** This is an analysis
of the Fifth Integrated Household Panel Survey (IHPS5, 2024), designed to inform a clean-cooking energy project.

## Repository contents

| Path | What it is |
|---|---|
| `docs/eokonkwo_Final_Report.docx` (+ `.pdf`) | **Final project report** (IEEE format, 11 pages): problem, data preparation, methods with tested assumptions, results, stakeholders, limitations, objectives revisited, AI use statement, appendices |
| `docs/eokonkwo_Final_Presentation.pptx` (+ `.pdf`) | **Final presentation**, 13 slides on the clean-cooking template, with speaker notes |
| `docs/methodology plan.md` | Detailed methodology plan: variables, estimators, assumptions and tests, limitations, ethics |
| `notebooks/cooking_access_analysis.ipynb` | Full executed analysis: §0–3 data build and validation · §4–8 RQ1–RQ4 · §9 government support areas and maps · §10 summary · §11 exports · §12 references |
| `src/survey_utils.py` | Design-based estimators: linearised SEs, domain estimation, weighted quantiles, concentration index, ICC |
| `outputs/figures/`, `outputs/tables/` | Figures (PNG), tables (CSV) and `key_results.json` (every number quoted in the report) produced by the notebook |
| `docs/archive/proposal/` | Earlier proposal drafts (superseded) |
| `data/README.md` | How to obtain the IHPS microdata (not redistributed) |
| `data/geo/` | Malawi district boundaries, Lake Malawi and neighbouring countries (Natural Earth, public domain) for the maps |

## Research questions

1. **RQ1.** How unequal is access to cleaner cooking fuels across welfare, location and household-head characteristics?
2. **RQ2.** What predicts cooking with gathered biomass, purchased firewood, charcoal or electricity/LPG?
3. **RQ3.** What time, money and health burdens go with polluting fuels, and who bears them?
4. **RQ4.** Which households should a cooking-access project target first, and is e-cooking affordable for grid-connected charcoal users?

## Headline results (2024, population-weighted)

- The fuel mix computed from the microdata reproduces the NSO report **exactly**: firewood 76.0%, charcoal 21.0%, electricity 1.8%.
- Only **1.8%** of households cook with electricity or LPG. The concentration index is **0.87**, so clean cooking is almost entirely confined to the richest households.
- **75%** of grid-connected households cook with charcoal and only 12% with electricity. Among grid households with daily blackouts, electric cooking falls to about 1%.
- Welfare, **renting**, urban residence and the grid drive fuel choice. Female headship has no independent effect. Fuel choice is strongly clustered by community (ICC ≈ 0.33).
- Women and girls do **86%** of fuel-collection time, about 1 billion person-hours a year.
- About **650,000 grid-connected households still cook with biomass**. Assuming an EPC uses 1 kWh/day, their median break-even tariff is about MK 700/kWh. Wherever the actual tariff is lower than that, e-cooking would cost them less to run than charcoal.
- Benchmark: in the four cities surveyed by Chiumia, Tchereni & Chamdimba (2026), the IHPS5 puts the share of households mainly cooking with biomass at about 92% (CI 86–97%). Their study reports 82.8%; the gap is mostly a difference in definitions (main fuel vs fuel stacking). All references are checked against their DOI records (see the notebook, §10).

## Government support areas (notebook §9)

Four areas where public support can move households to clean cooking, each mapped by district
(`outputs/figures/f12a_priority_indicator_maps.png`, `outputs/figures/f12b_priority_areas_map.png`):

| Area | Where it leads | Why |
|---|---|---|
| A1 E-cooking where the grid exists | Cities (Mzuzu 78%, Blantyre 69%, Zomba 41%, Lilongwe 32% of households), Blantyre, Mzimba | ~648k grid-connected households cook with biomass; reliability and tariffs are the barrier |
| A2 Last-mile connection | Chiradzulu, Thyolo, Nsanje, Machinga, Mangochi; Lilongwe City | ~1.39m households live where the grid runs but are unconnected; 77% cite the connection fee |
| A3 Cleaner fuel markets off-grid | Dedza, Phalombe, Lilongwe district, Balaka | ~261k off-grid households buy fuel and spend ~10% of their cash budget on it |
| A4 Improved stoves and time relief | Ntcheu, Kasungu, Mulanje, Ntchisi, Mchinji, Nkhotakota | ~3.4m households gather biomass; women and girls do 86% of the collection |

District estimates are indicative (IHPS5 is not designed for district statistics): they are shrunk
towards the national mean, and districts with small effective samples are hatched.

## Course submission

`submission/` (not committed, because it contains licensed microdata) holds `eokonkwo_Final_Report.pdf`/`.docx` and
`eokonkwo_Final_Code.zip`. The zip contains the notebook, `src/`, the full IHPS5 CSV release, the boundary files and
`requirements.txt`. It was tested to run top to bottom from a freshly unzipped copy.

## Reproduce

```bash
pip install -r requirements.txt
```

```bash
unzip MWI_2024_IHPS-V_v01_M_CSV.zip -d data/raw/
```

```bash
jupyter nbconvert --to notebook --execute --inplace notebooks/cooking_access_analysis.ipynb
```

Data source: National Statistical Office of Malawi & World Bank, *IHPS 2024 (IHPS-V) v01*. Please cite the NSO as the data collector.
