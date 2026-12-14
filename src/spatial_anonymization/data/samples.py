"""
Synthetic sample data for tutorials, demos and tests.

The sample is a small, fully synthetic dataset for Zomba district, Malawi:
200 random "enumeration area centroids" placed where people live, plus two
deliberately bad rows, and public admin boundaries for the 11 traditional
authorities and Zomba City. It contains no survey data, so it is safe to
show on screen and to publish.

Examples:
    >>> from spatial_anonymization import load_sample_data
    >>> df_ea, admin = load_sample_data()
    >>> df_ea.columns.tolist()
    ['ea_id', 'urban_rural', 'n_households', 'lon_ea_ctr', 'lat_ea_ctr']
"""

from __future__ import annotations

from importlib.resources import as_file, files
from pathlib import Path
from typing import Tuple

import geopandas as gpd
import pandas as pd

SAMPLE_POINTS = "zomba_synthetic_ea.csv"
SAMPLE_ADMIN = "zomba_admin3.geojson"
SAMPLE_POPULATION = "zomba_worldpop_2025_100m.tif"


def sample_data_path(name: str = SAMPLE_ADMIN) -> Path:
    """Return the path of a sample data file installed with the package.

    Args:
        name: File name: ``"zomba_synthetic_ea.csv"``,
            ``"zomba_admin3.geojson"`` or ``"zomba_worldpop_2025_100m.tif"``
            (WorldPop population for the same area, used for the
            population-adaptive radius and the density map).

    Returns:
        Path to the file. Use it anywhere a file path is accepted, for
        example ``admin_boundaries=sample_data_path()``.
    """
    resource = files("spatial_anonymization.data").joinpath("sample", name)
    with as_file(resource) as path:
        if not Path(path).exists():
            raise FileNotFoundError(f"Sample file not found: {name}")
        return Path(path)


def load_sample_data() -> Tuple[pd.DataFrame, gpd.GeoDataFrame]:
    """Load the synthetic Zomba sample: points and admin boundaries.

    Returns:
        A tuple ``(df_ea, admin_gdf)``:

        ``df_ea`` is a DataFrame with columns ``ea_id``, ``urban_rural``
        (``"urban"``/``"rural"``), ``n_households``, ``lon_ea_ctr`` and
        ``lat_ea_ctr``; all values are synthetic. ``admin_gdf`` is a
        GeoDataFrame (EPSG:4326) with columns ``pcode``, ``name`` and
        ``district`` for the 12 admin units.
    """
    df = pd.read_csv(sample_data_path(SAMPLE_POINTS))
    admin = gpd.read_file(sample_data_path(SAMPLE_ADMIN))
    return df, admin
