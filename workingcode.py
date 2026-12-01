# -*- coding: utf-8 -*-
"""
Created on Mon Nov 23 14:15:56 2026

@author: olivova (updated to match Group 4 Jupyter Notebook)
"""

from pathlib import Path
import numpy as np
import pandas as pd
import xarray as xr
import matplotlib.pyplot as plt
import pymannkendall as mk


# =============================================================================
# PART 1: DETECTION
# =============================================================================

# TASK 1: Read and combine monthly climate files (1960–2024)
while True:
    folder = Path(input("Enter your folder path: ").strip('"\' '))
    files = [
        f for f in sorted(folder.glob("climategrid_*.csv"))
        if "climategrid_196001.csv" <= f.name <= "climategrid_202412.csv"
    ]
    if len(files) == 780:
        break
    print(f"Found {len(files)}/780 files. Please enter another folder.")

df = pd.concat(
    pd.read_csv(f, sep=";", usecols=["pixel_id", "day", "temp_max"], parse_dates=["day"])
    for f in files
)


# TASK 2: Convert the table to an xarray DataArray with dimensions (day, pixel)
df["day"] = pd.to_datetime(df["day"])
temp_table = df.pivot(index="day", columns="pixel_id", values="temp_max")

temp_max_xr = xr.DataArray(
    temp_table.to_numpy(),
    dims=["day", "pixel"],
    coords={
        "day": temp_table.index.to_numpy(),
        "pixel": temp_table.columns.to_numpy(),
    },
    name="temp_max",
)


# TASK 3: Find the hottest day of each year (TXx) for Belgium
daily_mean = temp_max_xr.mean(dim="pixel")
TXx = daily_mean.groupby("day.year").max(dim="day").to_series()
hottest_dates = daily_mean.groupby("day.year").map(lambda x: x.idxmax(dim="day"))

results = pd.DataFrame({
    "Year": TXx.index,
    "Hottest_day": pd.to_datetime(hottest_dates.values).strftime("%Y-%m-%d"),
    "TXx": TXx.values,
})

print(results.to_string(index=False))


# TASK 4: Plot TXx as a time series
fig, ax = plt.subplots(figsize=(11, 4))
ax.plot(
    results["Year"],
    results["TXx"],
    color="red",
    label="Maximum temperature (TXx)",
    marker="o",
    markersize=4,
    linewidth=1.5,
)
ax.grid(True, linestyle="--", alpha=0.4)
ax.set_xlabel("Year")
ax.set_ylabel("Temperature [°C]")
ax.set_title("Annual Maximum Daily Temperature (TXx) in Belgium (1960–2024)")
ax.legend()
plt.show()


# TASK 5: Mann-Kendall test and Sen's slope
trend = mk.original_test(TXx)

print("P-value:", trend.p)
print("Sen's slope:", trend.slope, "°C/year")

if trend.p < 0.05:
    print("The trend is statistically significant.")
else:
    print("The trend is not statistically significant.")


# TASK 6: Add the trend line to the TXx plot
trendline = trend.slope * (results["Year"] - results["Year"].iloc[0]) + trend.intercept

fig, ax = plt.subplots(figsize=(11, 4))
ax.plot(
    results["Year"],
    results["TXx"],
    color="red",
    label="Maximum temperature (TXx)",
    marker="o",
    markersize=4,
    linewidth=1.5,
)
ax.plot(results["Year"], trendline, linewidth=2, color="black", label="Trend line")
ax.grid(True, linestyle="--", alpha=0.4)
ax.set_xlabel("Year")
ax.set_ylabel("Temperature [°C]")
ax.set_title("Annual Maximum Daily Temperature (TXx) in Belgium (1960–2024)")
ax.legend()
plt.show()


# TASK 7: Map of TXx changes in Belgium (1961–1990 vs. 1991–2020)
annual_pixel_txx = temp_max_xr.groupby("day.year").max(dim="day")
old_mean = annual_pixel_txx.sel(year=slice(1961, 1990)).mean(dim="year")
new_mean = annual_pixel_txx.sel(year=slice(1991, 2020)).mean(dim="year")
change = (new_mean - old_mean).to_series()

while True:
    metadata_path = Path(input("Enter the full path to your metadata CSV file: ").strip('"\' '))
    if metadata_path.is_file():
        break
    print("File not found. Please enter a valid full path to the metadata CSV file.")

metadata = pd.read_csv(metadata_path, sep=";")
metadata["change"] = metadata["PIXEL_ID"].map(change)

plt.figure(figsize=(9, 6.5))
plt.scatter(
    metadata["PIXEL_LON_CENTER"],
    metadata["PIXEL_LAT_CENTER"],
    c=metadata["change"],
    cmap="plasma_r",
    marker="s",
    s=35,
    edgecolors="none",
)
plt.colorbar(label="TXx change [°C]", shrink=0.85)
plt.xlabel("Longitude [°E]")
plt.ylabel("Latitude [°N]")
plt.title("Change in TXx in Belgium (1961–1990 vs. 1991–2020)")
plt.gca().set_aspect(1 / np.cos(np.deg2rad(50.5)), adjustable="box")
plt.tight_layout()
plt.show()


# =============================================================================
# PART 2: ATTRIBUTION
# =============================================================================

# TASK 8: Select an exceptionally hot day (year, date, and temperature)
max_row = results.loc[results["TXx"].idxmax()]
event_year = int(max_row["Year"])
hottest_date = pd.to_datetime(max_row["Hottest_day"])
max_temp = float(max_row["TXx"])

print(f"Event year: {event_year}")
print(f"Hottest date: {hottest_date.date()}, Temperature: {max_temp:.2f} °C")


# TASK 9: Map of daily maximum temperature across Belgium on the event day
hot_day_temps = temp_max_xr.sel(day=hottest_date).to_series()
metadata["hottest_day_temp"] = metadata["PIXEL_ID"].map(hot_day_temps)

plt.figure(figsize=(9, 6.5))
plt.scatter(
    metadata["PIXEL_LON_CENTER"],
    metadata["PIXEL_LAT_CENTER"],
    c=metadata["hottest_day_temp"],
    cmap="YlOrRd",
    s=50,
    edgecolors="none",
)
plt.colorbar(label="Daily Maximum Temperature [°C]", shrink=0.85)
plt.title(f"Daily Maximum Temperature Across Belgium on {hottest_date.date()}")
plt.xlabel("Longitude [°E]")
plt.ylabel("Latitude [°N]")
plt.gca().set_aspect(1 / np.cos(np.deg2rad(50.5)), adjustable="box")
plt.tight_layout()
plt.show()


# TASK 10: Linear regression of TXx against GMST (Formulas 1 & 2)
while True:
    gmst_path = Path(input("Enter the full path to your GMST CSV file: ").strip('"\' '))
    if gmst_path.is_file():
        break
    print("File not found. Please enter a valid full path to the GMST CSV file.")

gmst = pd.read_csv(gmst_path, sep=None, engine="python", encoding="utf-8-sig")
gmst.columns = gmst.columns.str.strip().str.lower()

combined = results.merge(gmst, left_on="Year", right_on="year")

# Save event year's GMST for Tasks 11–13, then leave out the event year before fitting
event_gmst = combined.loc[combined["Year"] == event_year, "gmst"].values[0]
combined = combined[combined["Year"] != event_year]

mean_gmst = combined["gmst"].mean()
mean_TXx = combined["TXx"].mean()

alpha = (
    ((combined["gmst"] - mean_gmst) * (combined["TXx"] - mean_TXx)).sum()
    / ((combined["gmst"] - mean_gmst) ** 2).sum()
)
mu0 = mean_TXx - alpha * mean_gmst

predicted = mu0 + alpha * combined["gmst"]
residuals = combined["TXx"] - predicted
sigma = (sum(residuals ** 2) / len(residuals)) ** 0.5

print(f"Event year GMST: {event_gmst:.2f} °C")
print(f"Alpha: {alpha:.2f}")
print(f"Mu0: {mu0:.2f}")
print(f"Sigma: {sigma:.2f}")
