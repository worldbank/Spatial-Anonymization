# Changelog

## Status

| Feature | Status |
| --- | --- |
| DHS-style displacement with admin-unit constraint | In production use (Malawi IHS6) |
| Water constraint | Available |
| Population-threshold radius | Experimental |
| Donut masking, population-adaptive radius presets | Planned |

## Unreleased

### Changed (may affect existing pipelines)

- **`save_true_coordinates` now defaults to `False`.** By default no file written by a run
  contains true coordinates: `output_data/anonymized.csv`/`.geojson` are no longer written, and
  the dropped/failed point files in `intermediate_data/` list IDs without coordinates (no
  GeoJSON). Pass `save_true_coordinates=True` to get the previous behaviour. The DataFrame
  returned by `anonymize_survey_coordinates` is unchanged and still holds the true coordinates.
- **Downloads verify SSL certificates again.** They previously used `verify=False`. Behind a proxy
  that inspects HTTPS, set `REQUESTS_CA_BUNDLE` to your organisation's certificate bundle.
- **`pytest`, `boto3` and `botocore` are no longer runtime dependencies.** `pytest` is in the
  `dev` extra; `boto3`/`botocore` (only used by the deprecated `legacy.utils` module) are in a new
  `legacy` extra: `pip install "spatial-anonymization[legacy]"`.
- `diagnostics.displacement_statistics`: `expected_share_>5km` is now computed from the rural
  long-tail share actually used (read from `max_radius_assigned`, or `rural_extra_proportion`),
  times 0.75 for the area-uniform distance draw: 7.5% with the DHS preset. It was a fixed 1%,
  which matched neither rule. A new `rural_extra_proportion` row reports the share used.

### Documented

- The DHS preset sends **10%** of rural points up to 10 km, a deliberate departure from DHS SAR7's
  1%. Pass `rural_extra_proportion=0.01` to match DHS (values outside 0–1 now raise an error).
- Distances are drawn **uniformly over the area of the circle** (`radius × √u`), a deliberate
  departure from DHS's uniform-in-distance draw. See "Differences from the DHS procedure" in the
  methodology page.

### Fixed

- `import spatial_anonymization` failed on every fresh install: the `data/` subpackage
  (`InputsManager`) was never committed because `.gitignore` ignored every folder named `data/`.
  The rule now only ignores the top-level `/data/` folder.
- `__version__` reported `1.0.0`; it now matches the package version, `0.1.0`.
- Packaging: replaced the deprecated `license` table in `pyproject.toml` (setuptools stops
  accepting it in February 2027).
- Console output: the urban/rural split was reported as "0 urban, 0 rural"; the configuration box
  overflowed; the boundary filter log said "country boundary" for any admin boundary.
- `export_anonymized_data(drop_original_coords=True)` dropped any column whose name merely
  contained "x", "y", "lat" or "lon" (e.g. `tax`, `survey_year`, `population`). It now matches
  whole name parts only, and a new `original_coord_cols` argument names the columns exactly.
- Docstrings: `max_attempts` default, `method` options, and an example using a `from_yaml`
  method that doesn't exist.
- Tests: five test modules failed to import after the February reorganisation; road-constraint
  tests (feature removed) are skipped; the Malawi integration tests skip when their confidential
  data is not present; the visualization test no longer writes into the repository.
- `environment.yml` pinned versions that conflicted with the package requirements.

### Added

- **Interactive demo notebook** (`notebooks/spatial_anonymization_quickstart.ipynb`): interactive maps of the
  synthetic Zomba inputs (urban/rural points over population density and satellite imagery), a
  fixed-radius run and a population-adaptive run with before/after maps, the public file and the
  run log. Runs in the browser through GitHub Codespaces (`.devcontainer/`) or Binder (`binder/`).
- **Sample population raster** `zomba_worldpop_2025_100m.tif` (WorldPop 2025, public), made with
  `scripts/make_sample_population.py`, used by the demo for the density map and the
  population-adaptive radius.

- Public-release output: every run with `output_dir` writes `output_data/anonymized_public.csv`
  and `.geojson`, without true coordinates or QA columns (`distance_km`, `attempts`,
  `max_radius_assigned`, `relaxed_admin`).
- `save_true_coordinates` (see above) and `public_drop_cols`, which leaves extra columns out of
  the public file.
- `to_public_release()` to build the public table in memory.
- Synthetic sample data (Zomba, Malawi) shipped with the package: `load_sample_data()`,
  `sample_data_path()`. Generator: `scripts/make_sample_data.py`.
- `plot_before_after()`: static, offline before/after map with maximum-radius circles.
- Documentation site moved from Jupyter Book to Quarto, with new pages on installation, method,
  parameters, outputs and privacy, using the package on your own survey, comparison with DHS,
  changelog and how to cite; API reference generated from docstrings (quartodoc); new "Usage
  Examples" quickstart on synthetic data. Old page URLs redirect to the new ones.
- `scripts/check_notebook_outputs.py`: CI check that notebook outputs don't expose confidential
  data or local paths.

## 0.1.0

First release: DHS-style displacement with admin-unit constraint.
