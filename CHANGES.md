# Changelog

## Unreleased

### Fixed

- `import spatial_anonymization` failed on every fresh install: the `data/` subpackage
  (`InputsManager`) was never committed because `.gitignore` ignored every folder named `data/`.
  The rule now only ignores the top-level `/data/` folder.
- `__version__` reported `1.0.0`; it now matches the package version, `0.1.0`.
- Packaging: replaced the deprecated `license` table in `pyproject.toml` (setuptools stops
  accepting it in February 2027).
- Console output: the urban/rural split was reported as "0 urban, 0 rural"; the configuration box
  overflowed; the boundary filter log said "country boundary" for any admin boundary.
- Docstrings: `max_attempts` default, `method` options, and an example using a `from_yaml`
  method that doesn't exist.
- Tests: five test modules failed to import after the February reorganisation; road-constraint
  tests (feature removed) are skipped; the Malawi integration tests skip when their confidential
  data is not present; the visualization test no longer writes into the repository.
- `environment.yml` pinned versions that conflicted with the package requirements.

### Added

- Public-release output: every run with `output_dir` writes `output_data/anonymized_public.csv`
  and `.geojson`, without true coordinates or QA columns (`distance_km`, `attempts`,
  `max_radius_assigned`, `relaxed_admin`).
- `save_true_coordinates` (default `True`): set to `False` so that no file written by a run
  contains true coordinates. `public_drop_cols` leaves extra columns out of the public file.
- `to_public_release()` to build the public table in memory.
- Synthetic sample data (Zomba, Malawi) shipped with the package: `load_sample_data()`,
  `sample_data_path()`. Generator: `scripts/make_sample_data.py`.
- `plot_before_after()`: static, offline before/after map with maximum-radius circles.
- Documentation site moved from Jupyter Book to MkDocs (Material), with new pages on
  installation, method, parameters, outputs and privacy, and using the package on your own survey;
  API reference generated from docstrings; new "Usage Examples" tutorial on synthetic data.
- `scripts/check_notebook_outputs.py`: CI check that notebook outputs don't expose confidential
  data or local paths.

## 0.1.0

First release: DHS-style displacement with admin-unit constraint.
