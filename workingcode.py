# -*- coding: utf-8 -*-
"""
Created on Mon Nov 23 14:15:56 2026

@author: olivova
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import pymannkendall as mk
from scipy.stats import norm

#%%
#TASK 1: Read data
while True:
    folder = input("Enter your folder path: ").strip().strip('"').strip("'")
    prefix = input("Enter file prefix (e.g. climategrid_): ").strip()
    start_year = int(input("Enter your start year: "))
    end_year = int(input("Enter your end year: "))

    if start_year > end_year:
        print("Start year must not be greater than end year. Please try again.\n")
    else:
        tables = []
        for year in range(start_year, end_year + 1):
            for month in range(1, 13):
                filename = f"{folder}/{prefix}{year}{month:02d}.csv"
                table = pd.read_csv(
                    filename,
                    sep=";",
                    usecols=["day", "pixel_id", "temp_max"],
                    parse_dates=["day"],
                )
                tables.append(table)

        if len(tables) > 0:
            df = pd.concat(tables, ignore_index=True)
            break
        else:
            print("No files found. Please check your folder, prefix, or years and try again.\n")
            
#%%
#TASK 2: Reshape into a 2D NumPy array with dimensions (day, pixel)
n_days = df["day"].nunique()
n_pixels = df["pixel_id"].nunique()
temp_max_array = np.array(df["temp_max"]).reshape(n_days, n_pixels)

#%%
#TASK 3: Find the hottest day
#Mean temperature across all pixels for each day
daily_mean = df.groupby("day")["temp_max"].mean() 

#Highest daily mean temperature for each year (TXx) and their dates
TXx = daily_mean.groupby(daily_mean.index.year).max()
hottest_dates = daily_mean.groupby(daily_mean.index.year).idxmax()

results = pd.DataFrame({"Year": TXx.index, "Hottest_day": hottest_dates.dt.strftime("%Y-%m-%d").values, "TXx": TXx.values})

print(results.to_string(index = False))

#%%
#TASK 4: Make a plot of the hottest days throughout the years
fig, ax = plt.subplots(figsize=(11, 4))

ax.plot(results["Year"], results["TXx"], color = "red", label = "Maximum temperature", marker = "o", markersize=4, linewidth=1.5)
ax.grid(True, linestyle="--", alpha=0.4)
ax.set_xlabel("Year")
ax.set_ylabel("Temperature [°C]")
ax.set_title(f"Annual Maximum Daily Temperature (TXx) in Belgium ({start_year}–{end_year})")

#%%
#TASK 5: Mann-Kendall test and Sen's slope
trend = mk.original_test(TXx)

print("P-value:", trend.p)
print("Sen's slope:", trend.slope, "°C/year")

if trend.p < 0.05:
    print("The trend is statistically significant.")
else:
    print("The trend is not statistically significant.")
    
#%%
#TASK 6: Adding the trendline into the plot

trendline = trend.slope * np.arange(len(results)) + trend.intercept

ax.plot(results["Year"], trendline, linewidth = 2, color = "black", label = "Trend line")

ax.legend(loc = "best")
plt.show()

#%%
#TASK 7: Map of TXx changes in Belgium

# 1. Find the highest temperature for each pixel and year
df["year"] = df["day"].dt.year

annual = df.groupby(["year", "pixel_id"])["temp_max"].max().reset_index()

# 2. Calculate average TXx for two 30-year periods
mid_year = (start_year + end_year) // 2

old = annual[annual["year"].between(start_year, mid_year)]
new = annual[annual["year"].between(mid_year + 1, end_year)]

old_mean = old.groupby("pixel_id")["temp_max"].mean()
new_mean = new.groupby("pixel_id")["temp_max"].mean()

# 3. Calculate temperature change
change = new_mean - old_mean

# 4. Read pixel coordinates from metadata
while True:
    metadata_path = input("Enter the full path to your metadata CSV file: ").strip().strip('"').strip("'")
    try:
        metadata = pd.read_csv(metadata_path, sep=";")
        break
    except:
        print("File not found. Please enter a valid full path to the metadata CSV file.")

# 5. Add temperature changes to coordinates
metadata["change"] = metadata["PIXEL_ID"].map(change)

# 6. Plot the map
plt.figure(figsize=(9, 7))

plt.figure(figsize = (9, 7))

plt.scatter(metadata["PIXEL_LON_CENTER"], metadata["PIXEL_LAT_CENTER"], c = metadata["change"], cmap = "YlOrRd", s = 35)

plt.colorbar(label = "TXx change [°C]")
plt.xlabel("Longitude [°E]")
plt.ylabel("Latitude [°N]")
plt.title("Change in TXx in Belgium ({start_year}–{mid_year} vs. {mid_year}-{end_year})")
plt.gca().set_aspect(1 / np.cos(np.deg2rad(50.5)), adjustable = "box")
plt.show()
    
#%%
# PART 2: ATTRIBUTION
# Read GMST only once
while True:
    gmst_path = input("Enter the full path to your GMST CSV file: ").strip().strip('"').strip("'")
    try:
        gmst = pd.read_csv(gmst_path)
        break
    except:
        print("File not found. Please enter a valid full path to the GMST CSV file.")

# Combine GMST and TXx only once
combined = results.merge(gmst, left_on="Year", right_on="year")

#%% TASK 8 - 13
# TASK 8: Analyse one event
def attribution(temp, day, event_type):

    # TASK 8: Find the event year
    year = int(str(day)[:4])

    print("\nEvent:", day)
    print("Temperature:", f"{temp:,.2f}", "°C")
    
    # TASK 9: Map of the event temperature
    day_data = df[df["day"] == pd.to_datetime(day)]

    temperature_map = metadata["PIXEL_ID"].map(day_data.set_index("pixel_id")["temp_max"])

    plt.figure(figsize=(9, 7))
    plt.scatter(metadata["PIXEL_LON_CENTER"], metadata["PIXEL_LAT_CENTER"], c=temperature_map, cmap="YlOrRd", s=35)

    plt.colorbar(label="Maximum temperature [°C]")
    plt.title("Maximum temperature on " + str(day))
    plt.xlabel("Longitude [°E]")
    plt.ylabel("Latitude [°N]")
    plt.gca().set_aspect(1 / np.cos(np.deg2rad(50.5)))
    plt.show()
    
    # TASK 10: Calculate alpha, mu0 and sigma
    data = combined[combined["Year"] != year]

    x = data["gmst"]
    y = data["TXx"]

    alpha = ((x - x.mean()) * (y - y.mean())).sum() / ((x - x.mean())**2).sum()
    mu0 = y.mean() - alpha * x.mean()

    residuals = y - (mu0 + alpha * x)
    sigma = (residuals**2).mean()**0.5

    # Find GMST of the event year
    event = combined[combined["Year"] == year]
    event_gmst = event["gmst"].values[0]
    mu1 = mu0 + alpha * event_gmst
    
    # TASK 11: Regression plot and ±2 sigma band
    sorted_data = combined.sort_values("gmst")
    line = mu0 + alpha * sorted_data["gmst"]

    plt.figure(figsize=(9, 6))

    plt.scatter(x, y, color="red", label="TXx")

    plt.plot(sorted_data["gmst"], line, color="black", label="Regression line")

    plt.fill_between(sorted_data["gmst"], line - 2*sigma, line + 2*sigma, color="lightcoral", alpha=0.4, label="±2σ")

    plt.scatter(event["gmst"], event["TXx"], color="darkred", s=100, label=event_type + " (" + str(day) + ")")

    plt.xlabel("GMST [°C]")
    plt.ylabel("TXx [°C]")
    plt.title("Belgian TXx vs GMST - " + event_type)
    plt.legend()
    plt.show()

    # Check whether the event is within the band
    within_band = abs(temp - mu1) <= 2*sigma

    print("Within ±2σ band:", within_band)
    
    # TASK 12: Normal distributions
    temperatures = np.linspace(min(mu0, mu1, temp) - 4*sigma, max(mu0, mu1, temp) + 4*sigma, 200)

    plt.figure(figsize=(9, 6))

    plt.plot(temperatures, norm.pdf(temperatures, mu0, sigma), color="orange", label="Pre-industrial climate")

    plt.plot(temperatures, norm.pdf(temperatures, mu1, sigma), color="red", label="Today's climate")

    plt.axvline(temp, color="darkred", linestyle="--", label= event_type + " (" + str(day) + ")")

    plt.xlabel("TXx [°C]")
    plt.ylabel("Probability density")
    plt.title("TXx distributions: Today's vs Pre-industrial climate - " + event_type)
    plt.legend()
    plt.show()
    
    # TASK 13: Attribution metrics

    # Calculate probabilities
    p1 = norm.sf(temp, mu1, sigma)
    p0 = norm.sf(temp, mu0, sigma)

    # Calculate return periods
    T1 = 1 / p1
    T0 = 1 / p0

    # Calculate probability ratio
    PR = p1 / p0

    # Calculate change in intensity
    delta_I = alpha * event_gmst

    # Print all results with two decimal places
    print("\nATTRIBUTION RESULTS")
    print("Alpha:", f"{alpha:,.2f}")
    print("Mu0:", f"{mu0:,.2f}")
    print("Mu1:", f"{mu1:,.2f}")
    print("Sigma:", f"{sigma:,.2f}")
    print("Probability today:", f"{p1*100:,.2f}", "%")
    print("Probability pre-industrial:", f"{p0*100:,.2f}", "%")
    print("Return period today:", f"{T1:,.2f}", "years")
    print("Return period pre-industrial:", f"{T0:,.2f}", "years")
    print("Probability ratio:", f"{PR:,.2f}")
    print("Change in intensity:", f"{delta_I:,.2f}", "°C")

    # Save the calculated variables
    return locals().copy()

#%%
#Exceptionally hot event

high_temp = results["TXx"].max()

high_day = results[results["TXx"] == high_temp]["Hottest_day"].values[0]

hot_results = attribution(high_temp, high_day, "Exeptionally hot event")

#%%
# TASK 14: Request a year from the user and repeat Tasks 8–13
while True:
    selected_year = int(input(f"\nEnter a year to analyze ({start_year}–{end_year}): "))
    if start_year <= selected_year <= end_year:
        break
    print(f"Invalid year. Please enter a year between {start_year} and {end_year}.")

# Extract that year's hottest day and TXx temperature
selected_row = combined[combined["Year"] == selected_year].iloc[0]
moderate_day = selected_row["Hottest_day"]
moderate_temp = selected_row["TXx"]

print("Selected year:", selected_year)
print("Selected date:", moderate_day)
print("Actual temperature:", f"{moderate_temp:.2f}", "°C")

# Run Tasks 8–13 again for the chosen year
moderate_results = attribution(moderate_temp, moderate_day, f"Selected event ({selected_year})")
