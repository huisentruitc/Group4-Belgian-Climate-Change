# -*- coding: utf-8 -*-
"""
Created on Tue Nov 24 09:17:28 2026

@author: calvi
"""

# -*- coding: utf-8 -*-
"""
Created on Mon Nov 23 14:15:56 2026

@author: olivova
"""

from pathlib import Path
#import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import pymannkendall as mk

#TASK 1: Read and combine monthly climate files (1960–2024)

# 1. Ask for folder path until all 780 files (196001 to 202412) are found
while True:
    folder = Path(input("Enter your folder path: "))
    files = [
        f for f in sorted(folder.glob("climategrid_*.csv"))
        if "climategrid_196001.csv" <= f.name <= "climategrid_202412.csv"
    ]
    if len(files) == 780:
        break
    print(f"Found {len(files)}/780 files. Please enter another folder.")

# 2. Read and combine only the 3 needed columns from every file
df = pd.concat(
    pd.read_csv(f, sep=";", usecols=["pixel_id", "day", "temp_max"], parse_dates=["day"])
    for f in files
)

#TASK 2: Reshape into a 2D array with dimensions (day, pixel)

# 3. Reshape into a 2D NumPy array with dimensions (day, pixel)
temp_max_array = df.pivot(index="day", columns="pixel_id", values="temp_max").to_numpy()


#TASK 3: Find the hottest days

# 4. Calculate the mean temperature across all pixels for each day
daily_mean = df.groupby("day")["temp_max"].mean()

# 5. Find the highest daily mean temperature for each year (TXx)
TXx = daily_mean.groupby(daily_mean.index.year).max()

# 6. Find the date of the hottest day in each year
hottest_dates = daily_mean.groupby(daily_mean.index.year).idxmax()

# 7. Create a table with the results
results = pd.DataFrame({
    "Year": TXx.index,
    "Hottest_day": hottest_dates.values,
    "TXx": TXx.values
})

# 8. Display the results
print(results.to_string(index=False))

#TASK 4: Make a plot of the hottest days throughout the years
fig, ax = plt.subplots(figsize=(11, 4))

ax.plot(results["Year"], results["TXx"], color = "red", label = "Hottest days through out the years", marker = "o", markersize=4, linewidth=1.5)
ax.grid(True, linestyle="--", alpha=0.4)
ax.set_xlabel("Year")
ax.set_ylabel("Temperature [°C]")
ax.set_title("Annual Maximum Daily Temperature (TXx) in Belgium (1960–2024)")
plt.show()

#TASK 5: Mann-Kendall test and Sen's slope
trend = mk.original_test(TXx)

print("P-value:", trend.p)
print("Sen's slope:", trend.slope, "°C/year")

if trend.p < 0.05:
    print("The trend is statistically significant.")
else:
    print("The trend is not statistically significant.")

# TASK 6: Add the trend line to the plot
trendline = trend.slope * (results["Year"] - results["Year"].iloc[0]) + trend.intercept

fig, ax = plt.subplots(figsize=(11, 4))
ax.plot(results["Year"], results["TXx"], color="red", label="Annual TXx", marker="o", markersize=4, linewidth=1.5)
ax.plot(results["Year"], trendline, linewidth=2, color="black", label="Trend line")
ax.grid(True, linestyle="--", alpha=0.4)
ax.set_xlabel("Year")
ax.set_ylabel("Temperature [°C]")
ax.set_title("Annual Maximum Daily Temperature (TXx) in Belgium (1960–2024)")
ax.legend()
plt.show()

# TASK 7: Map of TXx changes in Belgium

# 1. Find the highest temperature for each pixel and year
df["year"] = df["day"].dt.year

annual = df.groupby(["year", "pixel_id"])["temp_max"].max().reset_index()

# 2. Calculate average TXx for two 30-year periods
old = annual[annual["year"].between(1961, 1990)]
new = annual[annual["year"].between(1991, 2020)]

old_mean = old.groupby("pixel_id")["temp_max"].mean()
new_mean = new.groupby("pixel_id")["temp_max"].mean()

# 3. Calculate temperature change
change = new_mean - old_mean

# 4. Read pixel coordinates from metadata
while True:
    metadata_path = Path(input("Enter the full path to your metadata CSV file: ").strip('"\' '))
    if metadata_path.is_file():
        break
    print("File not found. Please enter a valid full path to the metadata CSV file.")

metadata = pd.read_csv(metadata_path, sep=";")

# 5. Add temperature changes to coordinates
metadata["change"] = metadata["PIXEL_ID"].map(change)

# 6. Plot the map
plt.figure(figsize=(9, 7))

plt.scatter(
    metadata["PIXEL_LON_CENTER"],
    metadata["PIXEL_LAT_CENTER"],
    c=metadata["change"],
    cmap="YlOrRd",
    s=10
)

plt.colorbar(label="TXx change [°C]")
plt.xlabel("Longitude [°E]")
plt.ylabel("Latitude [°N]")
plt.title("Change in TXx in Belgium (1961–1990 vs. 1991–2020)")
plt.axis("equal")
plt.show()