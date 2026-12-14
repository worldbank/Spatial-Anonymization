# API reference

Generated from the docstrings in the source code.

## Main function

::: spatial_anonymization.api.anonymize_survey_coordinates

## Public release

::: spatial_anonymization.core.release.to_public_release

::: spatial_anonymization.core.release.public_release_columns

## Input checks and export

::: spatial_anonymization.api.validate_input_schema
    options:
      docstring_style: numpy

::: spatial_anonymization.api.export_anonymized_data

## Sample data

::: spatial_anonymization.data.samples.load_sample_data

::: spatial_anonymization.data.samples.sample_data_path

## Diagnostics

::: spatial_anonymization.diagnostics.diagnostics.displacement_statistics
    options:
      docstring_style: numpy

::: spatial_anonymization.diagnostics.diagnostics.admin_boundary_check

::: spatial_anonymization.diagnostics.visualization.plot_before_after

::: spatial_anonymization.diagnostics.visualization.plot_displacement_comparison

## Configuration

::: spatial_anonymization.config.params.AnonymizationParams
    options:
      members: [max_distance_for, min_distance_for, to_yaml, to_json]

::: spatial_anonymization.config.params.DataSourcesConfig
    options:
      members: false

::: spatial_anonymization.config.presets.get_preset

::: spatial_anonymization.config.presets.list_presets

::: spatial_anonymization.config.presets.print_preset

## Inputs

::: spatial_anonymization.data.inputs_manager.InputsManager
    options:
      members: [download_population_raster, download_water_bodies, find_most_granular_admin, filter_points_within_boundary, get_admin_gdf, get_utm_epsg]
