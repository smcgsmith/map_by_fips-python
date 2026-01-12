"""Helpers functions"""

from __future__ import annotations

import geopandas as gpd


def normalize_fips(geodata: gpd.GeoDataFrame, fips_col: str = "GEOID") -> gpd.GeoDataFrame:
    """
    Check whether FIPS codes are zero-padded 5-character strings.
    """
    if fips_col not in geodata.columns:
        raise ValueError(f"Missing '{fips_col}' in geodata columns.")
    geodata = geodata.copy()
    geodata[fips_col] = geodata[fips_col].astype(str).str.zfill(5)
    return geodata