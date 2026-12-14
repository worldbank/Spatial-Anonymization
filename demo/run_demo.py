"""
Demo fallback: the Usage Examples workflow as a plain script.

Runs offline on the built-in synthetic data (a few seconds) and prints the
same results as the notebook. Use it if Jupyter misbehaves during a live demo.

    python demo/run_demo.py

Writes demo_outputs/ (outputs, params.yaml, log) and demo_outputs/before_after.png
in the current folder.
"""

import warnings
from pathlib import Path

import pandas as pd

from spatial_anonymization import anonymize_survey_coordinates, load_sample_data, sample_data_path
from spatial_anonymization.diagnostics import diagnostics, plot_before_after

warnings.filterwarnings("ignore")


def banner(text: str) -> None:
    print("\n" + "=" * 72 + f"\n {text}\n" + "=" * 72)


def main() -> None:
    banner("1. INPUTS (synthetic EA centroids, Zomba, Malawi)")
    df_ea, admin = load_sample_data()
    print(f"{len(df_ea)} points:", df_ea["urban_rural"].value_counts().to_dict())
    print(df_ea.head().to_string(index=False))

    banner("2. RUN: one function call")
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
        n_workers=1,
        relax_admin_constraint_on_failure=False,
        random_seed=2026,
        output_dir="demo_outputs",
    )

    banner("3. REVIEW: before/after map")
    png = Path("demo_outputs") / "before_after.png"
    plot_before_after(df_anon, admin, lon_col="lon_ea_ctr", lat_col="lat_ea_ctr",
                      urban_col="urban_rural", title="True vs. displaced locations (synthetic data)",
                      output_path=png)
    print(f"Map saved to {png.resolve()}")

    banner("4. REVIEW: diagnostics")
    diagnostics.displacement_statistics(
        df_anon, lon_col="lon_ea_ctr", lat_col="lat_ea_ctr", urban_col="urban_rural",
        stats=("count", "mean", "median", "max"), include_dhs_checks=False,
    )
    diagnostics.admin_boundary_check(df_anon, admin, lon_col="lon_ea_ctr", lat_col="lat_ea_ctr")

    out = Path("demo_outputs") / "anonymization_outputs"
    banner("5. RECORD: params.yaml")
    print((out / "processing_logs" / "params.yaml").read_text())

    banner("6. THE FILE YOU PUBLISH: anonymized_public.csv")
    public = pd.read_csv(out / "output_data" / "anonymized_public.csv")
    assert "lon_ea_ctr" not in public.columns and "lat_ea_ctr" not in public.columns
    print("Columns:", list(public.columns))
    print(public.head().to_string(index=False))


if __name__ == "__main__":
    main()
