# -*- coding: utf-8 -*-
# Climate change in Belgium — Tasks 1–14 (Reproducible Version)
# Run the cells (# %%) in order in Spyder, or run the full script from the repository root.

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import pymannkendall as mk
from scipy.stats import norm

# %% CONFIGURATION — Portable file discovery (no hardcoded user paths)
START_YEAR = 1960
END_YEAR = 2024

# Uses the script's folder when run as a file, or the current working directory in interactive mode.
BASE_DIR = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()


def find_file(search_dirs, pattern, prompt_label):
    """Search candidate directories recursively for a file; prompt the user if not found."""
    seen = set()
    for directory in search_dirs:
        if directory is None:
            continue
        resolved = Path(directory).resolve()
        if resolved in seen or not resolved.is_dir():
            continue
        seen.add(resolved)
        matches = sorted(resolved.rglob(pattern))
        if matches:
            return matches[0]

    while True:
        user_input = input(f"Enter the full path to {prompt_label}: ").strip('"\' ')
        candidate = Path(user_input)
        if candidate.is_file():
            return candidate
        if candidate.is_dir():
            matches = sorted(candidate.rglob(pattern))
            if matches:
                return matches[0]
        print(f"Could not find '{pattern}' in {candidate}. Please try again.")


# Locate the monthly CSV folder (handles both climateGrid/ and nested climateGrid/climateGrid/).
first_csv = find_file(
    [BASE_DIR],
    f"climategrid_{START_YEAR}01.csv",
    "your climateGrid folder (or climategrid_196001.csv)",
)
DATA_DIR = first_csv.parent

# Search the repo root and DATA_DIR neighbors for the metadata and GMST files.
SEARCH_DIRS = [BASE_DIR, DATA_DIR, DATA_DIR.parent, DATA_DIR.parent.parent]
METADATA_FILE = find_file(
    SEARCH_DIRS,
    "climategrid_pixel_metadata.csv",
    "climategrid_pixel_metadata.csv",
)
GMST_FILE = find_file(
    SEARCH_DIRS,
    "gmst*preindustrial*.csv",
    "gmst_berkeley_preindustrial.csv",
)

print("Monthly CSV folder:", DATA_DIR)
print("Pixel metadata file:", METADATA_FILE)
print("GMST file:", GMST_FILE)

# %% TASK 1 — Read data
# Read all monthly files (1960–2024) and concatenate their rows.
tables = []
for year in range(START_YEAR, END_YEAR + 1):
    for month in range(1, 13):
        file_path = DATA_DIR / f"climategrid_{year}{month:02d}.csv"
        if not file_path.is_file():
            raise FileNotFoundError(f"Missing expected monthly file: {file_path}")
        tables.append(
            pd.read_csv(file_path, sep=";", usecols=["day", "pixel_id", "temp_max"])
        )

data = pd.concat(tables, ignore_index=True)
del tables  # Free RAM; only temp_max is needed for this analysis.
print(f"Loaded {len(data):,} rows across {END_YEAR - START_YEAR + 1} years.")

# %% TASK 2 — Xarray
# The MultiIndex (day, pixel_id) becomes two dimensions in a DataArray.
data["day"] = pd.to_datetime(data["day"])
temperature = data.set_index(["day", "pixel_id"])["temp_max"].to_xarray()
del data  # The temperatures are now stored in the DataArray.
print("DataArray shape (day, pixel_id):", temperature.shape)

# %% TASK 3 — Annual Belgian TXx
# First calculate the spatial mean for each day, then the maximum for each year.
belgium = temperature.mean(dim="pixel_id")
TXx = belgium.groupby("day.year").max(dim="day")
TXx1 = TXx.to_pandas().rename("temp_max")  # Explicit name prevents KeyError in Task 10.

# idxmax returns the date of the maximum, not the temperature itself.
hottest_day = belgium.groupby("day.year").map(lambda x: x.idxmax(dim="day"))
result = pd.DataFrame({
    "day": pd.to_datetime(hottest_day.to_pandas()),
    "temp_max": TXx1,
})
print(result.to_string())

# %% TASK 4 — Annual TXx plot
fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(TXx.year, TXx.values, marker="o", markersize=4, label="Annual TXx")
ax.set_xlabel("Year")
ax.set_ylabel("TXx (°C)")
ax.set_title(f"Annual TXx in Belgium ({START_YEAR}–{END_YEAR})")
ax.grid(True, linestyle="--", alpha=0.4)
ax.legend()
plt.tight_layout()
plt.show()

# %% TASK 5 — Mann-Kendall and Sen's slope
# Mann-Kendall tests trend direction and significance; Sen estimates trend magnitude.
mk_result = mk.original_test(TXx.values, alpha=0.05)
print("Trend:", mk_result.trend)
print("P-value:", mk_result.p)
print("Significant:", mk_result.h)
print("Sen's slope (°C/year):", mk_result.slope)
print("Sen's slope (°C/decade):", mk_result.slope * 10)

# %% TASK 6 — Trend line
# t starts at 0 because the Sen intercept corresponds to the first time step.
t = np.arange(len(TXx))
trend_line = mk_result.slope * t + mk_result.intercept

fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(TXx.year, TXx.values, marker="o", markersize=4, label="Annual TXx")
ax.plot(
    TXx.year,
    trend_line,
    color="red",
    linewidth=2,
    label=f"Sen's slope ({mk_result.slope * 10:+.2f} °C/decade)",
)
ax.set_xlabel("Year")
ax.set_ylabel("TXx (°C)")
ax.set_title(f"Annual TXx in Belgium ({START_YEAR}–{END_YEAR})")
ax.grid(True, linestyle="--", alpha=0.4)
ax.legend()
plt.tight_layout()
plt.show()

# %% TASK 7 — Spatial trends
# Annual maximum for each pixel, without spatial averaging.
TXx_pixel = temperature.groupby("day.year").max(dim="day")
slopes = []
p_values = []
for p in TXx_pixel.pixel_id.values:
    series = TXx_pixel.sel(pixel_id=p)  # Annual values for pixel p.
    test = mk.original_test(series.values, alpha=0.05)
    slopes.append(test.slope * 10)  # °C per decade.
    p_values.append(test.p)

pixel_trends = pd.DataFrame({
    "pixel_id": TXx_pixel.pixel_id.values,
    "slope": slopes,
    "p_value": p_values,
})

metadata = pd.read_csv(METADATA_FILE, sep=";")
metadata = metadata.rename(columns={
    "PIXEL_ID": "pixel_id",
    "PIXEL_LAT_CENTER": "latitude",
    "PIXEL_LON_CENTER": "longitude",
})

# Merge matches pixel IDs, not row positions.
map_data = pixel_trends.merge(metadata, on="pixel_id")

fig, ax = plt.subplots(figsize=(10, 8))
scatter = ax.scatter(
    map_data["longitude"],
    map_data["latitude"],
    c=map_data["slope"],
    cmap="YlOrRd",
    marker="s",
    s=20,
)
fig.colorbar(scatter, ax=ax, label="Sen's slope (°C/decade)")
ax.set_xlabel("Longitude (°E)")
ax.set_ylabel("Latitude (°N)")
ax.set_title(f"Spatial trends in TXx in Belgium ({START_YEAR}–{END_YEAR})")
# Approximately correct for the different distances per degree of longitude and latitude.
ax.set_aspect(1 / np.cos(np.deg2rad(50.5)), adjustable="box")
plt.tight_layout()
plt.show()

# %% TASK 8 — Extreme event
# loc selects by year label; return provides the date and temperature.
def DayAndTemp(year):
    day, temp = result.loc[year]
    print(f"Year: {year} | Day: {day:%Y-%m-%d} | Temperature: {temp:.2f} °C")
    return day, temp


event_year = int(TXx1.idxmax())  # Selects 2019 for the 1960–2024 Belgian dataset.
event_day, event_temp = DayAndTemp(event_year)

# %% TASK 9 — Event map
# Select one day, convert to a DataFrame and attach the coordinates.
def DayPlot(date_str):
    day_max_temp = (
        temperature.sel(day=date_str)
        .to_dataframe(name="temp_max")
        .reset_index()
    )
    map_data2 = day_max_temp.merge(metadata, on="pixel_id")

    fig, ax = plt.subplots(figsize=(10, 8))
    scatter2 = ax.scatter(
        map_data2["longitude"],
        map_data2["latitude"],
        c=map_data2["temp_max"],
        cmap="YlOrRd",
        marker="s",
        s=20,
    )
    fig.colorbar(scatter2, ax=ax, label="Maximum temperature (°C)")
    ax.set_xlabel("Longitude (°E)")
    ax.set_ylabel("Latitude (°N)")
    ax.set_title(f"Daily maximum temperature on {date_str}")
    ax.set_aspect(1 / np.cos(np.deg2rad(50.5)), adjustable="box")
    plt.tight_layout()
    plt.show()


DayPlot(event_day.strftime("%Y-%m-%d"))

# %% TASKS 10–13 — Reusable attribution analysis
# GMST is an anomaly relative to 1850–1900; TXx is an absolute temperature.
gmst = pd.read_csv(GMST_FILE, sep=None, engine="python", encoding="utf-8-sig")
gmst.columns = gmst.columns.str.strip().str.lower()
gmst = gmst.set_index("year")

# axis=1: combine columns side by side; inner: retain only shared year labels.
combined = pd.concat([gmst[["gmst"]], TXx1], axis=1, join="inner")


# One function for both event years; the calculations remain the same.
def Attribution(event_year):
    # TASK 10 — Regression: exclude the event year so it does not influence the fit.
    fit_data = combined.drop(event_year)
    x = fit_data["gmst"]
    y = fit_data["temp_max"]
    alpha, mu0 = np.polyfit(x, y, 1)  # Degree 1: slope and intercept (least squares).
    y_pred = alpha * x + mu0
    residuals = y - y_pred  # Observed minus predicted, for each year.
    sigma = np.std(residuals)  # Spread around the fitted line (ddof=0).
    event_gmst = combined.loc[event_year, "gmst"]
    event_txx = combined.loc[event_year, "temp_max"]

    # TASK 11 — Plot the fitted line, observations, spread band and event.
    x_line = np.linspace(min(x.min(), event_gmst), max(x.max(), event_gmst), 100)
    y_line = alpha * x_line + mu0

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.scatter(x, y, label="Annual TXx")
    ax.plot(x_line, y_line, color="red", label="Regression line")
    ax.fill_between(
        x_line,
        y_line - 2 * sigma,
        y_line + 2 * sigma,
        color="red",
        alpha=0.2,
        label="±2σ",
    )
    ax.scatter(event_gmst, event_txx, color="black", s=80, zorder=5, label=f"Event {event_year}")
    ax.set_xlabel("GMST anomaly (°C)")
    ax.set_ylabel("TXx (°C)")
    ax.set_title(f"Belgian TXx against GMST — {event_year}")
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend()
    plt.tight_layout()
    plt.show()

    event_pred = alpha * event_gmst + mu0
    within_band = abs(event_txx - event_pred) <= 2 * sigma

    # TASK 12 — Normal distributions with the same sigma (model assumption).
    # mu0: pre-industrial mean (GMST=0); mu1: mean TXx in the event-year climate.
    mu1 = mu0 + alpha * event_gmst
    temp_range = np.linspace(
        min(mu0, mu1, event_txx) - 4 * sigma,
        max(mu0, mu1, event_txx) + 4 * sigma,
        500,
    )
    pdf_preindustrial = norm.pdf(temp_range, mu0, sigma)
    pdf_today = norm.pdf(temp_range, mu1, sigma)

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(temp_range, pdf_preindustrial, color="blue", label="Pre-industrial climate")
    ax.plot(temp_range, pdf_today, color="red", label=f"Climate in {event_year}")
    ax.axvline(event_txx, color="black", linestyle="--", label=f"Event {event_year} ({event_txx:.2f} °C)")
    ax.set_xlabel("TXx (°C)")
    ax.set_ylabel("Probability density")
    ax.set_title(f"TXx probability distributions — {event_year}")
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend()
    plt.tight_layout()
    plt.show()

    # TASK 13 — sf = survival function: area under the curve to the right of event_txx.
    p0 = norm.sf(event_txx, mu0, sigma)
    p1 = norm.sf(event_txx, mu1, sigma)
    T0 = 1 / p0 if p0 > 0 else np.inf  # Average return period in years.
    T1 = 1 / p1 if p1 > 0 else np.inf
    PR = p1 / p0 if p0 > 0 else np.inf  # Likelihood ratio in event-year vs. pre-industrial climate.
    delta_I = alpha * event_gmst  # Shift between the two means, in °C.

    return {
        "Event year": event_year,
        "Event temperature (°C)": event_txx,
        "Alpha": alpha,
        "Mu0 (°C)": mu0,
        "Mu1 (°C)": mu1,
        "Sigma (°C)": sigma,
        "Within ±2σ band": within_band,
        "Probability pre-industrial": p0,
        "Probability today": p1,
        "Return period pre-industrial (yr)": T0,
        "Return period today (yr)": T1,
        "Probability ratio": PR,
        "Change in intensity (°C)": delta_I,
    }


extreme_results = Attribution(event_year)
print(pd.Series(extreme_results))

# %% TASK 14 — Moderate event
# Select the year whose TXx is closest to the median across years present in both datasets.
median_txx = combined["temp_max"].median()
moderate_year = int((combined["temp_max"] - median_txx).abs().idxmin())
moderate_day, moderate_temp = DayAndTemp(moderate_year)
DayPlot(moderate_day.strftime("%Y-%m-%d"))
moderate_results = Attribution(moderate_year)

comparison = pd.DataFrame({
    "Extreme event": extreme_results,
    "Moderate event": moderate_results,
})
print(comparison)
