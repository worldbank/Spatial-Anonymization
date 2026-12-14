# Spatial Anonymization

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
DHS](methodology.md#differences-from-the-dhs-procedure)). One function call displaces every point
and saves a public file without the true coordinates, plus a record of the settings and checks used.
It is free and open source, and needs no ArcGIS or other paid software.

<span class="status-tag">v0.1.0 alpha</span>

![True and displaced locations for synthetic points in Zomba, Malawi](assets/demo/before_after.png)

*True (dark) and displaced (teal) locations for synthetic points in Zomba, Malawi. Right: each
point moves within its maximum radius (dashed) and stays inside its own admin unit (shaded).*

## How it works, in three steps

1. **Select a radius** for each point: from its urban/rural class (2 km urban, 5 km rural, with
   a subset of rural points up to 10 km), or from a population threshold (experimental).
2. **Displace** the point at a random bearing and a random distance within that radius.
3. **Check constraints**: the new point must fall in the same admin unit as the true point, and
   optionally not in water. If it fails, draw again.

Read more in [How it works](methodology.md).

## Quickstart

Install (Python 3.10 or later):

```bash
pip install git+https://github.com/worldbank/Spatial-Anonymization.git
```

Run it on the built-in synthetic sample:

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
    output_dir="outputs",
)
```

`outputs/anonymization_outputs/output_data/anonymized_public.csv` is the file you would publish.
The [Usage Examples](tutorials/usage-examples.ipynb) tutorial walks through the same run and
reviews the results.

!!! warning "The returned DataFrame still contains the true coordinates"
    `anonymize_survey_coordinates` returns the true coordinates alongside the displaced ones, so
    you can run diagnostics. Never publish that DataFrame. By default no file written to disk
    contains true coordinates; **publish only the `anonymized_public.*` files**. If you pass
    `save_true_coordinates=True` for QA, keep `anonymized.csv` and `intermediate_data/` private.
    See [Outputs and privacy](outputs.md).

## Status

| Feature | Status |
| --- | --- |
| DHS-style displacement with admin-unit constraint | In production use (Malawi IHS6) |
| Water constraint | Available |
| Population-threshold radius | Experimental |
| Donut masking, population-adaptive radius presets | Planned |

## Where next

- [Installation](installation.md): step by step, including for people new to Python.
- [Use it on your own survey](your-survey.md): a checklist from data preparation to release.
- [API reference](api.md): every function and parameter.
