# iowa-corn-yield-forecast

An econometric and machine learning pipeline for forecasting county-level corn yield (bu/acre) across Iowa's 99 counties using growing-season weather station records, spatial nearest-station matching, county fixed effects, and USDA yield data.

## Repository Structure

```text
├── Code/
│   ├── file_path_helper.py    # Gets relative folders (Data/, Code/, Paper/)
│   ├── corn_yield.py          # Spatial nearest-station matching & daily GDD calculation
│   ├── gdd_calc.py            # Growing-season completeness filtering & GDD summary
│   ├── merge_data.py          # Thermal stress feature engineering & USDA corn yield merge
│   ├── precip_merge.py        # Monthly May–August precipitation pivot & merge
│   ├── models.py              # OLS, LassoCV, and SVR (RBF) training, 5-fold CV, & 2024–2025 evaluation
│   ├── corn yield graph.py    # Map of mean Iowa county corn yield (fig1_iowa_county_yield.png)
│   └── output graph.py        # Model comparison bar charts for RMSE and R^2 (fig2_model_comparison.png)
├── Data/                      # Raw inputs, GeoPackage county boundaries, and CSVs
├── Paper/                     # Paper and generated figures (PDF)
├── README.md
└── requirements.txt
```

## Methodology & Pipeline Overview

1. **Spatial Station Matching & Daily GDD (`Code/corn_yield.py`)**
   * Filters daily weather station observations to the May–August growing window (123 days).
   * Projects Iowa county boundaries (`STATEFP == "19"`) and weather stations to `EPSG:5070` (NAD83 / Conus Albers) to match each of the 99 counties to its nearest station and compute distance (`dist_km`).
   * Computes daily Growing Degree Days (GDD) using a $50^\circ\text{F}$ base and $86^\circ\text{F}$ upper cap.

2. **Feature Engineering & Panel Assembly (`Code/gdd_calc.py`, `Code/merge_data.py`, `Code/precip_merge.py`)**
   * Requires complete 123-day temperature coverage per county-year, producing $n = 649$ complete county-year observations across 2015–2025.
   * Engineers seasonal agronomic indicators: `total_gdd`, `edd_86` (extreme degree days above $86^\circ\text{F}$), `hot_days_90f`, `hot_days_95f`, `warm_nights_70f`, `summer_tmax_mean`, `summer_tmax_max`, `summer_tmin_mean`, `frost_days`, and monthly May–August precipitation (`precip_may_in` through `precip_aug_in`).
   * Merges cleaned weather panels with USDA county corn yield records (`yield_bu_acre`) using standardized 3-digit `county_fips` codes.

3. **Modeling & Evaluation (`Code/models.py`)**
   * Standardizes continuous predictors and one-hot encodes `county_fips` fixed effects.
   * Uses a strict out-of-time split: 2015–2023 for training ($n = 543$) and 2024–2025 as an unseen temporal holdout ($n = 106$), alongside 5-fold cross-validation on the training period.
   * Compares Ordinary Least Squares (OLS), Cross-Validated Lasso (`LassoCV`), and Support Vector Regression with an RBF kernel (`SVR (RBF)`).

4. **Visualization (`Code/corn yield graph.py`, `Code/output graph.py`)**
   * Generates publication-ready figures (`fig1_iowa_county_yield.png` and `fig2_model_comparison.png`).

## Setup & Usage

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Verify data files in `Data/`:
   * Ensure `daily.xlsx`, `iowa_corn_yield.csv`, `iowa_county_monthly_precip_2015_2025.csv`, and the county boundary files (`filtered_counties.gpkg` / `ia_counties_fips.gpkg` or `counties/`) are present in `Data/`.

3. Run the pipeline in order from the repository root:
   ```bash
   python Code/corn_yield.py
   python Code/gdd_calc.py
   python Code/merge_data.py
   python Code/precip_merge.py
   python Code/models.py
   python "Code/corn yield graph.py"
   python "Code/output graph.py"
   ```
   *(Note: Uncomment the `.to_csv(county_temp_out, index=False)` line at the bottom of `Code/corn_yield.py` if regenerating `Data/county_temp_data.csv` from scratch.)*