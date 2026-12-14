"""
Input data management for spatial anonymization.

This module defines InputsManager, a lightweight helper responsible
for acquiring, validating, and preparing spatial input data required
for anonymization workflows.

InputsManager does not perform anonymization. It prepares inputs
for SurveyDisplacer and related components.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional
import geopandas as gpd
import pandas as pd
import rasterio
from shapely.geometry import Polygon
import requests
import tempfile
import os
from pathlib import Path
import warnings


class InputsManager:
    """
    Manages spatial input data required for anonymization.

    Inputs may be provided directly by the user or resolved
    through helper methods (e.g., downloading default layers).
    """

    def __init__(
        self,
        *,
        country_iso3: Optional[str] = None,
        admin_gdf: Optional[gpd.GeoDataFrame] = None,
        admin_level: int = 2,
        adm0_gdf: Optional[gpd.GeoDataFrame] = None,
        population_raster_path: Optional[str] = None,
        water_gdf: Optional[gpd.GeoDataFrame] = None,
        utm_epsg: Optional[int] = None,
        auto_download: bool = True,
        download_dir: Optional[str] = None,
        output_dir: Optional[str] = None,
        save_true_coordinates: bool = True,
    ):
        """
        Args:
            country_iso3 (str, optional):
                ISO 3166-1 alpha-3 country code (e.g., 'MWI' for Malawi).
                If provided and admin_gdf is None, will download admin boundaries.
            admin_gdf (GeoDataFrame, optional):
                Administrative boundary geometries in WGS84 (EPSG:4326).
                Either this or country_iso3 must be provided.
            admin_level (int):
                Administrative level represented by admin_gdf
                (e.g., 0=country, 1=region, 2=district). Default: 2.
            adm0_gdf (GeoDataFrame, optional):
                Country-level (ADM0) boundary used as the fallback containment
                check when a point misses all admin_gdf polygons (e.g. due to
                gaps between adjacent district boundaries). If None, the fallback
                dissolves admin_gdf into a single country polygon.
            population_raster_path (str, optional):
                Path to population raster (e.g., WorldPop).
            water_gdf (GeoDataFrame, optional):
                Water body geometries.
            utm_epsg (int, optional):
                Projected CRS EPSG code used for distance calculations.
            auto_download (bool):
                Whether to automatically download missing data. Default: True.
            download_dir (str, optional):
                Directory for downloaded files. If None, uses system temp directory.
            output_dir (str, optional):
                Root output directory. If provided, creates:
                  output_dir/anonymization_outputs/processing_logs/
                  output_dir/anonymization_outputs/intermediate_data/
                  output_dir/anonymization_outputs/output_data/
            save_true_coordinates (bool):
                If False, the file of points dropped for falling outside the
                boundary is written without their coordinates. Default: True.
        """
        # Validate that we have either admin_gdf or country_iso3
        if admin_gdf is None and country_iso3 is None:
            raise ValueError("Must provide either admin_gdf or country_iso3")

        self.country_iso3 = country_iso3
        self.admin_level = admin_level
        self.save_true_coordinates = save_true_coordinates
        self.auto_download = auto_download
        self.download_dir = str(download_dir or tempfile.gettempdir())

        # Ensure download directory exists (avoids falling back due to save errors)
        Path(self.download_dir).mkdir(parents=True, exist_ok=True)

        # Set up output directory structure
        self._setup_output_dirs(output_dir)
        
        # Download admin boundaries if needed
        if admin_gdf is None and country_iso3 is not None:
            if not auto_download:
                raise ValueError(
                    "auto_download is False but admin_gdf not provided. "
                    "Either provide admin_gdf or set auto_download=True."
                )
            admin_gdf = self._download_admin_boundaries()
        
        self.admin_gdf = admin_gdf

        # ADM0 boundary for fallback containment check; reproject if needed
        if adm0_gdf is not None and adm0_gdf.crs is not None and adm0_gdf.crs.to_epsg() != 4326:
            adm0_gdf = adm0_gdf.to_crs("EPSG:4326")
        self.adm0_gdf = adm0_gdf

        self.population_raster_path = population_raster_path
        self.water_gdf = water_gdf
        self.utm_epsg = utm_epsg

        self._validate_inputs()

    def _setup_output_dirs(self, output_dir: Optional[str]) -> None:
        """Create the anonymization_outputs folder tree inside output_dir."""
        if output_dir is None:
            self.output_dir = None
            self.logs_dir = None
            self.intermediate_dir = None
            self.output_data_dir = None
            return

        base = Path(output_dir) / "anonymization_outputs"
        self.output_dir = str(base)
        self.logs_dir = str(base / "processing_logs")
        self.intermediate_dir = str(base / "intermediate_data")
        self.output_data_dir = str(base / "output_data")

        for d in (self.logs_dir, self.intermediate_dir, self.output_data_dir):
            Path(d).mkdir(parents=True, exist_ok=True)

    def log(self, message: str) -> None:
        """Append a timestamped line to the processing log file."""
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = f"{ts} | {message}"
        print(f"[Log] {line}")
        if self.logs_dir is not None:
            log_path = Path(self.logs_dir) / "processing_log.txt"
            with open(log_path, "a") as f:
                f.write(line + "\n")

    def log_run_header(self, n_input_points: int) -> None:
        """Write a run-separator header to the log file."""
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        header = (
            f"\n# ===============================================\n"
            f"# RUN: {ts}\n"
            f"# ===============================================\n"
        )
        print(header.strip())
        if self.logs_dir is not None:
            log_path = Path(self.logs_dir) / "processing_log.txt"
            with open(log_path, "a") as f:
                f.write(header)

    def log_run_summary(
        self,
        *,
        n_input: int,
        n_dropped_boundary: int,
        n_failed_displacement: int,
        n_succeeded: int,
    ) -> None:
        """Write a human-readable summary block at the end of a run."""
        summary = (
            f"\n# ----------- RUN SUMMARY -----------\n"
            f"# Input GPS coordinates:              {n_input}\n"
            f"# Dropped (outside boundary):         {n_dropped_boundary}\n"
            f"# Failed displacement:                {n_failed_displacement}\n"
            f"# Successfully anonymized:            {n_succeeded}\n"
            f"# -----------------------------------\n"
        )
        print(summary.strip())
        if self.logs_dir is not None:
            log_path = Path(self.logs_dir) / "processing_log.txt"
            with open(log_path, "a") as f:
                f.write(summary)

    def _validate_inputs(self):
        if self.admin_gdf.crs is None:
            raise ValueError("admin_gdf must have a CRS defined")

        if self.admin_gdf.crs.to_epsg() != 4326:
            raise ValueError("admin_gdf must be in WGS84 (EPSG:4326)")

        if not isinstance(self.admin_level, int) or self.admin_level < 0:
            raise ValueError("admin_level must be a non-negative integer")

        if self.water_gdf is not None and self.water_gdf.crs != self.admin_gdf.crs:
            self.water_gdf = self.water_gdf.to_crs(self.admin_gdf.crs)

    def filter_points_within_boundary(
        self,
        df: pd.DataFrame,
        lon_col: str = "lon",
        lat_col: str = "lat",
    ) -> pd.DataFrame:
        """
        Filter survey points to only those within admin boundaries.

        Uses a spatial join (predicate='within') against admin_gdf.
        Points that don't fall inside any admin feature are dropped
        and saved to intermediate_data for user inspection.

        Parameters
        ----------
        df : DataFrame
            Survey data with longitude / latitude columns.
        lon_col : str
            Name of the longitude column.
        lat_col : str
            Name of the latitude column.

        Returns
        -------
        DataFrame
            Filtered DataFrame containing only points within admin boundaries.
        """
        n_total = len(df)

        points_gdf = gpd.GeoDataFrame(
            df,
            geometry=gpd.points_from_xy(df[lon_col], df[lat_col]),
            crs="EPSG:4326",
        )

        # ---- Step 1: check containment against individual ADM polygons ----
        joined = gpd.sjoin(
            points_gdf,
            self.admin_gdf[["geometry"]],
            how="left",
            predicate="within",
        )

        within_mask = joined["index_right"].notna()
        # A point may match multiple overlapping features → deduplicate
        within_adm_idx = joined.index[within_mask].unique()
        adm_miss_idx = df.index.difference(within_adm_idx)

        if len(adm_miss_idx) == 0:
            self.log(f"BOUNDARY_FILTER | All {n_total} points within boundary")
            return df

        # ---- Step 2: ADM0 fallback for ADM-level misses ----
        # Points that don't fall inside any individual ADM polygon may still be
        # valid — they can land in tiny gaps between adjacent polygons due to
        # boundary data imprecision. Re-check them against the country boundary
        # before dropping.
        # Use the explicitly provided ADM0 boundary if available (preferred —
        # e.g. a more accurate WBG ADM0 shapefile). Otherwise dissolve admin_gdf.
        if self.adm0_gdf is not None:
            country_boundary = self.adm0_gdf[["geometry"]]
        else:
            union_geom = (
                self.admin_gdf.union_all()
                if hasattr(self.admin_gdf, "union_all")
                else self.admin_gdf.unary_union
            )
            country_boundary = gpd.GeoDataFrame(
                geometry=[union_geom], crs="EPSG:4326"
            )

        miss_points_gdf = gpd.GeoDataFrame(
            df.loc[adm_miss_idx],
            geometry=gpd.points_from_xy(
                df.loc[adm_miss_idx, lon_col],
                df.loc[adm_miss_idx, lat_col],
            ),
            crs="EPSG:4326",
        )
        joined_adm0 = gpd.sjoin(
            miss_points_gdf,
            country_boundary[["geometry"]],
            how="left",
            predicate="within",
        )
        rescued_mask = joined_adm0["index_right"].notna()
        rescued_idx = joined_adm0.index[rescued_mask].unique()
        truly_outside_idx = adm_miss_idx.difference(rescued_idx)

        n_rescued = len(rescued_idx)
        n_outside = len(truly_outside_idx)

        if n_rescued > 0:
            self.log(
                f"BOUNDARY_FILTER | {n_rescued} point(s) rescued by ADM0 fallback "
                f"(fell in gap between ADM polygons but within country boundary)"
            )

        if n_outside == 0:
            self.log(f"BOUNDARY_FILTER | All {n_total} points within boundary")
            keep_idx = within_adm_idx.union(rescued_idx)
            return df.loc[keep_idx].reset_index(drop=True)

        # ---- Save truly-outside points ----
        dropped_df = df.loc[truly_outside_idx].copy()
        if "geometry" in dropped_df.columns:
            dropped_df = dropped_df.drop(columns=["geometry"])

        if self.intermediate_dir is not None and not self.save_true_coordinates:
            csv_path = Path(self.intermediate_dir) / "dropped_outside_boundary.csv"
            dropped_df.drop(columns=[lon_col, lat_col]).to_csv(csv_path, index=True)
            self.log(
                f"BOUNDARY_FILTER | {n_outside} of {n_total} points dropped "
                f"(outside the admin boundaries) | Saved to {csv_path} (without coordinates)"
            )
        elif self.intermediate_dir is not None:
            csv_path = Path(self.intermediate_dir) / "dropped_outside_boundary.csv"
            dropped_df.to_csv(csv_path, index=True)

            valid_mask = dropped_df[lon_col].notna() & dropped_df[lat_col].notna()
            geo_df = dropped_df[valid_mask]
            dropped_gdf = gpd.GeoDataFrame(
                geo_df,
                geometry=gpd.points_from_xy(geo_df[lon_col], geo_df[lat_col]),
                crs="EPSG:4326",
            )
            geojson_path = Path(self.intermediate_dir) / "dropped_outside_boundary.geojson"
            dropped_gdf.to_file(geojson_path, driver="GeoJSON")

            self.log(
                f"BOUNDARY_FILTER | {n_outside} of {n_total} points dropped "
                f"(outside the admin boundaries) | Saved to {csv_path} and {geojson_path}"
            )
        else:
            self.log(
                f"BOUNDARY_FILTER | {n_outside} of {n_total} points dropped "
                f"(outside the admin boundaries) | No output_dir set, files not saved"
            )

        keep_idx = within_adm_idx.union(rescued_idx)
        return df.loc[keep_idx].reset_index(drop=True)

    def _download_admin_boundaries(self) -> gpd.GeoDataFrame:
        """
        Download administrative boundaries from geoBoundaries or GADM.
        Tries geoBoundaries first, falls back to GADM if that fails.
        """
        if self.country_iso3 is None:
            raise ValueError("country_iso3 required for downloading admin boundaries")

        # Try geoBoundaries first
        try:
            return self._download_from_geoboundaries()
        except Exception as e:
            warnings.warn(
                f"geoBoundaries download failed: {e}. Trying GADM..."
            )
            # Fall back to GADM
            try:
                return self._download_from_gadm()
            except Exception as e2:
                raise RuntimeError(
                    f"Failed to download admin boundaries from both geoBoundaries and GADM. "
                    f"geoBoundaries error: {e}, GADM error: {e2}"
                )

    def find_most_granular_admin(self, max_level: int = 5) -> gpd.GeoDataFrame:
        """
        Auto-discover and download the most granular admin level available.

        Tries admin levels from max_level down to 0 using geoBoundaries,
        then falls back to GADM. Updates self.admin_level and self.admin_gdf
        with the result.

        Parameters
        ----------
        max_level : int
            Highest admin level to attempt (default: 5).

        Returns
        -------
        GeoDataFrame
            Admin boundaries at the most granular level found.
        """
        if self.country_iso3 is None:
            raise ValueError("country_iso3 required for admin level discovery")

        original_level = self.admin_level

        # Try each level from most granular to least
        for level in range(max_level, -1, -1):
            self.admin_level = level
            # Try geoBoundaries
            try:
                gdf = self._download_from_geoboundaries()
                print(f"Found most granular admin level: ADM{level} "
                      f"({len(gdf)} features) from geoBoundaries")
                self.admin_gdf = gdf
                return gdf
            except Exception:
                pass
            # Try GADM
            try:
                gdf = self._download_from_gadm()
                print(f"Found most granular admin level: ADM{level} "
                      f"({len(gdf)} features) from GADM")
                self.admin_gdf = gdf
                return gdf
            except Exception:
                pass

        # Restore original level if nothing worked
        self.admin_level = original_level
        raise RuntimeError(
            f"Could not find any admin level (0-{max_level}) for {self.country_iso3} "
            f"from either geoBoundaries or GADM"
        )

    def _download_from_geoboundaries(self) -> gpd.GeoDataFrame:
        """
        Download administrative boundaries from geoBoundaries API.
        Downloads GeoJSON via requests (with verify=False for SSL compatibility)
        and saves locally for caching.
        """
        adm_code = f"ADM{self.admin_level}"
        api_url = f"https://www.geoboundaries.org/api/current/gbOpen/{self.country_iso3}/{adm_code}/"

        # Reuse cached download if present
        cached_path = os.path.join(
            self.download_dir,
            f"{self.country_iso3}_admin_level{self.admin_level}_geoboundaries.geojson",
        )
        if os.path.exists(cached_path):
            try:
                gdf_cached = gpd.read_file(cached_path)
                if len(gdf_cached) > 0 and gdf_cached.geometry.notna().any():
                    print(f"Using cached geoBoundaries admin boundaries: {cached_path}")
                    if gdf_cached.crs is None:
                        gdf_cached.set_crs("EPSG:4326", inplace=True)
                    elif gdf_cached.crs.to_epsg() != 4326:
                        gdf_cached = gdf_cached.to_crs("EPSG:4326")
                    return gdf_cached
            except Exception:
                pass

        print(f"Downloading admin boundaries from geoBoundaries: {self.country_iso3} {adm_code}...")

        # Step 1: Query the API for metadata
        response = requests.get(api_url, timeout=30, verify=False)
        response.raise_for_status()
        metadata = response.json()

        # Step 2: Get the GeoJSON download URL
        geojson_url = metadata.get("gjDownloadURL") or metadata.get("simplifiedGeometryGeoJSON")
        if not geojson_url:
            raise ValueError("No download URL found in geoBoundaries response")

        # Step 3: Download the GeoJSON file via requests (SSL-safe)
        dl_response = requests.get(geojson_url, timeout=60, verify=False)
        dl_response.raise_for_status()

        # Step 4: Save to disk, then read with geopandas
        with open(cached_path, "wb") as f:
            f.write(dl_response.content)

        gdf = gpd.read_file(cached_path)

        # Basic validity check
        if len(gdf) == 0 or not gdf.geometry.notna().any():
            raise ValueError("geoBoundaries returned an empty layer")

        # Ensure WGS84
        if gdf.crs is None:
            gdf.set_crs("EPSG:4326", inplace=True)
        elif gdf.crs.to_epsg() != 4326:
            gdf = gdf.to_crs("EPSG:4326")

        print(f"Saved admin boundaries to {cached_path}")
        print(f"Successfully downloaded {len(gdf)} admin boundaries from geoBoundaries")
        return gdf

    def _download_from_gadm(self) -> gpd.GeoDataFrame:
        """
        Download administrative boundaries from GADM.
        Downloads JSON via requests (with verify=False for SSL compatibility)
        and saves locally for caching.
        """
        url = f"https://geodata.ucdavis.edu/gadm/gadm4.1/json/gadm41_{self.country_iso3}_{self.admin_level}.json"

        # Reuse cached download if present
        cached_path = os.path.join(
            self.download_dir,
            f"{self.country_iso3}_admin_level{self.admin_level}_gadm.json",
        )
        if os.path.exists(cached_path):
            try:
                gdf_cached = gpd.read_file(cached_path)
                if len(gdf_cached) > 0 and gdf_cached.geometry.notna().any():
                    print(f"Using cached GADM admin boundaries: {cached_path}")
                    if gdf_cached.crs is None:
                        gdf_cached.set_crs("EPSG:4326", inplace=True)
                    elif gdf_cached.crs.to_epsg() != 4326:
                        gdf_cached = gdf_cached.to_crs("EPSG:4326")
                    return gdf_cached
            except Exception:
                pass

        print(f"Downloading admin boundaries from GADM: {self.country_iso3} level {self.admin_level}...")

        # Download JSON via requests (SSL-safe)
        response = requests.get(url, timeout=60, verify=False)
        response.raise_for_status()

        # Save to disk, then read with geopandas
        with open(cached_path, "wb") as f:
            f.write(response.content)

        gdf = gpd.read_file(cached_path)

        # Ensure WGS84
        if gdf.crs is None:
            gdf.set_crs("EPSG:4326", inplace=True)
        elif gdf.crs.to_epsg() != 4326:
            gdf = gdf.to_crs("EPSG:4326")

        print(f"Saved admin boundaries to {cached_path}")
        print(f"Successfully downloaded {len(gdf)} admin boundaries from GADM")
        return gdf

    def download_population_raster(self, year: int = 2025) -> str:
        """
        Download WorldPop population raster for the country.
        Uses WorldPop Global 2015-2030 dataset (R2025A v1, constrained, 100m resolution).
        
        Args:
            year (int): Year for population data (2015-2030). Default: 2025.
            
        Returns:
            str: Path to downloaded raster file.
        """
        if self.country_iso3 is None:
            raise ValueError("country_iso3 required for downloading population raster")
        
        # WorldPop URL pattern (R2025A v1, constrained, 100m)
        # https://data.worldpop.org/GIS/Population/Global_2015_2030/R2025A/{year}/{ISO3}/v1/100m/constrained/{iso3}_pop_{year}_CN_100m_R2025A_v1.tif
        country_lower = self.country_iso3.lower()
        country_upper = self.country_iso3.upper()
        url = f"https://data.worldpop.org/GIS/Population/Global_2015_2030/R2025A/{year}/{country_upper}/v1/100m/constrained/{country_lower}_pop_{year}_CN_100m_R2025A_v1.tif"
        
        print(f"Downloading WorldPop raster for {self.country_iso3} ({year}) from R2025A v1...")
        

        
        # Download file
        output_path = os.path.join(self.download_dir, f"{country_lower}_worldpop_{year}.tif")
        
        response = requests.get(url, timeout=60, stream=True, verify=False)
        response.raise_for_status()
        
        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print(f"Successfully downloaded WorldPop raster to {output_path}")
        self.population_raster_path = output_path
        return output_path

    def download_water_bodies(self) -> gpd.GeoDataFrame:
        """
        Download water bodies from OpenStreetMap using Overpass API.
        Downloads major water bodies (natural=water, waterway=*, etc.) within country bounds.
        
        Note: This method may fail due to Overpass API timeouts or rate limits.
        Returns None if download fails.
        """
        if self.admin_gdf is None:
            raise ValueError("Admin boundaries must be loaded before downloading water bodies")
        
        print(f"Downloading water bodies from OpenStreetMap for {self.country_iso3}...")
        
        # Get bounding box from admin boundaries
        bounds = self.admin_gdf.total_bounds  # (minx, miny, maxx, maxy)
        bbox_str = f"{bounds[1]},{bounds[0]},{bounds[3]},{bounds[2]}"  # (south,west,north,east)
        
        # Overpass API query for water bodies
        overpass_url = "https://overpass-api.de/api/interpreter"
        query = f"""
        [out:json][timeout:90][bbox:{bbox_str}];
        (
          way["natural"="water"];
          way["waterway"~"river|stream|canal"];
          relation["natural"="water"];
          relation["waterway"~"river|stream|canal"];
        );
        out geom;
        """
        
        try:
            response = requests.post(overpass_url, data={'data': query}, timeout=120, verify=False)
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            warnings.warn(
                f"Failed to download water bodies from OpenStreetMap: {e}. "
                "This is often due to API timeouts or rate limits. Continuing without water data."
            )
            return None
        
        # Parse OSM data to GeoDataFrame
        import json
        from shapely.geometry import Polygon, LineString, MultiPolygon
        
        osm_data = response.json()
        geometries = []
        properties = []
        
        for element in osm_data.get('elements', []):
            if element.get('type') == 'way' and 'geometry' in element:
                coords = [(node['lon'], node['lat']) for node in element['geometry']]
                if len(coords) > 2:
                    if coords[0] == coords[-1]:  # Closed way = polygon
                        geometries.append(Polygon(coords))
                    else:  # Open way = linestring
                        geometries.append(LineString(coords))
                    properties.append(element.get('tags', {}))
        
        if not geometries:
            warnings.warn("No water bodies found in OSM data")
            return None
        
        water_gdf = gpd.GeoDataFrame(properties, geometry=geometries, crs="EPSG:4326")
        
        # Save as shapefile
        output_path = os.path.join(
            self.download_dir,
            f"{self.country_iso3}_water_bodies_osm.shp"
        )
        water_gdf.to_file(output_path, driver="ESRI Shapefile")
        print(f"Saved water bodies to {output_path}")
        
        print(f"Successfully downloaded {len(water_gdf)} water features from OSM")
        
        self.water_gdf = water_gdf
        return water_gdf

    def get_admin_gdf(self) -> gpd.GeoDataFrame:
        """
        Returns the administrative boundary GeoDataFrame.
        """
        return self.admin_gdf

    def get_admin_polygon(self) -> Polygon:
        """
        Returns the unified administrative boundary polygon.
        """
        return self.admin_gdf.unary_union

    def get_admin_level(self) -> int:
        """
        Returns the administrative level of the boundary.
        """
        return self.admin_level

    def get_water_bodies(self) -> Optional[gpd.GeoDataFrame]:
        """
        Returns water body geometries if available.
        """
        return self.water_gdf

    def get_water_gdf(self) -> Optional[gpd.GeoDataFrame]:
        """
        Returns water body geometries if available (alias for get_water_bodies).
        """
        return self.water_gdf

    def get_population_dataset(self):
        """
        Opens and returns the population raster using rasterio.
        """
        if self.population_raster_path is None:
            return None

        return rasterio.open(self.population_raster_path)

    def open_population_raster(self):
        """
        Opens the population raster using rasterio (alias for get_population_dataset).
        """
        return self.get_population_dataset()

    def get_utm_epsg(self) -> Optional[int]:
        """
        Returns UTM EPSG code. If not provided by user, infers from admin boundary centroid.
        """
        if self.utm_epsg is not None:
            return self.utm_epsg

        # Infer from admin boundary centroid
        centroid = self.admin_gdf.unary_union.centroid
        lon, lat = centroid.x, centroid.y

        # Calculate UTM zone from longitude
        zone = int((lon + 180) / 6) + 1
        
        # Northern or Southern hemisphere
        if lat >= 0:
            epsg = 32600 + zone  # North
        else:
            epsg = 32700 + zone  # South

        return epsg

    def has_admin(self) -> bool:
        """
        Returns True if administrative boundary is available.
        """
        return self.admin_gdf is not None

    def has_population(self) -> bool:
        """
        Returns True if a population raster is available.
        """
        return self.population_raster_path is not None

    def has_water(self) -> bool:
        """
        Returns True if water body geometries are available.
        """
        return self.water_gdf is not None
