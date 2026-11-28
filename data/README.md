# Data

The analysis uses the **Malawi Integrated Household Panel Survey 2024 (IHPS-V), v01, CSV release**
(`MWI_2024_IHPS-V_v01_M_CSV.zip`), collected by the National Statistical Office (NSO) of Malawi with the
World Bank LSMS programme.

**The microdata are not stored in this repository.** The NSO data-access agreement requires users to
(a) cite the NSO, (b) send copies of outputs to the NSO, and (c) **not pass the data to third parties**.
To obtain them:

1. Register and accept the access agreement at https://microdata.worldbank.org/ (search "Malawi IHPS 2024"),
   or download the files from https://www.nsomalawi.mw/.
2. Unzip the CSV release so that the module files sit directly in `data/raw/`:

```bash
unzip MWI_2024_IHPS-V_v01_M_CSV.zip -d data/raw/
```

You should then have `data/raw/hh_mod_a_filt_24.csv`, `data/raw/hh_mod_f_24.csv`, and so on, each with a
matching `*_dictionary.csv`.

Running the notebook writes a derived household file to `data/processed/household_cooking_analysis.csv`.
Like the raw data, this folder is git-ignored.
