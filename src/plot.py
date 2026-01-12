"""Plotting utilities for county-level choropleths."""

from __future__ import annotations

from typing import Iterable

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.classify import classify_bivariate, classify_univariate
from src.data import normalize_fips


def map_by_fips(
    geodata: gpd.GeoDataFrame,
    values: pd.DataFrame,
    value_col: str,
    fips_col: str = "GEOID",
    continental_us: bool = False,
    k: int = 5,
    scheme: str = "quantiles",
    cmap: str = "viridis",
    missing_color: str = "#eeeeee",
    figsize: tuple[float, float] = (10, 6),
    ax: plt.Axes | None = None,
) -> plt.Axes:
    """
    Univariate county-level map.
    """
    geodata = normalize_fips(geodata, fips_col=fips_col)
    if continental_us:
        excluded_states = {"02", "15", "60", "66", "69", "72", "78"}
        state_fips = geodata[fips_col].str.slice(0, 2)
        geodata = geodata.loc[~state_fips.isin(excluded_states)].copy()
    values = values.copy()
    values[fips_col] = values[fips_col].astype(str).str.zfill(5)

    merged = geodata.merge(values[[fips_col, value_col]], on=fips_col, how="left")
    classifier = classify_univariate(merged[value_col], k=k, scheme=scheme)
    if ax is None:
        _, ax = plt.subplots(figsize=figsize)

    merged.plot(
        column=value_col,
        ax=ax,
        cmap=cmap,
        scheme=scheme,
        k=k,
        missing_kwds={"color": missing_color, "label": "Missing"},
        legend=True,
    )
    ax.set_axis_off()
    return ax


def _default_bivariate_palette(k: int) -> list[str]:
    """Generate a default bivariate palette (k x k) from two sequential palettes."""
    base_x = plt.get_cmap("Blues")
    base_y = plt.get_cmap("Oranges")
    colors = []
    for i in range(k):
        for j in range(k):
            color_x = np.array(base_x((i + 1) / (k + 1))[:3])
            color_y = np.array(base_y((j + 1) / (k + 1))[:3])
            blended = (color_x + color_y) / 2
            colors.append(tuple(blended))
    return colors


def map_by_fips_bivariate(
    geodata: gpd.GeoDataFrame,
    values: pd.DataFrame,
    x_col: str,
    y_col: str,
    fips_col: str = "GEOID",
    continental_us: bool = False,
    k: int = 3,
    scheme: str = "quantiles",
    palette: Iterable[str] | None = None,
    missing_color: str = "#eeeeee",
    figsize: tuple[float, float] = (10, 6),
    ax: plt.Axes | None = None,
) -> plt.Axes:
    """
    Bivariate county-level map.
    """
    geodata = normalize_fips(geodata, fips_col=fips_col)
    if continental_us:
        excluded_states = {"02", "15", "60", "66", "69", "72", "78"}
        state_fips = geodata[fips_col].str.slice(0, 2)
        geodata = geodata.loc[~state_fips.isin(excluded_states)].copy()
    values = values.copy()
    values[fips_col] = values[fips_col].astype(str).str.zfill(5)

    merged = geodata.merge(values[[fips_col, x_col, y_col]], on=fips_col, how="left")
    classes = classify_bivariate(merged, x_col=x_col, y_col=y_col, k=k, scheme=scheme)
    merged["bivariate_class"] = classes.labels

    if palette is None:
        palette = _default_bivariate_palette(k)

    if ax is None:
        _, ax = plt.subplots(figsize=figsize)

    class_order = [f"{i}-{j}" for i in range(1, k + 1) for j in range(1, k + 1)]
    color_map = dict(zip(class_order, palette, strict=False))
    colors = merged["bivariate_class"].map(color_map).fillna(missing_color)

    merged.plot(color=colors, ax=ax, linewidth=0, edgecolor="none")
    ax.set_axis_off()
    return ax
