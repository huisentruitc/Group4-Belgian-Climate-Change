# Belgian climate change and extreme temperatures

Group 4 · Environmental Programming · VUB / IUPWARE · 2026–2027

This project investigates how extreme temperatures in Belgium
have changed between 1960 and 2024. Using daily temperature
observations and global mean surface temperature anomalies,
we examine regional warming patterns and estimate how climate
change has affected the likelihood and intensity of selected
temperature events.

Start with the [Jupyter notebook](Group4_Climate_Change_Belgium.ipynb). It covers all 14 tasks, the bootstrap analysis and the interactive event explorer. It also contains the team's AI-use log, contributions and references.

## Installation

Install Conda (Miniconda or Anaconda) and clone this repository with GitHub Desktop or Git. Open Anaconda Prompt or a Conda-enabled terminal in the folder containing [environment.yml](environment.yml).

### First installation

```bash
conda env create -f environment.yml
conda activate txx-belgium
jupyter lab
```

### Update an existing txx-belgium environment

After pulling changes to `environment.yml`, close JupyterLab and run these commands from the same folder.

```bash
conda env update -n txx-belgium -f environment.yml
conda activate txx-belgium
jupyter lab
```

For later sessions, run only the activation and launch commands.

## Prepare the data

- **RMI observations.** Obtain the course dataset separately. Extract the 780 monthly CSV files and pixel metadata directly into `climateGrid/`. The folder you select must contain the CSV files themselves. Keep these data local.
- **Provincial boundaries.** Task 7 requires the [Natural Earth files](Shapefiles/). Keep the matching `.shp`, `.shx`, `.dbf` and `.prj` files together. Enter only the `.shp` path when prompted.
- **Global temperature.** Use the [GMST series](gmst_berkeley_preindustrial.csv) in the repository root.

## Run the notebook

Open [Group4_Climate_Change_Belgium.ipynb](Group4_Climate_Change_Belgium.ipynb) in JupyterLab and use the Python kernel from `txx-belgium`. Run the cells in order. Loading the full dataset processes more than 32 million rows.

These inputs reproduce the saved comparison of 2019 and 2005. Enter each value separately, without quotation marks. If your data are elsewhere, substitute their full paths.

| Section | Prompt | Example input |
| --- | --- | --- |
| 0 | Folder containing monthly files | `climateGrid` |
| 0 | Filename prefix including the trailing underscore | `climategrid_` |
| 0 | Start year | `1960` |
| 0 | End year | `2024` |
| Task 7 | Pixel metadata | `climateGrid/climategrid_pixel_metadata.csv` |
| Task 7 | Provincial shapefile | `Shapefiles/ne_10m_admin_1_states_provinces.shp` |
| Part 2 | GMST file | `gmst_berkeley_preindustrial.csv` |
| Task 14 | Moderate year from the TXx plot | `2005` |

For the default period, Task 1 should report 780 monthly files and Task 3 should produce 65 annual values. Run the bootstrap cell before using the interactive event explorer. The controls require a running Jupyter kernel.

To run Tasks 1–14 as a standalone script, use `python Group4_Climate_Change_Belgium.py` from the repository root with `txx-belgium` active. The bootstrap and interactive explorer are in the notebook.

## Repository layout

```text
Group4-Belgian-Climate-Change/
├── Group4_Climate_Change_Belgium.ipynb
├── README.md
├── environment.yml
├── .gitignore
├── gmst_berkeley_preindustrial.csv
├── Flowcharts/                       # Diagrams A–D and All_flowcharts.drawio
├── Group4_Climate_Change_Belgium.py   # Standalone analysis for Tasks 1–14
├── Documentation/                    # Assignment and background formulas
├── Shapefiles/                       # Natural Earth boundary files
└── climateGrid/                      # Local only, ignored by Git
    ├── climategrid_pixel_metadata.csv
    ├── climategrid_196001.csv
    ├── ...
    └── climategrid_202412.csv
```

## Analysis

- **Detection (Tasks 1–7).** Calculate the annual maximum of Belgium's daily spatial mean maximum temperature (TXx) and test its trend. The map shows the change in mean annual pixel maxima in °C, calculated as 1993–2024 minus 1960–1992 for the default years.
- **Attribution (Tasks 8–14).** Compare the hottest event with a user-selected event. Fit TXx against global mean surface temperature (GMST) excluding each event year, then estimate return periods, probability ratios and intensity changes.
- **Optional tasks.** Estimate 95% intervals using 1,000 bootstrap samples per event. In JupyterLab, select a year to view its map, attribution plots or bootstrap table.

## Supporting files

The [four flowcharts](Flowcharts/) illustrate the analysis. Edit [All_flowcharts.drawio](Flowcharts/All_flowcharts.drawio) and keep the exported PNG filenames unchanged so the notebook can display them.

The [assignment](Documentation/A4_ClimateChange_Belgium_Alyde.pdf) and [background formulas](Documentation/Background%20formulas.pdf) describe the method.

## References and data sources

- [Royal Meteorological Institute of Belgium — Open Data](https://opendata.meteo.be/download) — daily gridded climate observations and pixel metadata.
- [Berkeley Earth](https://berkeleyearth.org/data/) — source of the provided GMST series.
- [Natural Earth](https://www.naturalearthdata.com/) — provided administrative boundary data.
- Philip, S. et al. (2020). *A protocol for probabilistic extreme event attribution analyses*. Advances in Statistical Climatology, Meteorology and Oceanography, 6, 177–203.
