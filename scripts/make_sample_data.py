"""
Build the synthetic sample dataset shipped with the package.

The sample is used by the "Usage Examples" tutorial, the quickstart and the
tests. It contains NO survey data: every point is a random draw.

Inputs (both public, downloaded once by the maintainer):
    1. Malawi admin boundaries (COD-AB), National Statistical Office of Malawi
       via OCHA, CC BY-IGO:
       https://data.humdata.org/dataset/cod-ab-mwi  -> mwi_admin3.geojson
    2. WorldPop 2025 constrained population, 100 m, CC BY 4.0:
       https://www.worldpop.org  -> mwi_worldpop_2025.tif

What it writes (to src/spatial_anonymization/data/sample/):
    - zomba_admin3.geojson: the 11 traditional authorities of Zomba district,
      plus Zomba City (its wards merged into one unit), lightly simplified.
    - zomba_synthetic_ea.csv: 200 synthetic "enumeration area centroids"
      (40 urban in Zomba City, 160 rural), placed at random with probability
      proportional to WorldPop population so they fall where people live,
      plus 2 deliberately bad rows (swapped lat/lon, a point outside the
      district) to show how the package logs dropped points.

Usage:
    python scripts/make_sample_data.py path/to/mwi_admin3.geojson path/to/mwi_worldpop_2025.tif
"""

from __future__ import annotations

import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
import shapely
from rasterio.mask import mask

SEED = 20261216
N_URBAN = 40
N_RURAL = 160
OUT_DIR = Path(__file__).resolve().parents[1] / "src" / "spatial_anonymization" / "data" / "sample"


def build_admin(admin3_path: Path) -> gpd.GeoDataFrame:
    adm3 = gpd.read_file(admin3_path).to_crs("EPSG:4326")
    zomba = adm3[adm3["adm2_name"].isin(["Zomba", "Zomba City"])].copy()

    tas = zomba[zomba["adm2_name"] == "Zomba"][["adm3_pcode", "adm3_name", "adm2_name", "geometry"]]
    city = zomba[zomba["adm2_name"] == "Zomba City"]
    city_unit = gpd.GeoDataFrame(
        {
            "adm3_pcode": [city["adm2_pcode"].iloc[0]],
            "adm3_name": ["Zomba City"],
            "adm2_name": ["Zomba City"],
        },
        geometry=[city.union_all()],
        crs="EPSG:4326",
    )
    units = pd.concat([tas, city_unit], ignore_index=True)

    # Simplify shared edges together so neighbouring units stay gap-free.
    units["geometry"] = shapely.coverage_simplify(units.geometry.values, tolerance=0.002)
    units["geometry"] = units.geometry.make_valid()
    units = units.rename(columns={"adm3_pcode": "pcode", "adm3_name": "name", "adm2_name": "district"})
    return units.sort_values("name").reset_index(drop=True)


def sample_points(units: gpd.GeoDataFrame, raster_path: Path, geom, n: int, rng) -> np.ndarray:
    """Draw n points inside geom with probability proportional to population."""
    with rasterio.open(raster_path) as src:
        data, transform = mask(src, [geom], crop=True, filled=True, nodata=0)
    pop = np.clip(data[0].astype("float64"), 0, None)
    flat = pop.ravel()
    picked = rng.choice(flat.size, size=n * 3, replace=True, p=flat / flat.sum())
    rows, cols = np.unravel_index(picked, pop.shape)
    # Uniform jitter inside the 100 m pixel.
    xs, ys = rasterio.transform.xy(transform, rows + rng.random(rows.size) - 0.5,
                                   cols + rng.random(cols.size) - 0.5, offset="center")
    pts = np.column_stack([xs, ys])
    inside = shapely.contains_xy(geom, pts[:, 0], pts[:, 1])
    pts = pts[inside]
    if len(pts) < n:
        raise RuntimeError("Not enough points drawn inside the polygon; increase oversampling.")
    return pts[:n]


def main(admin3_path: str, raster_path: str) -> None:
    rng = np.random.default_rng(SEED)
    units = build_admin(Path(admin3_path))

    city_geom = units.loc[units["name"] == "Zomba City", "geometry"].iloc[0]
    rural_geom = units.loc[units["name"] != "Zomba City"].union_all()

    urban = sample_points(units, Path(raster_path), city_geom, N_URBAN, rng)
    rural = sample_points(units, Path(raster_path), rural_geom, N_RURAL, rng)

    df = pd.DataFrame(
        np.vstack([urban, rural]), columns=["lon_ea_ctr", "lat_ea_ctr"]
    ).round(6)
    df["urban_rural"] = ["urban"] * N_URBAN + ["rural"] * N_RURAL
    df = df.sample(frac=1, random_state=SEED).reset_index(drop=True)

    # Two deliberately bad rows, the kind of GPS error real data contains.
    first = df.iloc[0]
    bad = pd.DataFrame(
        [
            {"lon_ea_ctr": first["lat_ea_ctr"], "lat_ea_ctr": first["lon_ea_ctr"], "urban_rural": "rural"},
            {"lon_ea_ctr": 34.95, "lat_ea_ctr": -14.20, "urban_rural": "rural"},
        ]
    )
    df = pd.concat([df, bad], ignore_index=True)

    df.insert(0, "ea_id", [f"SYN-{i:04d}" for i in range(1, len(df) + 1)])
    df["n_households"] = rng.integers(80, 260, size=len(df))
    df = df[["ea_id", "urban_rural", "n_households", "lon_ea_ctr", "lat_ea_ctr"]]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    units.to_file(OUT_DIR / "zomba_admin3.geojson", driver="GeoJSON", COORDINATE_PRECISION=5)
    df.to_csv(OUT_DIR / "zomba_synthetic_ea.csv", index=False)
    print(f"Wrote {len(units)} admin units and {len(df)} synthetic points to {OUT_DIR}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
