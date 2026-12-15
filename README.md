# iowa-corn-yield-forecast
├── Code/
│   ├── file_path_helper.py    # Relative path resolution (Data/, Code/, Paper/)
│   ├── corn_yield.py          # Spatial nearest-station matching (EPSG:5070) & daily GDD calculation
│   ├── gdd_calc.py            # Growing-season completeness filtering (123 May–Aug days) & GDD summary
│   ├── merge_data.py          # Thermal stress feature engineering & USDA corn yield merge
│   ├── precip_merge.py        # Monthly May–August precipitation pivot & merge
│   ├── models.py              # OLS, LassoCV, and SVR (RBF) training, 5-fold CV, & 2024–2025 evaluation
│   ├── corn yield graph.py    # Choropleth map of mean Iowa county corn yield (fig1_iowa_county_yield.png)
│   └── output graph.py        # Model comparison bar charts for RMSE and R² (fig2_model_comparison.png)
├── Data/                      # Raw inputs, GeoPackage county boundaries, and merged panel CSVs
├── Paper/                     # IEEE conference manuscript (.tex) and generated figures
├── README.md
└── requirements.txt
