# Outputs and privacy

## What you get back

`anonymize_survey_coordinates` returns your DataFrame with these columns added. Rows that could
not be displaced are removed (they are listed in the log).

| Column | Meaning |
| --- | --- |
| `lon_anon`, `lat_anon` | Displaced coordinates. |
| `distance_km` | How far the point moved. |
| `attempts` | Draws needed before a candidate passed the constraints. |
| `max_radius_assigned` | The maximum radius used for the point, in metres. |
| `relaxed_admin` | `True` if the point was placed without the admin constraint. |
| `constraining_admin` | Admin level used for the constraint, e.g. `adm3`. |
| `pop_within_<r>m` | Population around the displaced point (only with a population raster). |

!!! warning "The returned DataFrame contains the true coordinates"
    It keeps your original latitude and longitude so that you can run diagnostics. Don't
    publish it. Publish `anonymized_public.csv`, or create a public table with
    `to_public_release()` (see below).

## Files written to `output_dir`

```text
output_dir/
└── anonymization_outputs/
    ├── processing_logs/
    │   ├── params.yaml               exact settings used
    │   └── processing_log.txt        run log: dropped, failed, succeeded
    ├── intermediate_data/
    │   ├── dropped_outside_boundary.csv / .geojson   points outside all admin units
    │   └── failed_displacement.csv / .geojson        points that never passed the constraints
    └── output_data/
        ├── anonymized_public.csv / .geojson          THE FILES TO PUBLISH
        └── anonymized.csv / .geojson                 internal QA, WITH TRUE COORDINATES
```

| File | Contains true coordinates? | Publish? |
| --- | --- | --- |
| `output_data/anonymized_public.csv`, `.geojson` | No | Yes, after reviewing the other columns |
| `output_data/anonymized.csv`, `.geojson` | **Yes** | Never |
| `intermediate_data/dropped_outside_boundary.*` | **Yes** | Never |
| `intermediate_data/failed_displacement.*` | **Yes** | Never |
| `processing_logs/params.yaml` | No | Can be shared to document the method |
| `processing_logs/processing_log.txt` | No (counts and file paths) | Internal |

The public-release file keeps your other columns and the displaced coordinates, and leaves out:

- the true coordinate columns (`lon_col`, `lat_col`) and any `geometry` column;
- the QA columns `distance_km`, `attempts`, `max_radius_assigned` and `relaxed_admin`, since each
  helps someone work back to the true location (for example, the distance moved plus the
  published point puts the true point on a circle);
- any columns you list in `public_drop_cols`.

### Writing no true coordinates at all

Pass `save_true_coordinates=False`. The internal QA files are then not written, and the dropped
and failed point files list the rows without their coordinates. You still get the full DataFrame
back in memory for diagnostics.

```python
df_anon = anonymize_survey_coordinates(
    df, country_iso3="MWI", admin_boundaries="tas.shp", admin_level=3,
    urban_rural_col="urban_rural", output_dir="outputs",
    save_true_coordinates=False,
    public_drop_cols=["village_name"],
)
```

### Making a public table yourself

```python
from spatial_anonymization import to_public_release

public = to_public_release(df_anon, lon_col="lon_ea_ctr", lat_col="lat_ea_ctr",
                           drop_cols=["village_name"])
public.to_csv("survey_gps_public.csv", index=False)
```

## Diagnostics

Run these before you release anything:

```python
from spatial_anonymization.diagnostics import diagnostics, plot_before_after

# Distances moved, by urban/rural class
diagnostics.displacement_statistics(df_anon, lon_col="lon_ea_ctr", lat_col="lat_ea_ctr",
                                    urban_col="urban_rural")

# Did every point stay in its admin unit?
diagnostics.admin_boundary_check(df_anon, admin_gdf, lon_col="lon_ea_ctr", lat_col="lat_ea_ctr")

# Static before/after map (works offline). Shows true locations: internal use only.
plot_before_after(df_anon, admin_gdf, lon_col="lon_ea_ctr", lat_col="lat_ea_ctr",
                  urban_col="urban_rural")
```

`plot_displacement_comparison()` makes an interactive web map of the same comparison (it needs
an internet connection to load the map tiles).
