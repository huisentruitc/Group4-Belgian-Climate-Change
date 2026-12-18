# Belgian climate change and extreme temperatures

Group 4 · Environmental Programming · VUB / IUPWARE · 2026–2027

Start with the [Jupyter notebook](Group4_Climate_Change_Belgium.ipynb). It covers all 14 tasks, the bootstrap analysis and the interactive event explorer. It also contains the team's AI-use log, contributions and references.

## Run the notebook

1. Clone this repository and open Anaconda Prompt or a terminal in the repository root.
2. Obtain the RMI grid data from the approved course source. Extract the 780 monthly CSVs and pixel metadata into `climateGrid/` as shown below. Keep this folder local. The [GMST series](gmst_berkeley_preindustrial.csv) is already included.
3. Create the environment once, then activate it and launch JupyterLab.

   ```bash
   conda env create -f environment.yml
   conda activate belgian-climate
   jupyter lab
   ```

   If the environment already exists, use `conda env update -n belgian-climate -f environment.yml` in place of the first command.

4. Open `Group4_Climate_Change_Belgium.ipynb` with the environment's Python kernel. Run the cells in order. Allow time and memory for the 32 million observations in the full dataset.

| Prompt | What to enter |
| --- | --- |
| Section 0, if the data folder is missing | The path to the folder containing the monthly CSVs |
| Task 7 | `climateGrid/climategrid_pixel_metadata.csv` |
| Start of Part 2 | `gmst_berkeley_preindustrial.csv` |
| Task 14 | A year with moderate TXx from the annual plot, different from the hottest year |

The example paths assume JupyterLab starts in the repository root. If your data are elsewhere, enter the full paths when prompted.

## Repository layout

```text
Group4-Belgian-Climate-Change/
├── Group4_Climate_Change_Belgium.ipynb
├── README.md
├── environment.yml
├── .gitignore
├── gmst_berkeley_preindustrial.csv
├── Flowcharts/                       # Diagrams A–D and All_flowcharts.drawio
├── Scripts/                          # Alternative and earlier Python scripts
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

The [four flowcharts](Flowcharts/) follow the notebook. Edit [All_flowcharts.drawio](Flowcharts/All_flowcharts.drawio) and keep the exported PNG filenames unchanged so the notebook can display them.

[Climate_Belgium_English.py](Scripts/Climate_Belgium_English.py) is an alternative implementation of Tasks 1–14. It maps pixel trends in °C per decade and selects the event nearest the median TXx automatically. The other [scripts](Scripts/) are development versions. None are required to run the notebook.

The [assignment](Documentation/A4_ClimateChange_Belgium_Alyde.pdf) and [background formulas](Documentation/Background%20formulas.pdf) describe the method. The notebook plots RMI pixel coordinates directly. Keep the optional [Natural Earth files](Shapefiles/) together if using boundary overlays.

## References and data sources

- [Royal Meteorological Institute of Belgium — Open Data](https://opendata.meteo.be/download): daily gridded climate observations and pixel metadata.
- [Berkeley Earth](https://berkeleyearth.org/data/): source of the provided GMST series.
- [Natural Earth](https://www.naturalearthdata.com/): provided administrative boundary data.
- Philip, S. et al. (2020). *A protocol for probabilistic extreme event attribution analyses*. Advances in Statistical Climatology, Meteorology and Oceanography, 6, 177–203.
