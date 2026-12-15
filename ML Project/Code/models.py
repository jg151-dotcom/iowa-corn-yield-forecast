# -*- coding: utf-8 -*-
"""
Created on Sun Dec  6 17:11:07 2026

@author: jgasbarre
"""
import pandas as pd
from file_path_helper import *
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LassoCV, LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import KFold, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVR

temp_gdd_yield_path = data_dir / "ia_gdd_yield_merged.csv"

precip_path = data_dir /"ia_gdd_precip_yield_merged.csv"

df = pd.read_csv(temp_gdd_yield_path, dtype={"county_fips": str})
df["county_fips"] = df["county_fips"].astype(str).str.strip().str.zfill(3)

precip_cols = ["precip_may_in", "precip_jun_in", "precip_jul_in", "precip_aug_in"]
precip_df = pd.read_csv(
    precip_path, dtype={"county_fips": str}
)[["county_fips", "year"] + precip_cols].drop_duplicates(
    subset=["county_fips", "year"]
)
precip_df["county_fips"] = (
    precip_df["county_fips"].astype(str).str.strip().str.zfill(3)
)
precip_df["year"] = precip_df["year"].astype(int)

df["year"] = df["year"].astype(int)
df = df.merge(precip_df, on=["county_fips", "year"], how="left")

numeric_features = [
    "total_gdd",
    "year",
    "precip_may_in",
    "precip_jun_in",
    "precip_jul_in",
    "precip_aug_in",
    "summer_tmax_mean",
    "summer_tmax_max",
    "summer_tmin_mean",
    "hot_days_90f",
    "hot_days_95f",
    "warm_nights_70f",
    "edd_86",
    "frost_days",
]
categorical_features = ["county_fips"]
target_col = "yield_bu_acre"

model_df = df.dropna(
    subset=numeric_features + categorical_features + [target_col]
).copy()
model_df["year"] = model_df["year"].astype(int)

X = model_df[numeric_features + categorical_features]
y = model_df[target_col]

# Train on <= 2023, test on >= 2024
train_mask = model_df["year"] <= 2023
test_mask = model_df["year"] >= 2024

X_train, y_train = X.loc[train_mask], y.loc[train_mask]
X_test, y_test = X.loc[test_mask], y.loc[test_mask]

print(
    f"Complete rows: {len(model_df)} | Train (<=2023): {len(X_train)} | Test"
    f" (>=2024): {len(X_test)}"
)

preprocessor = ColumnTransformer([
    ("num", StandardScaler(), numeric_features),
    (
        "cat",
        OneHotEncoder(handle_unknown="ignore", sparse_output=False),
        categorical_features,
    ),
])

cv = KFold(n_splits=5, shuffle=True, random_state=42)
scoring = {
    "rmse": "neg_root_mean_squared_error",
    "mae": "neg_mean_absolute_error",
    "r2": "r2",
}

models = {
    "Linear Regression": Pipeline([
        ("prep", preprocessor),
        ("model", LinearRegression()),
    ]),
    "LassoCV": Pipeline([
        ("prep", preprocessor),
        ("model", LassoCV(cv=cv, random_state=42, max_iter=10000)),
    ]),
    "SVR (RBF)": Pipeline(
        [("prep", preprocessor), ("model", SVR(kernel="rbf", C=10.0, epsilon=2.0))]
    ),
}

results = []
fitted_models = {}

for name, pipe in models.items():
  cv_scores = cross_validate(pipe, X_train, y_train, cv=cv, scoring=scoring)

  pipe.fit(X_train, y_train)
  fitted_models[name] = pipe
  y_pred_test = pipe.predict(X_test)

  results.append({
      "Model": name,
      "CV_RMSE": -cv_scores["test_rmse"].mean(),
      "CV_MAE": -cv_scores["test_mae"].mean(),
      "CV_R2": cv_scores["test_r2"].mean(),
      "Test_24_25_RMSE": root_mean_squared_error(y_test, y_pred_test),
      "Test_24_25_MAE": mean_absolute_error(y_test, y_pred_test),
      "Test_24_25_R2": r2_score(y_test, y_pred_test),
  })

print("\nModel Comparison (Linear Regression vs. LassoCV):")
print(pd.DataFrame(results).round(3).to_string(index=False))

lasso_step = fitted_models["LassoCV"].named_steps["model"]
feature_names = fitted_models["LassoCV"].named_steps["prep"].get_feature_names_out()
coef_series = pd.Series(lasso_step.coef_, index=feature_names)

non_zero_count = (coef_series.abs() > 1e-6).sum()
zero_count = (coef_series.abs() <= 1e-6).sum()

print(f"\nChosen Lasso alpha: {lasso_step.alpha_:.4f}")
print(f"Non-zero coefficients: {non_zero_count} | Zeroed out: {zero_count}")
print("\nLasso Coefficients for Standardized Continuous Features:")
print(
    coef_series[coef_series.index.str.startswith("num__")]
    .sort_values(key=abs, ascending=False)
    .round(4)
)

print(df["yield_bu_acre"].describe())