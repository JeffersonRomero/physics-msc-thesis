# Arctic Aerosol Radiative Effects

**Alexander Romero Márquez** · MSc in Physics, University of Valladolid

This thesis examines the shortwave aerosol radiative effect during high-turbidity episodes at Ny-Ålesund, Svalbard. It uses AERONET solar photometry and inversion products to characterize aerosols and libRadtran to compare net fluxes with and without aerosols. The observation period is 2017–2024. The radiative analysis covers five selected episodes across seven dates.

[Research poster](Poster.pdf) · [Full thesis in Spanish](https://uvadoc.uva.es/handle/10324/79085)

![Hourly shortwave aerosol radiative effect at the surface and top of the atmosphere on 5 August 2018](reproduction/event-1-radiative-effect.png)

On 5 August 2018, the mean shortwave aerosol effect across the selected hours was **−10.36 W m⁻² at the surface** and **−10.03 W m⁻² at the top of the atmosphere**.

## Reproduce the archived results

From the repository root in a Miniforge terminal:

~~~sh
conda env create -f environment.yml
conda activate arctic-aerosol-radiative-effects
python reproduction/reproduce_radiative_effect.py
~~~

The script reads the archived libRadtran outputs and the original interpolated AOD workbooks. It sums the net UV, VIS and NIR fluxes for each simulation, applies the original unit conversion, and subtracts the aerosol-free result from the aerosol result at each level. It also calculates hourly ARE divided by AOD at 440 nm. The daily means of those ratios are distinct from the slopes fitted across the daily means in the poster.

The analysis aligns the three bands and the AOD by UTC hour. It checks all seven daily rows, including standard deviations, against the two archived result tables. The [Excel workbook](ARE_AFE_stats.xlsx) includes 23:00 UTC on 24 July 2020. The [text export](ARE_AFE_stats.txt) ends at 22:00 UTC on that date. The script reproduces both windows and writes the hourly and daily tables and the figure to the local results directory.

## Original notebooks and data

| Material | Contents |
| --- | --- |
| [Solar analysis](%C3%85lesund.ipynb) | Aerosol-event selection, inversion products, input generation and flux analysis |
| [Lunar analysis](%C3%85lesund-Lunar.ipynb) | Exploratory processing of lunar observations |
| [Aerosol figure](Untitled.ipynb) | Original plot comparing aerosol properties |
| Observation archives and inversion tables | AERONET solar and lunar time series, Almucantar products and Hybrid products |
| Event spreadsheets and NetCDF files | Event selections, interpolated hourly AOD, ozone, column water vapour and albedo |
| [Model inputs](INPUTS.zip) and [model outputs](OUTPUTS.zip) | Archived libRadtran files for the seven dates |

Run the following command to extract the five archives and copy the original notebooks and their related inputs into a separate workspace. Run the original notebooks from that workspace so their relative paths resolve and generated files stay separate from the originals.

~~~sh
python reproduction/prepare_workspace.py
~~~

## Regenerate the simulations

The Python reproduction above starts from the archived solver outputs. Generating those outputs again requires libRadtran 2.0.2 and a copy of the original near-infrared wavelength grid, **splineNIR.txt**. The input decks reference this file and the solver data directory through absolute paths from the original Linux environment. The grid file was absent from the uploaded repository and archives. The original solar and lunar notebooks still need an end-to-end replay.
