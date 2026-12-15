---
title: "Use it on your own survey"
---

A checklist from raw GPS to a file you can release. Work on a secure machine: until step 6, your
files contain true coordinates.

## 1. Prepare the coordinates

- **Decide the unit you will publish.** DHS publishes one point per cluster (enumeration area).
  If you publish cluster points, compute one point per cluster first (for example the mean of
  household GPS, or the EA centroid); the package displaces every row independently.
- **Clean the GPS.** Longitude and latitude in decimal degrees (WGS84), numeric, no missing
  values. Fix or drop obvious errors (zeros, swapped latitude/longitude). Points outside every
  admin unit are dropped and logged anyway, but it's better to know why.
- **Add an urban/rural column** that uses the survey's own classification.

Check the table before you start:

```python
from spatial_anonymization import validate_input_schema
validate_input_schema(df, lon_col="lon", lat_col="lat",
                      urban_rural_col="urban_rural", urban_value="urban", rural_value="rural")
```

## 2. Choose the admin boundaries

Displaced points stay in the same admin unit as the true point, so choose the level carefully:

- Use **the same boundaries and level as the admin codes you publish** with the survey (for
  example, traditional authorities if your data release includes TA codes). Otherwise a
  displaced point may contradict the admin codes in the data.
- Prefer the **official boundaries the survey used** (from the national statistics office). The
  automatic download from geoBoundaries or GADM is a convenient fallback.
- Very small units (city wards, for example) leave little room to move a point. Expect more
  attempts (raise `max_attempts`) and check the log for failures.

## 3. Choose the settings

Start from the DHS preset. Decide, and write down why:

- Maximum distances for urban and rural points (DHS: 2 km and 5 km).
- The share of rural points sent up to 10 km (`rural_extra_proportion`). The preset uses 10%, a
  deliberate departure from DHS's 1%; pass `0.01` if you must match DHS.
- Whether to keep points out of water (`enforce_water_constraint=True`).
- Whether any column besides the coordinates reveals location, such as village names or GPS
  accuracy fields. List them in `public_drop_cols`.

## 4. Run

```python
import pandas as pd
from spatial_anonymization import anonymize_survey_coordinates

df = pd.read_stata("ea_gps.dta")          # or read_csv

df_anon = anonymize_survey_coordinates(
    df=df,
    lon_col="lon_ea_ctr",
    lat_col="lat_ea_ctr",
    urban_rural_col="urban_rural",
    method="dhs",
    country_iso3="MWI",
    admin_boundaries="boundaries/nso_adm3.shp",
    admin_level=3,
    max_attempts=5000,
    n_workers=12,
    relax_admin_constraint_on_failure=False,
    output_dir="anonymization",
    public_drop_cols=["village_name"],
)
```

Don't set `random_seed` for a production run unless you need to reproduce it, and if you do, keep
the seed with the confidential data.

## 5. Review

- **Run log** (`processing_logs/processing_log.txt`): how many points were dropped (outside the
  boundaries) and how many failed. Investigate each one. Failed points are not in the output.
- **Distances**: `diagnostics.displacement_statistics(...)`. Urban points should not exceed 2 km
  and rural points 5 km, except the extra group at up to 10 km.
- **Admin check**: `diagnostics.admin_boundary_check(...)` should report 0 escaped. If you used
  `relax_admin_constraint_on_failure=True`, the flagged points will appear as escaped.
- **Map**: `plot_before_after(...)` for a visual check. It shows true locations: internal only.

See [Outputs and privacy](outputs.md) for every file and column.

## 6. Release

- Publish **only** `output_data/anonymized_public.csv` (or `.geojson`), after reviewing every
  column in it.
- Never publish the DataFrame returned by the function: it contains true coordinates. By default
  nothing written to disk contains them; if you passed `save_true_coordinates=True`, never publish
  `anonymized.csv` or the `intermediate_data/` files either.
- Share `params.yaml` with your documentation, so users know how the coordinates were displaced
  (but not the seed).
- Tell data users what the displacement means for analysis: published points can be up to 2, 5 or
  10 km from the true location, so link them to buffered or area-level geographic data rather than
  to exact point values.

The [Full usage example](tutorials/your-survey-template.ipynb) notebook follows these steps; copy it and
replace the paths and column names.
