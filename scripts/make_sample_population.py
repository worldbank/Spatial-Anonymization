"""
Clip WorldPop population to the Zomba sample area and ship it with the package.

The interactive demo uses this raster twice: as the population-density
background on the input map, and as the population source for the
population-adaptive radius. It is public data, so it is safe to publish.

Input (public, downloaded once by the maintainer):
    WorldPop 2025 constrained population counts, 100 m, CC BY 4.0:
    https://www.worldpop.org  -> mwi_worldpop_2025.tif (the same file used by
    scripts/make_sample_data.py to place the synthetic points)

What it writes (to src/spatial_anonymization/data/sample/):
    zomba_worldpop_2025_100m.tif: population counts per 100 m cell, clipped
    to the Zomba sample admin units plus a 6 km margin (so circles near the
    edge still find population), float32, deflate-compressed, nodata = -1.

Usage:
    python scripts/make_sample_population.py path/to/mwi_worldpop_2025.tif
"""

from __future__ import annotations

import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.mask import mask

# ====
# Settings
# ====
OUT_DIR = Path(__file__).resolve().parents[1] / "src" / "spatial_anonymization" / "data" / "sample"
ADMIN_FILE = OUT_DIR / "zomba_admin3.geojson"
OUT_FILE = OUT_DIR / "zomba_worldpop_2025_100m.tif"
MARGIN_M = 6000  # covers the largest search radius used in the demo (5 km) with room to spare
NODATA = -1.0


# ====
# Clip
# ====
def main(worldpop_path: Path) -> None:
    admin = gpd.read_file(ADMIN_FILE)
    # Buffer in metres (UTM 36S covers Zomba), then back to the raster CRS
    area = admin.to_crs("EPSG:32736").union_all().buffer(MARGIN_M)
    with rasterio.open(worldpop_path) as src:
        area_src = gpd.GeoSeries([area], crs="EPSG:32736").to_crs(src.crs).iloc[0]
        data, transform = mask(src, [area_src], crop=True, filled=True, nodata=NODATA)
        profile = src.profile.copy()

    band = data[0].astype("float32")
    band[~np.isfinite(band)] = NODATA
    band[(band < 0) & (band != NODATA)] = NODATA

    profile.update(
        driver="GTiff",
        height=band.shape[0],
        width=band.shape[1],
        transform=transform,
        count=1,
        dtype="float32",
        nodata=NODATA,
        compress="deflate",
        predictor=3,
        tiled=True,
        blockxsize=256,
        blockysize=256,
    )
    with rasterio.open(OUT_FILE, "w", **profile) as dst:
        dst.write(band, 1)

    valid = band[band != NODATA]
    size_kb = OUT_FILE.stat().st_size / 1024
    print(f"Wrote {OUT_FILE.name}: {band.shape[1]} x {band.shape[0]} cells, "
          f"{valid.sum():,.0f} people in total, {size_kb:,.0f} KB")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]))
