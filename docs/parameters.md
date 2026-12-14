# Parameters

Everything goes through one function, `anonymize_survey_coordinates`. Most parameters are
optional: if you leave one out (or pass `None`), it takes the value from the preset, which is the
DHS preset unless you choose otherwise. The full signature is in the
[API reference](api.md#spatial_anonymization.api.anonymize_survey_coordinates).

## Your data

| Parameter | What it is | Default |
| --- | --- | --- |
| `df` | Your survey points as a pandas DataFrame, one row per point. | required |
| `lon_col`, `lat_col` | Names of the longitude and latitude columns (decimal degrees, WGS84). | `"lon"`, `"lat"` |
| `urban_rural_col` | Name of the urban/rural column. Without it, every point gets `max_distance`. | `None` |
| `urban_value`, `rural_value` | The values in that column that mean urban and rural. | `"urban"`, `"rural"` |
| `country_iso3` | ISO3 country code, e.g. `"MWI"`. Used to download boundaries if you don't provide them. | required |

## Method and radius (step 1)

| Parameter | What it is | DHS preset |
| --- | --- | --- |
| `method` | `"dhs"`. (`"population_adaptive"` is experimental and set through `config`.) | `"dhs"` |
| `urban_max_distance` | Maximum displacement for urban points, in metres. | 2000 |
| `rural_max_distance` | Maximum displacement for rural points, in metres. | 5000 |
| `rural_extra_max_distance` | Larger maximum for a random subset of rural points, in metres. | 10000 |
| `rural_extra_proportion` | Share of rural points (0–1) that get the larger maximum. The preset's 10% is a deliberate departure from DHS SAR7's 1%; pass `0.01` to match DHS ([why](methodology.md#differences-from-the-dhs-procedure)). | 0.1 |
| `max_distance` | Maximum for points with no urban/rural class, in metres. | 5000 |
| `config` | A complete `AnonymizationParams` object; overrides all of the above. | `None` |

## Constraints (step 3)

| Parameter | What it is | Default |
| --- | --- | --- |
| `admin_boundaries` | Path to a shapefile/GeoJSON, or a GeoDataFrame, with one polygon per admin unit. Displaced points must stay in the same unit as the true point. If `None`, boundaries are downloaded from geoBoundaries (GADM as fallback). | `None` |
| `admin_level` | Admin level of those boundaries (0 = country, 1 = region, 2 = district, 3 = e.g. traditional authority). | 2 |
| `enforce_admin_boundary` | Apply the same-admin-unit constraint. | `True` |
| `enforce_water_constraint` | Reject candidates that fall in water. | `False` |
| `water_boundaries` | Water polygons to avoid. If `None` and the water constraint is on, downloaded from OpenStreetMap. | `None` |
| `max_attempts` | Draws per point before giving up. Raise it for small admin units. | 100 |
| `relax_admin_constraint_on_failure` | If a point still fails, retry without the admin constraint and flag it `relaxed_admin=True`. | `False` |

## Running and outputs

| Parameter | What it is | Default |
| --- | --- | --- |
| `output_dir` | Folder for outputs, logs and `params.yaml`. Without it, nothing is written to disk. | `None` |
| `save_true_coordinates` | Also write internal QA files that contain the true coordinates. By default no file written by the run contains them. Never publish these files. | `False` |
| `public_drop_cols` | Extra columns to leave out of the public-release file (e.g. village names). | `None` |
| `n_workers` | Parallel worker processes. `None` uses all cores; `1` runs sequentially. | `None` |
| `random_seed` | Seed for reproducible runs. Only reproducible with `n_workers=1`. Keep it private. | `None` |
| `out_lon_col`, `out_lat_col` | Names of the displaced coordinate columns. | `"lon_anon"`, `"lat_anon"` |
| `population_raster` | Path to a population raster (e.g. WorldPop), to report the population around each displaced point. | `None` |
| `extract_displaced_population` | Add `pop_within_<r>m` when a population raster is available. | `True` |

## Presets

A preset is a ready-made set of the parameters above. The package currently ships one:

```python
from spatial_anonymization.config.presets import DHS, print_preset
print_preset(DHS)
```

To change one value and keep the rest, pass it directly
(`anonymize_survey_coordinates(..., rural_extra_proportion=0.01)`) or build a modified copy:

```python
from dataclasses import replace
my_config = replace(DHS, urban_max_distance=3000)
anonymize_survey_coordinates(df, country_iso3="MWI", config=my_config, ...)
```

The settings actually used are saved to `processing_logs/params.yaml` on every run.
