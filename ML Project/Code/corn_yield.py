# -*- coding: utf-8 -*-
"""
Created on Wed Dec  2 17:31:17 2026

@author: jgasbarre

Note: original counties data too large for github 
outputted to temp gpkg file and refactored script
"""
import geopandas as gpd
import datetime as dt
import numpy as np
import pandas as pd
from file_path_helper import *



file_path = data_dir / "daily.xlsx"
counties_path = data_dir / "counties"
filtered_counties_path = data_dir / "filtered_counties.gpkg"
county_temp_out = data_dir / "county_temp_data.csv"
use_filtered_counties = True
#file_path = r"C:\Users\jgasbarre\OneDrive - Spruce Power\Desktop\daily.xlsx"
#counties_path = r"C:\Users\jgasbarre\OneDrive - Spruce Power\Desktop\Project\counties"

print("CORN YIELD | Reading in daily temp file")

stations = pd.read_excel(file_path, sheet_name="Data")

print("CORN YIELD | Selecting date rate (May through August)")

# creating temp month column
stations['month'] = pd.to_datetime(stations['day']).dt.strftime('%m')
# months to include
include_months = ['05','06','07','08']
_date_filter = stations['month'].isin(include_months)
# columns to include
_columns = ['station','day','max_temp_f','min_temp_f']
stations = stations.loc[_date_filter,_columns]


print("CORN YIELD | Reading in station meta data")
station_geo = pd.read_excel(file_path, sheet_name="Station_Meta_Data")
_station_md_cols = ['stid','station_name','lat','lon','begints','endts'] 
station_geo = station_geo[_station_md_cols]

print("CORN YIELD | Merging geo data onto station")
stations = pd.merge(stations,station_geo, left_on = 'station',right_on = 'stid')
# drop duplicate rows
unique_stations = stations.dropna(subset=['lat','lon']).drop_duplicates(subset=['stid']).copy()
print(stations)

print("CORN YIELD | Mapping daily file to GeoDataFrame")
station_gdf = gpd.GeoDataFrame(
    unique_stations,
    geometry=gpd.points_from_xy(unique_stations["lon"], unique_stations["lat"]),
    crs="EPSG:4326",
)

#leftover_cols = [c for c in stations.columns if c.startswith(("NAME", "COUNTYFP"))]
#stations = stations.drop(columns=leftover_cols, errors="ignore")
#stations = stations.loc[:, ~stations.columns.duplicated()]


print("CORN YIELD | Reading in counties data")
if use_filtered_counties:
    ia_counties = gpd.read_file(filtered_counties_path).to_crs("EPSG:4326")
else:
    counties = gpd.read_file(counties_path).to_crs("EPSG:4326")
    ia_counties = counties[counties["STATEFP"] == "19"][["NAME", "COUNTYFP", "geometry"]].copy()
    # write out the file for upload 
    ia_counties.to_file(filtered_counties_path, driver="GPKG")
print("Iowa county count:", len(ia_counties))

projected_crs = "EPSG:5070"
counties_proj = ia_counties.to_crs(projected_crs)
stations_proj = station_gdf.to_crs(projected_crs)

# ffind the nearest station by county 
nearest_station_by_county = gpd.sjoin_nearest(counties_proj, stations_proj, how='left',distance_col='dist_m')
# remove ties 
nearest_station_by_county = (
    nearest_station_by_county.sort_values(["COUNTYFP", "dist_m", "stid"])
    .drop_duplicates(subset=["COUNTYFP"])
    .copy()
)
nearest_station_by_county['dist_km'] = nearest_station_by_county['dist_m'] / 1000.0


clean_joined = nearest_station_by_county.drop(columns=["geometry", "index_right"], errors="ignore")

print(len(clean_joined['NAME'].drop_duplicates()))
print("Unique counties matched (should be 99):", clean_joined["COUNTYFP"].nunique())
print(clean_joined[["NAME", "COUNTYFP", "stid", "station_name", "dist_km"]].head())
print("CORN YIELD | Writing joined results")


# with pd.ExcelWriter(file_path, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
#    clean_joined.to_excel(writer, sheet_name="Sheet2", index=False)

print("Sheet2 columns:", clean_joined.columns.tolist())

print("CORN YIELD | Renaming cleaned join columns")

_namer = {
    "NAME":"county_name",
    "COUNTYFP":"county_fips"
    }

station_county_map = clean_joined.rename(columns=_namer)[["stid", "county_name", "county_fips","dist_km"]]

station_county_map["stid"] = station_county_map["stid"].astype(str).str.strip().str.upper()

# join stations observations onto the county map 
temp_with_counties = pd.merge(station_county_map, stations, how='left',on='stid')
print(temp_with_counties.head())


#temp_df = pd.read_excel(file_path, sheet_name="Sheet1")
#temp_df = temp_df.rename(columns={"station": "stid"})
#temp_df["stid"] = temp_df["stid"].astype(str).str.strip().str.upper()

# temp_with_counties = pd.merge(
#     temp_df,
#     station_county_map,
#     on="stid",
#     how="left",
# )

print("Rows missing county_name:", temp_with_counties["county_name"].isna().sum())

adj_high = np.minimum(temp_with_counties["max_temp_f"], 86.0)
adj_low = np.maximum(temp_with_counties["min_temp_f"], 50.0)
temp_with_counties["gdd"] = np.maximum(((adj_high + adj_low) / 2.0) - 50.0, 0.0)

# with pd.ExcelWriter(file_path, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
#    temp_with_counties.to_excel(writer, sheet_name="County_Temp_Data_Output", index=False)

# temp_with_counties.to_csv(county_temp_out, index=False)