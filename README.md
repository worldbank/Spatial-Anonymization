# spatial-anonymization

📖 **Documentation:** [worldbank.github.io/Spatial-Anonymization](https://worldbank.github.io/Spatial-Anonymization)

**spatial-anonymization** is a Python package from the World Bank's Development Data Group
(DECAT) for displacing survey GPS coordinates before release. Given confidential household or
cluster coordinates, it produces anonymized coordinates that can be published and linked to
geographic data, with a much lower risk of re-identifying respondents.

It follows the [DHS geographic displacement procedure](https://www.dhsprogram.com/pubs/pdf/SAR7/SAR7.pdf)
and the [UNSD guidance on spatial anonymization](https://unstats.un.org/unsd/statcom/52nd-session/documents/BG-3l-Spatial_Anonymization-E.pdf).
It is free and open source, and needs no ArcGIS or other paid software.

**Status: v0.1.0 alpha.** The DHS method is in production use (Malawi IHS6). The
population-threshold option is experimental. Donut masking and population-adaptive presets are
planned.

## How it works

1. **Select a radius** for each point from its urban/rural class (DHS preset: 2 km urban, 5 km
   rural, a subset of rural points up to 10 km), or from a population threshold (experimental).
2. **Displace** the point at a random bearing and distance within that radius.
3. **Check constraints**: the new point must stay in the same admin unit as the true point, and
   optionally off water. If it fails, draw again.

Details: [How it works](https://worldbank.github.io/Spatial-Anonymization/methodology/).

## Install

Python 3.10 or later:

```bash
pip install git+https://github.com/worldbank/Spatial-Anonymization.git
```

The geospatial libraries (including GDAL) come as wheels, so no separate GDAL install is needed.
Step-by-step instructions for people new to Python are in the
[installation guide](https://worldbank.github.io/Spatial-Anonymization/installation/).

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
> coordinates for diagnostics, and by default `output_data/anonymized.csv` and the files in
> `intermediate_data/` contain them too. Publish only the `anonymized_public.*` files, or pass
> `save_true_coordinates=False` so that nothing written to disk contains true coordinates.

## Tutorials

| Notebook | What it shows |
| --- | --- |
| [Usage Examples](notebooks/usage_examples.ipynb) | The full workflow on synthetic data: inputs → one function call → maps, diagnostics, `params.yaml`, the public file. Runs offline. |
| [Template: your own survey](notebooks/getting_started.ipynb) | The same steps for real survey data (outputs cleared). |
| [Downloading geospatial inputs](notebooks/downloading_geospatial_inputs.ipynb) | Download admin boundaries, population rasters and water bodies. |

To use it on your own data, follow the checklist in
[Use it on your own survey](https://worldbank.github.io/Spatial-Anonymization/your-survey/).

## Development

```bash
git clone https://github.com/worldbank/Spatial-Anonymization.git
cd Spatial-Anonymization
pip install -e ".[dev,notebook]"
pytest -m "not download"          # offline tests

pip install -r docs/requirements.txt
mkdocs serve                       # preview: http://127.0.0.1:8000/Spatial-Anonymization/
```

This package is developed as part of DECAT's Survey Geo-enhancement project.
