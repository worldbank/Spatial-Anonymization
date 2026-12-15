# spatial-anonymization

The `spatial-anonymization` package is a Python package developed by the
Geospatial Operations Support Team (GOST) within the Development Data Group at the World Bank. It
anonymizes geographic coordinates, such as GPS locations collected in household surveys, so that
they can be released publicly. Each location is moved a random distance, kept within a set maximum
and inside its original administrative area. Researchers and analysts can use the anonymized
coordinates to generate geospatial variables, such as distance to markets, rainfall or flood risk,
and link them to the survey microdata. This adds valuable geographic context to the analysis without
revealing where respondents live.

The anonymization techniques build on the [DHS geographic displacement
procedure](https://www.dhsprogram.com/pubs/pdf/SAR7/SAR7.pdf) and the [UNSD guidelines on spatial
anonymization](https://unstats.un.org/unsd/statcom/52nd-session/documents/BG-3l-Spatial_Anonymization-E.pdf),
and extend them. The package adds options such as displacement radii set by local population density
and a choice of which administrative boundaries points must stay within. It also records diagnostics
for every run, and new techniques continue to be developed and tested ([how the methods compare with
DHS](https://worldbank.github.io/Spatial-Anonymization/methodology.html#comparison-with-the-dhs-procedure)).
One function call displaces every point and saves a public file without the true coordinates, plus a
record of the settings and checks used. It is free and open source, and needs no ArcGIS or other
paid software.

📖 **Documentation:** [worldbank.github.io/Spatial-Anonymization](https://worldbank.github.io/Spatial-Anonymization)

**Status: v0.1.0 alpha.** The DHS method is in production use (Malawi IHS6). The
population-threshold option is experimental. Donut masking and population-adaptive presets are
planned.

## Try it in your browser

Run the [Quickstart with synthetic data](notebooks/spatial_anonymization_quickstart.ipynb) notebook, with nothing
to install:

[![Launch Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/worldbank/Spatial-Anonymization/main?urlpath=lab/tree/notebooks/spatial_anonymization_quickstart.ipynb)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/worldbank/Spatial-Anonymization/blob/main/notebooks/spatial_anonymization_quickstart.ipynb)
[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/worldbank/Spatial-Anonymization?quickstart=1)

- **Binder:** no account needed; may take a few minutes to start.
- **Colab:** needs a Google account; the first cell installs the package automatically (about a
  minute); click "Run anyway" if warned.
- **Codespaces:** needs a free GitHub account; most reliable when many people start at once.

If none start, explore the maps on [this page of the docs](https://worldbank.github.io/Spatial-Anonymization/tutorials/spatial-anonymization-quickstart.html).

## How it works

1. **Select a radius** for each point from its urban/rural class (DHS preset: 2 km urban, 5 km
   rural, a subset of rural points up to 10 km), or from a population threshold (experimental).
2. **Displace** the point at a random bearing and distance within that radius.
3. **Check constraints**: the new point must stay in the same admin unit as the true point, and
   optionally off water. If it fails, draw again.

Details: [How it works](https://worldbank.github.io/Spatial-Anonymization/methodology.html).

## Install

Python 3.10 or later:

```bash
pip install git+https://github.com/worldbank/Spatial-Anonymization.git
```

The geospatial libraries (including GDAL) come as wheels, so no separate GDAL install is needed.
Step-by-step instructions for people new to Python are in the
[installation guide](https://worldbank.github.io/Spatial-Anonymization/installation.html).

## Quickstart

The package ships a small synthetic dataset (Zomba, Malawi), so you can try it straight away,
offline:

```python
from spatial_anonymization import anonymize_survey_coordinates, load_sample_data, sample_data_path

df_ea, admin = load_sample_data()   # synthetic points + public admin boundaries

df_anon = anonymize_survey_coordinates(
    df=df_ea,
    lon_col="lon_ea_ctr",
    lat_col="lat_ea_ctr",
    urban_rural_col="urban_rural",
    method="dhs",
    country_iso3="MWI",
    admin_boundaries=sample_data_path("zomba_admin3.geojson"),
    admin_level=3,
    max_attempts=5000,
    output_dir="outputs",
)
```

Every run with `output_dir` writes:

- `output_data/anonymized_public.csv` and `.geojson`: **the files to publish** (no true coordinates);
- `processing_logs/params.yaml`: the exact settings used;
- `processing_logs/processing_log.txt`: a run log listing dropped and failed points.

Then check the results with `diagnostics.displacement_statistics`, `diagnostics.admin_boundary_check`
and `plot_before_after` (see the tutorial).

> [!WARNING]
> **True coordinates.** The DataFrame returned by `anonymize_survey_coordinates` keeps the true
> coordinates for diagnostics: never publish it. By default no file written to disk contains true
> coordinates; publish only the `anonymized_public.*` files. If you pass
> `save_true_coordinates=True` for QA, keep `anonymized.csv` and `intermediate_data/` private.

## Tutorials

| Notebook | What it shows |
| --- | --- |
| [Quickstart with synthetic data](notebooks/spatial_anonymization_quickstart.ipynb) | The full workflow on synthetic data: interactive maps of the inputs, a fixed-radius and a population-adaptive run, the public file and the run log. |
| [Full usage example](notebooks/getting_started.ipynb) | Every step for real survey data, as a template (outputs cleared). |
| [Downloading geospatial inputs](notebooks/downloading_geospatial_inputs.ipynb) | Download admin boundaries, population rasters and water bodies. |

To use it on your own data, follow the checklist in
[Use it on your own survey](https://worldbank.github.io/Spatial-Anonymization/your-survey.html).

## Development

```bash
git clone https://github.com/worldbank/Spatial-Anonymization.git
cd Spatial-Anonymization
pip install -e ".[dev,notebook]"
pytest -m "not download"          # offline tests

pip install -r docs/requirements.txt   # plus Quarto itself: https://quarto.org
cd docs && quartodoc build && quarto preview   # opens the site in your browser
```

This package is developed as part of DECAT's Survey Geo-enhancement project.
