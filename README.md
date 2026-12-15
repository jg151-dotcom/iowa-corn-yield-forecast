# iowa-corn-yield-forecast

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
