# -*- coding: utf-8 -*-
"""
Created on Sun Dec  6 17:39:19 2026

@author: jgasbarre
"""
import os
import pandas as pd
from file_path_helper import *

precip_path = data_dir / "iowa_county_monthly_precip_2015_2025.csv"
gdd_yield_path = data_dir / "ia_gdd_yield_merged.csv"
out_path = data_dir / "ia_gdd_precip_yield_merged.csv"

pcp_raw = pd.read_csv(precip_path)

fips_clean = (
    pcp_raw["county_fips"]
    .astype(str)
    .str.replace(r"\.0$", "", regex=True)
    .str.strip()
    .str.zfill(5)
)
pcp_raw["county_fips"] = fips_clean.str[-3:]
pcp_raw["year"] = pd.to_numeric(pcp_raw["year"], errors="coerce").astype("Int64")
pcp_raw["month"] = pd.to_numeric(pcp_raw["month"], errors="coerce").astype("Int64")
pcp_raw["precip_in"] = pd.to_numeric(pcp_raw["precip_in"], errors="coerce")

pcp_summer = pcp_raw.dropna(subset=["county_fips", "year", "month"]).copy()
pcp_summer["year"] = pcp_summer["year"].astype(int)
pcp_summer["month"] = pcp_summer["month"].astype(int)


_summer_mask = pcp_summer['month'].isin([5,6,7,8])
pcp_summer = pcp_summer[_summer_mask]

pcp_summer = pcp_summer.groupby(["county_fips", "year", "month"], as_index=False)["precip_in"].mean()

pcp_wide = (
    pcp_summer.pivot(index=["county_fips", "year"], columns="month", values="precip_in")
    .reset_index()
    .rename(columns={
        5: "precip_may_in",
        6: "precip_jun_in",
        7: "precip_jul_in",
        8: "precip_aug_in",
    })
)

for col in ["precip_may_in", "precip_jun_in", "precip_jul_in", "precip_aug_in"]:
    if col not in pcp_wide.columns:
        pcp_wide[col] = pd.NA

pcp_wide["summer_precip_in"] = pcp_wide[
    ["precip_may_in", "precip_jun_in", "precip_jul_in", "precip_aug_in"]
].sum(axis=1, min_count=4)

print("Precip county-year rows (May-Aug):", len(pcp_wide), "| Unique counties:", pcp_wide["county_fips"].nunique())

base_df = pd.read_csv(gdd_yield_path, dtype={"county_fips": str})
base_df["county_fips"] = base_df["county_fips"].astype(str).str.strip().str.zfill(3)
base_df["year"] = base_df["year"].astype(int)

merged_df = pd.merge(base_df, pcp_wide, on=["county_fips", "year"], how="left")

complete_mask = merged_df[["total_gdd", "summer_precip_in", "yield_bu_acre"]].notna().all(axis=1)
print("Total rows:", len(merged_df))
print("Complete rows (GDD + Summer Precip + Yield):", complete_mask.sum())
print(merged_df[[
    "county_name", "county_fips", "year", "total_gdd",
    "precip_may_in", "precip_jun_in", "precip_jul_in", "precip_aug_in",
    "summer_precip_in", "yield_bu_acre"
]].head(10))

if len(merged_df) > 0:
    merged_df.to_csv(out_path, index=False)
    print("Saved merged dataset to:", out_path)