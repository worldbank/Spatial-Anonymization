"""
Build the public-release version of an anonymized table.

The DataFrame returned by ``anonymize_survey_coordinates`` keeps the true
coordinates so that you can run diagnostics. The public-release table is what
you publish: it has the displaced coordinates and your other columns, but no
true coordinates and no QA columns that could help someone work back to the
true location.
"""

from __future__ import annotations

from typing import Iterable, List, Optional

import pandas as pd

# QA columns written by the anonymizer. Each one leaks something about the true
# location (e.g. distance_km plus the displaced point puts the true point on a
# circle of known radius), so none of them belong in a public file.
QA_COLUMNS = ("distance_km", "attempts", "max_radius_assigned", "relaxed_admin")


def public_release_columns(
    df: pd.DataFrame,
    *,
    lon_col: str,
    lat_col: str,
    drop_cols: Optional[Iterable[str]] = None,
) -> List[str]:
    """Return the columns of ``df`` that are safe to keep in a public release.

    Removes the true coordinate columns, the anonymizer's QA columns, any
    ``geometry`` column (it holds the true points if the input was a
    GeoDataFrame) and any extra columns listed in ``drop_cols``.
    """
    remove = {lon_col, lat_col, "geometry", *QA_COLUMNS, *(drop_cols or [])}
    return [c for c in df.columns if c not in remove]


def to_public_release(
    df: pd.DataFrame,
    *,
    lon_col: str,
    lat_col: str,
    anon_lon_col: str = "lon_anon",
    anon_lat_col: str = "lat_anon",
    drop_cols: Optional[Iterable[str]] = None,
) -> pd.DataFrame:
    """Make the table you can publish from an anonymized DataFrame.

    Keeps only rows that were displaced successfully, and drops the true
    coordinates and QA columns (see ``public_release_columns``).

    Args:
        df: Output of ``anonymize_survey_coordinates``.
        lon_col: Name of the true longitude column (as passed to the run).
        lat_col: Name of the true latitude column (as passed to the run).
        anon_lon_col: Displaced longitude column. Default ``"lon_anon"``.
        anon_lat_col: Displaced latitude column. Default ``"lat_anon"``.
        drop_cols: Other columns to leave out, for example village names,
            GPS accuracy fields or any other column that reveals location.

    Returns:
        A new DataFrame without the true coordinates.

    Examples:
        >>> from spatial_anonymization import to_public_release
        >>> public = to_public_release(df_anon, lon_col="lon_ea_ctr", lat_col="lat_ea_ctr")
    """
    for col in (anon_lon_col, anon_lat_col):
        if col not in df.columns:
            raise KeyError(f"Displaced coordinate column '{col}' not found.")
    done = df[anon_lon_col].notna() & df[anon_lat_col].notna()
    keep = public_release_columns(df, lon_col=lon_col, lat_col=lat_col, drop_cols=drop_cols)
    return df.loc[done, keep].reset_index(drop=True)
