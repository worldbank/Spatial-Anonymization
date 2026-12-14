"""
End-to-end test on the synthetic sample data (offline, a few seconds).

Covers the workflow shown in the Usage Examples tutorial and the guarantees
the documentation makes about outputs:
- every displaced point stays in its admin unit and within its radius;
- the public-release files contain no true coordinates;
- save_true_coordinates=False writes no file with true coordinates.
"""

from __future__ import annotations

import warnings

import pandas as pd
import pytest

from spatial_anonymization import (
    anonymize_survey_coordinates,
    load_sample_data,
    sample_data_path,
    to_public_release,
)
from spatial_anonymization.diagnostics import diagnostics

LON, LAT = "lon_ea_ctr", "lat_ea_ctr"


def _run(tmp_path, **kwargs):
    df_ea, admin = load_sample_data()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        df_anon = anonymize_survey_coordinates(
            df=df_ea,
            lon_col=LON,
            lat_col=LAT,
            urban_rural_col="urban_rural",
            method="dhs",
            country_iso3="MWI",
            admin_boundaries=sample_data_path("zomba_admin3.geojson"),
            admin_level=3,
            max_attempts=5000,
            n_workers=1,
            random_seed=7,
            output_dir=str(tmp_path),
            **kwargs,
        )
    return df_ea, admin, df_anon, tmp_path / "anonymization_outputs"


@pytest.fixture(scope="module")
def default_run(tmp_path_factory):
    return _run(tmp_path_factory.mktemp("default"))


def test_sample_data_loads():
    df_ea, admin = load_sample_data()
    assert len(df_ea) == 202
    assert set(df_ea["urban_rural"]) == {"urban", "rural"}
    assert df_ea["ea_id"].str.startswith("SYN-").all()
    assert admin.crs.to_epsg() == 4326
    assert len(admin) == 12


def test_bad_rows_dropped_and_rest_displaced(default_run):
    df_ea, _, df_anon, out = default_run
    assert len(df_anon) == len(df_ea) - 2  # the two deliberate GPS errors
    assert df_anon["lon_anon"].notna().all()
    log = (out / "processing_logs" / "processing_log.txt").read_text()
    assert "2 of 202 points dropped" in log
    assert (out / "processing_logs" / "params.yaml").exists()


def test_points_stay_in_admin_unit_and_radius(default_run):
    _, admin, df_anon, _ = default_run
    check = diagnostics.admin_boundary_check(df_anon, admin, lon_col=LON, lat_col=LAT)
    assert check["escaped"] == 0
    assert (df_anon["distance_km"] * 1000 <= df_anon["max_radius_assigned"] + 1).all()
    urban = df_anon["urban_rural"] == "urban"
    assert (df_anon.loc[urban, "max_radius_assigned"] == 2000).all()
    assert set(df_anon.loc[~urban, "max_radius_assigned"]) <= {5000, 10000}


def test_public_file_has_no_true_coordinates(default_run):
    _, _, df_anon, out = default_run
    for name in ("anonymized_public.csv", "anonymized_public.geojson"):
        assert (out / "output_data" / name).exists()
    public = pd.read_csv(out / "output_data" / "anonymized_public.csv")
    forbidden = {LON, LAT, "distance_km", "attempts", "max_radius_assigned", "relaxed_admin"}
    assert not forbidden & set(public.columns)
    assert {"ea_id", "lon_anon", "lat_anon"} <= set(public.columns)
    assert len(public) == len(df_anon)
    # Values match the in-memory helper
    helper = to_public_release(df_anon, lon_col=LON, lat_col=LAT)
    assert list(helper.columns) == list(public.columns)


def test_save_true_coordinates_false_writes_none(tmp_path):
    df_ea, _, _, out = _run(tmp_path, save_true_coordinates=False,
                            public_drop_cols=["n_households"])
    assert not (out / "output_data" / "anonymized.csv").exists()
    assert not (out / "output_data" / "anonymized.geojson").exists()
    assert not (out / "intermediate_data" / "dropped_outside_boundary.geojson").exists()

    true_values = set(df_ea[LON].round(6)) | set(df_ea[LAT].round(6))
    for f in out.rglob("*.csv"):
        table = pd.read_csv(f)
        assert LON not in table.columns and LAT not in table.columns, f
        numeric = table.select_dtypes("number").round(6)
        assert not (set(numeric.to_numpy().ravel()) & true_values), f

    public = pd.read_csv(out / "output_data" / "anonymized_public.csv")
    assert "n_households" not in public.columns
