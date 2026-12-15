# -*- coding: utf-8 -*-
"""
Created on Sun Dec  6 20:05:37 2026

@author: jgasbarre
"""
import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd
from file_path_helper import *

temp_gdd_yield_path = data_dir / "ia_gdd_yield_merged.csv"

precip_path = data_dir / "ia_gdd_precip_yield_merged.csv"

counties_path = data_dir / "counties"
filtered_county_fips = data_dir / "ia_counties_fips.gpkg"
use_filtered_counties = True


precip_cols = ["precip_may_in", "precip_jun_in", "precip_jul_in", "precip_aug_in"]
feature_cols = [
    "total_gdd",
    "edd_86",
    "hot_days_90f",
    "hot_days_95f",
    "warm_nights_70f",
    "summer_tmax_mean",
    "summer_tmax_max",
    "summer_tmin_mean",
    "frost_days",
    "year",
    "dist_km",
] + precip_cols
target_col = "yield_bu_acre"

df = pd.read_csv(temp_gdd_yield_path, dtype={"county_fips": str})
df["county_fips"] = df["county_fips"].astype(str).str.strip().str.zfill(3)
df["year"] = df["year"].astype(int)
df = df.drop(columns=precip_cols, errors="ignore")

precip_df = pd.read_csv(
    precip_path, dtype={"county_fips": str}
)[["county_fips", "year"] + precip_cols].drop_duplicates(
    subset=["county_fips", "year"]
)
precip_df["county_fips"] = (
    precip_df["county_fips"].astype(str).str.strip().str.zfill(3)
)
precip_df["year"] = precip_df["year"].astype(int)

df = df.merge(precip_df, on=["county_fips", "year"], how="left")
model_df = df.dropna(subset=feature_cols + ["county_fips", target_col]).copy()
print(f"model_df rows: {len(model_df)}")


county_summary = (
    model_df.groupby("county_fips", as_index=False)[target_col]
    .mean()
    .rename(columns={target_col: "mean_yield"})
)

if use_filtered_counties:
    gdf = gpd.read_file(filtered_county_fips)
else:
    gdf = gpd.read_file(counties_path)
    gdf = gdf[gdf["STATEFP"] == "19"].copy()
    gdf["county_fips"] = gdf["COUNTYFP"].astype(str).str.strip().str.zfill(3)
    gdf.to_file(data_dir / "ia_counties_fips.gpkg", driver="GPKG")
    

map_df = gdf.merge(county_summary, on="county_fips", how="left")

plt.rcParams.update({"font.size": 9})
fig, ax = plt.subplots(figsize=(4.2, 3.2), dpi=300)

map_df.plot(
    column="mean_yield",
    ax=ax,
    cmap="YlGn",
    edgecolor="0.35",
    linewidth=0.4,
    legend=True,
    legend_kwds={
        "label": "Corn Yield (bu/acre)",
        "shrink": 0.78,
        "pad": 0.02,
    },
    missing_kwds={"color": "lightgrey", "label": "No data"},
)

ax.set_title(
    f"Iowa County Mean Corn Yield (2015–2025)",
    fontsize=10,
    pad=8,
)
ax.set_axis_off()
plt.tight_layout()
plt.savefig("fig1_iowa_county_yield.png", dpi=300, bbox_inches="tight")
plt.show()