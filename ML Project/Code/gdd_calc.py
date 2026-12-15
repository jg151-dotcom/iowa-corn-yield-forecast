# -*- coding: utf-8 -*-
"""
Created on Thu Dec  3 10:25:02 2026

@author: jgasbarre
"""

import numpy as np
import pandas as pd
from file_path_helper import *

file_path = data_dir / "county_temp_data.csv"
temp_with_counties = pd.read_csv(file_path)
out_path = data_dir / "ia_clean_gdd.csv"

# clean columns
num_cols = ['max_temp_f','min_temp_f','lat','lon','gdd']
temp_with_counties[num_cols] = temp_with_counties[num_cols].apply(pd.to_numeric, errors = 'coerce')

print(temp_with_counties.columns.tolist())
print(temp_with_counties.head())

county_day_gdd = (
    temp_with_counties.groupby(["county_name", "county_fips", "day"], as_index=False)["gdd"]
    .mean()
)


county_day_gdd["year"] = pd.to_datetime(county_day_gdd["day"]).dt.year
county_year_gdd = (
    county_day_gdd.groupby(["county_name", "county_fips", "year"], as_index=False)["gdd"]
    .sum()
    .rename(columns={"gdd": "total_gdd"})
)

print("Shape (rows, columns):", temp_with_counties.shape)
print("County-year GDD shape:", county_year_gdd.shape)
print(county_year_gdd.head(10))

print(county_year_gdd["total_gdd"].describe())

expected_days = 123
min_days_with_gdd = 123  

county_day_gdd["day"] = pd.to_datetime(county_day_gdd["day"])
county_day_gdd["year"] = county_day_gdd["day"].dt.year

gdd_summary = (
    county_day_gdd.groupby(["county_name", "county_fips", "year"], as_index=False)
    .agg(
        total_date_rows=("day", "nunique"),
        days_with_gdd=("gdd", "count"),
        total_gdd=("gdd", "sum"),
    )
)


missing_gdd_days = gdd_summary[gdd_summary["days_with_gdd"] < gdd_summary["total_date_rows"]]
print(missing_gdd_days.head(15))

print(f"\nCutoff comparison (out of {expected_days} expected days):")
for cutoff in [123, 115, 110, 100]:
    kept = (gdd_summary["days_with_gdd"] >= cutoff).sum()
    dropped = len(gdd_summary) - kept
    print(f"  days_with_gdd >= {cutoff}: keeps {kept} of {len(gdd_summary)} ({dropped} dropped)")

clean_gdd = gdd_summary[gdd_summary["days_with_gdd"] >= min_days_with_gdd].copy()
print("Filtered min total_gdd:", clean_gdd["total_gdd"].min())

clean_gdd.to_csv(
    out_path,
    index=False,
)
