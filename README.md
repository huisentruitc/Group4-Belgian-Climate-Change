# Group 4 — Belgian Climate Change and Extreme Temperatures

**Environmental Programming — Assignment 4 (2026–2027)**

**Research question:** Would these temperatures happen in a world without climate change?

This project analyses daily maximum temperatures in Belgium from 1960 to 2024. The detection analysis investigates temporal trends and spatial patterns in annual temperature extremes. The attribution analysis applies the observation-based statistical method specified in the assignment to compare an exceptionally hot event with a moderate event.

## Project files

| File | Purpose |
| --- | --- |
| [Climate_Belgium_English.py](Climate_Belgium_English.py) | Main standalone Python script; implements Tasks 1–14. |
| [Group4_Climate_Change_Belgium.ipynb](Group4_Climate_Change_Belgium.ipynb) | Main Jupyter tutorial, with code, figures, methodology and documentation. |
| [environment.yml](environment.yml) | Conda environment for the script and notebook. |
| [gmst_berkeley_preindustrial.csv](gmst_berkeley_preindustrial.csv) | Provided Berkeley Earth GMST anomaly series, 1850–2024. |
| `ne_10m_admin_1_states_provinces.*` | Provided Natural Earth administrative boundaries; optional map enhancement. |
| [A4_ClimateChange_Belgium_Alyde.pdf](A4_ClimateChange_Belgium_Alyde.pdf) | Assignment instructions. |
| [Background formulas.pdf](Background%20formulas.pdf) | Statistical attribution formulas. |
| `combineddata.py`, `workingcode.py` | Earlier development scripts; not the recommended entry points. |

Use the notebook with the exact filename shown above, not the temporary `.~` notebook copy.

## Required input data

- **RMI daily gridded climate data:** 780 monthly semicolon-delimited files, from `climategrid_196001.csv` through `climategrid_202412.csv`. Obtain them from the original approved course source or the [RMI open data platform](https://opendata.meteo.be/download) (academic-user access may be required). The full raw data are not included in this repository.
- **RMI pixel metadata:** `climategrid_pixel_metadata.csv`, supplied with the climate grid data. It links pixel IDs to latitude and longitude and is required for Tasks 7 and 9. It is not currently tracked in this repository.
- **GMST:** `gmst_berkeley_preindustrial.csv`, included here. The course-provided series represents a four-year running mean of global mean surface temperature anomalies relative to 1850–1900.
- **Natural Earth:** The provided shapefile components are included. Keep the .shp, .shx, .dbf, .prj and .cpg files together. The current maps use RMI pixel coordinates rather than shapefile overlays.

Keep the large climate data and metadata in the ignored local `climateGrid/` directory, unless the group agrees on a different local layout. Do not commit the complete raw or combined datasets. Check the course and data-provider permissions before distributing any additional input data.

## Installation

1. Clone the repository using GitHub Desktop, or:

   ```bash
   git clone https://github.com/huisentruitc/Group4-Belgian-Climate-Change.git
   cd Group4-Belgian-Climate-Change
   ```

2. Extract the climate data and arrange the files as follows:

   ```text
   Group4-Belgian-Climate-Change/
   ├── Climate_Belgium_English.py
   ├── Group4_Climate_Change_Belgium.ipynb
   ├── environment.yml
   ├── gmst_berkeley_preindustrial.csv
   ├── ne_10m_admin_1_states_provinces.*
   └── climateGrid/                       # Local only; ignored by Git
       ├── climategrid_196001.csv
       ├── climategrid_196002.csv
       ├── ...
       ├── climategrid_202412.csv
       └── climategrid_pixel_metadata.csv
   ```

3. Open Anaconda Prompt or a terminal with Conda, navigate to the repository root and create the environment:

   ```bash
   conda env create -f environment.yml
   conda activate belgian-climate
   ```

   If the environment already exists, update it instead:

   ```bash
   conda env update -n belgian-climate -f environment.yml
   conda activate belgian-climate
   ```

4. Verify the imports:

   ```bash
   python -c "import numpy, pandas, xarray, matplotlib, scipy, pymannkendall, ipykernel; print('All imports successful')"
   ```

The environment targets Python 3.11. The updated environment specification has not yet been verified by a clean Conda installation. No separate installation of pathlib is required; it belongs to Python's standard library. GeoPandas is not required by the current code; install it only if implementing optional boundary overlays.

## Running the project

### Standalone Python script (recommended for the full Tasks 1–14 workflow)

From the repository root with the environment activated:

```bash
python Climate_Belgium_English.py
```

The script searches for the monthly data, pixel metadata and GMST CSV. If a file is not found, it prompts for its path. It reads the three required columns (`pixel_id`, `day`, `temp_max`) and converts the table to an xarray DataArray. Close plot windows as needed for execution to continue.

### Jupyter tutorial

Launch JupyterLab from the same activated environment:

```bash
jupyter lab
```

Open `Group4_Climate_Change_Belgium.ipynb` in the repository root and select the Python kernel associated with `belgian-climate`. If needed, register it using:

```bash
python -m ipykernel install --user --name belgian-climate --display-name "Python (belgian-climate)"
```

Run the cells sequentially, providing the paths to the RMI metadata and GMST CSV when prompted. Keep the monthly files under `climateGrid/` in the repository root: the current Task 1 notebook cell uses that location even if the earlier configuration is changed. Loading and reshaping the full dataset requires substantial RAM; avoid rerunning the import unnecessarily.

A clean-kernel execution is still required after the notebook fixes listed below.

## Analysis workflow

| Tasks | Analysis |
| --- | --- |
| 1–2 | Combine monthly temperature observations and reshape to a day-by-pixel xarray DataArray. |
| 3–4 | Compute Belgium-wide daily spatial mean maximum temperature, then the annual maximum (TXx) and its date; plot the annual series. |
| 5–6 | Mann-Kendall trend test at the 5% significance level; Sen's slope and trend line. |
| 7 | Map spatial changes in annual pixel-level TXx. The notebook compares 1961–1990 with 1991–2020 (°C); the English script calculates per-pixel Sen's slopes (°C/decade). Both are permitted methods, but their units and interpretation differ. |
| 8–9 | Select the exceptionally hot event and map daily maximum temperatures on that date. |
| 10–13 | Fit TXx against GMST excluding the event year, estimate residual spread, visualize the fitted relationship and two normal distributions, and calculate exceedance probabilities, return periods, probability ratio and intensity shift. |
| 14 | Select a moderate TXx event, repeat Tasks 8–13 and compare the results. |

The attribution analysis assumes a linear shift in the mean of a normal distribution with constant residual variance. It is a first observation-based estimate under the assignment's prescribed model, not a full climate-model attribution study. Very long estimated return periods require particular caution.

## Validation and current status

The saved notebook outputs report 780 monthly files, a combined three-column table of 32,289,120 rows, a DataArray of 23,742 days by 1,360 pixels and 65 annual TXx values. These outputs are useful checks for a run using the original course dataset.

As of 15 December 2026:

- The English script contains implementations of Tasks 1–14; a full clean-environment execution against the original dataset is still to be confirmed.
- The notebook contains saved results through Task 13 and identifies the moderate event in Task 14. Task 10 contains redundant code with an undefined variable; Task 14 still needs its full repeated analysis and comparison in the notebook.
- The notebook's flowchart, AI-use log, and team contributions need final review. Optional bootstrap uncertainty and GUI tasks are not implemented.
- Before submission, confirm the regional interpretation for Task 7 and event interpretations for Tasks 13–14, and test both entry points on a fresh clone.

## Collaboration and submission

Use GitHub Desktop to fetch and pull the latest changes, work on separate feature branches, and review pull requests before merging into `main`. Avoid editing the same notebook concurrently. The repository is public; do not commit personal data or restricted course material without permission.

The main notebook contains the code flowchart, generative AI disclosure and team contribution table. Keep these accurate and up to date, including actual AI prompts, verification steps and reused-code citations.

**Submission deadline: 21 December 2026.** Send the repository link by email to Elga Salvadore and Alyde Bles, following the assignment instructions.

## References and data sources

- [Royal Meteorological Institute of Belgium — Open Data](https://opendata.meteo.be/download): daily gridded climate observations and pixel metadata.
- [Berkeley Earth](https://berkeleyearth.org/data/): source of the provided GMST series.
- [Natural Earth](https://www.naturalearthdata.com/): provided administrative boundary data.
- Philip, S. et al. (2020). *A protocol for probabilistic extreme event attribution analyses*. Advances in Statistical Climatology, Meteorology and Oceanography, 6, 177–203.
- Assignment 4 and its accompanying background formulas (see the files listed above).
