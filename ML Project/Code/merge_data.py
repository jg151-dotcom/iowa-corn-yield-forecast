# -*- coding: utf-8 -*-
"""
Created on Fri Dec  4 09:50:37 2026

@author: jgasbarre
"""
import pandas as pd
import geopandas as gpd
from file_path_helper import * 


file_path = data_dir / "daily.xlsx"
count_temp = data_dir / "county_temp_data.csv"
counties_path = data_dir / "counties"
yield_path = data_dir / "iowa_corn_yield.csv"
out_path = data_dir / "ia_gdd_yield_merged.csv"


expected_days = 123

def clean_3digit_code(series):
    s = (
        series.astype(str)
        .str.replace(r"\.0$", "", regex=True)
        .str.strip()
    )
    s = s.where(~s.str.lower().isin(["", "nan", "none", "na"]), other=pd.NA)
    return s.str.zfill(3)

# stations = pd.read_excel(file_path, sheet_name="Sheet2").drop_duplicates(subset=["stid"]).copy()
# stations["stid"] = stations["stid"].astype(str).str.strip().str.upper()

# station_gdf = gpd.GeoDataFrame(
#     stations,
#     geometry=gpd.points_from_xy(stations["lon"], stations["lat"]),
#     crs="EPSG:4326",
# ).to_crs("EPSG:26915")

# counties = gpd.read_file(counties_path).to_crs("EPSG:26915")
# ia_counties = counties[counties["STATEFP"] == "19"][["NAME", "COUNTYFP", "geometry"]].copy()
# ia_counties["county_fips"] = clean_3digit_code(ia_counties["COUNTYFP"])
# ia_counties["county_name"] = ia_counties["NAME"].astype(str).str.strip()

# county_centroids = ia_counties[["county_fips", "county_name", "geometry"]].copy()
# county_centroids["geometry"] = county_centroids.geometry.centroid

# county_to_station = gpd.sjoin_nearest(
#     county_centroids,
#     station_gdf[["stid", "geometry"]],
#     how="left",
#     distance_col="station_dist_m",
# ).drop(columns=["geometry", "index_right"]).drop_duplicates(subset=["county_fips"])

# county_to_station["station_dist_km"] = county_to_station["station_dist_m"] / 1000.0
# print("Counties mapped to nearest station:", county_to_station["county_fips"].nunique())

# temp_df = pd.read_excel(file_path, sheet_name="Sheet1")

temp_df = pd.read_csv(count_temp, dtype={"county_fips": str})
print(temp_df.head())
num_cols = ['max_temp_f','min_temp_f','lat','lon','gdd']
temp_df[num_cols] = temp_df[num_cols].apply(pd.to_numeric, errors = 'coerce')
temp_df['county_fips'] = temp_df['county_fips'].astype(str).str.strip().str.zfill(3)

print("POST READ AND CONVERSION:") 
print(temp_df.head())
print(temp_df.columns)


temp_df.drop(columns = 'station',inplace=True)
temp_df["stid"] = temp_df["stid"].astype(str).str.strip().str.upper()
temp_df["day"] = pd.to_datetime(temp_df["day"])
temp_df["year"] = temp_df["day"].dt.year

temp_df["hot_days_90f"] = (temp_df["max_temp_f"] >= 86).astype(int)
temp_df["hot_days_95f"] = (temp_df["max_temp_f"] >= 95).astype(int)
temp_df["warm_nights_70f"] = (temp_df["min_temp_f"] >= 70).astype(int)
temp_df["edd_86"] = (temp_df["max_temp_f"] - 86).clip(lower=0)
temp_df["frost_days"] = (temp_df["min_temp_f"] < 32).astype(int)

print("POST ENRICHMENT")
print(temp_df.head())


station_day_gdd = temp_df.groupby(["county_fips","stid", "year", "day"], as_index=False).agg(
    gdd=("gdd", "mean"),
    max_temp_f=("max_temp_f", "mean"),
    min_temp_f=("min_temp_f", "mean"),
    hot_days_90f=("hot_days_90f", "max"),
    hot_days_95f=("hot_days_95f", "max"),
    warm_nights_70f=("warm_nights_70f", "max"),
    edd_86=("edd_86", "mean"),
    frost_days=("frost_days", "max"),
)
station_year_gdd = station_day_gdd.groupby(["county_fips","stid", "year"], as_index=False).agg(
    days_with_gdd=("gdd", "count"),
    total_gdd=("gdd", "sum"),
    summer_tmax_mean=("max_temp_f", "mean"),
    summer_tmax_max=("max_temp_f", "max"),
    summer_tmin_mean=("min_temp_f", "mean"),
    hot_days_90f=("hot_days_90f", "sum"),
    hot_days_95f=("hot_days_95f", "sum"),
    warm_nights_70f=("warm_nights_70f", "sum"),
    edd_86=("edd_86", "sum"),
    frost_days=("frost_days", "sum"),
)

county_year_gdd = station_year_gdd[station_year_gdd["days_with_gdd"] >= expected_days].copy()

print()
# Assign nearest station's GDD to every county (duplicates station GDD across nearby counties)
# county_year_gdd = pd.merge(
#     county_to_station,
#     strict_station_gdd,
#     on="stid",
#     how="left",
# )

nass_raw = pd.read_csv(yield_path, dtype=str)
print("READING IN CORN YIELDS")
print(nass_raw.head())
col_map = {c.lower().strip(): c for c in nass_raw.columns}

county_col = (
    col_map.get("county ansi")
    or col_map.get("county fips")
    or col_map.get("county_fips")
    or col_map.get("county_code")
)
year_col = col_map.get("year")
value_col = col_map.get("value") or col_map.get("yield_bu_acre")

nass = nass_raw.copy()
nass["county_fips"] = clean_3digit_code(nass[county_col])
nass["year"] = pd.to_numeric(nass[year_col], errors="coerce").astype("Int64")
nass["yield_bu_acre"] = pd.to_numeric(
    nass[value_col].astype(str).str.replace(",", "", regex=False).str.strip(),
    errors="coerce",
)

yield_df = (
    nass[["county_fips", "year", "yield_bu_acre"]]
    .dropna(subset=["county_fips", "year", "yield_bu_acre"])
    .copy()
)
yield_df["year"] = yield_df["year"].astype(int)
yield_df = yield_df[yield_df["county_fips"] != "000"].drop_duplicates(subset=["county_fips", "year"])

print("YIELD DATA FRAME POST CLEANING")
print(yield_df.head())


merged_nearest_df = pd.merge(
    county_year_gdd,
    yield_df,
    on=["county_fips", "year"],
    how="left",
)

fips_to_name = (
    temp_df[["county_fips", "county_name","dist_km"]]
    .dropna()
    .drop_duplicates(subset=["county_fips"])
)

merged_nearest_df = merged_nearest_df.drop(columns=["county_name"], errors="ignore").merge(
    fips_to_name,
    on="county_fips",
    how="left",
)
print("MERGED DATA FRAME:")
print(merged_nearest_df.head(10))

print(merged_nearest_df.columns)

print("Missing county_name rows:", merged_nearest_df["county_name"].isna().sum())


new_temp_cols = [
    "summer_tmax_mean",
    "summer_tmax_max",
    "summer_tmin_mean",
    "hot_days_90f",
    "hot_days_95f",
    "warm_nights_70f",
    "edd_86",
    "frost_days",
]

print("Total yield rows:", len(merged_nearest_df))
print("Unique counties in merged table:", merged_nearest_df["county_fips"].nunique())
print("Rows with non-null total_gdd:", merged_nearest_df["total_gdd"].notna().sum())
print(merged_nearest_df[["county_name", "county_fips", "year", "stid", "dist_km", "total_gdd", "yield_bu_acre"] + new_temp_cols].head(10))

if len(merged_nearest_df) > 0:
    merged_nearest_df.to_csv(out_path, index=False)
    print("Saved to:", out_path)