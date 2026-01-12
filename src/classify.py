"""Classification utilities for univariate and bivariate mapping."""

from __future__ import annotations

from dataclasses import dataclass

import mapclassify as mc
import numpy as np
import pandas as pd


@dataclass(frozen=True)
class BivariateClasses:
    """Container for bivariate class labels and breaks."""

    labels: pd.Series
    x_bins: np.ndarray
    y_bins: np.ndarray


def classify_univariate(values: pd.Series, k: int = 5, scheme: str = "quantiles") -> mc.MapClassifier:
    """Classify values into discrete bins.

    Args:
        values: Numeric series to classify.
        k: Number of classes.
        scheme: Mapclassify scheme name ("quantiles", "fisher_jenks", etc.).

    Returns:
        MapClassifier instance.
    """
    classifier = mc.classify(values.dropna().to_numpy(), scheme=scheme, k=k)
    return classifier


def classify_bivariate(
    data: pd.DataFrame,
    x_col: str,
    y_col: str,
    k: int = 3,
    scheme: str = "quantiles",
) -> BivariateClasses:
    """Assign bivariate class labels based on two numeric columns.

    Args:
        data: DataFrame containing the columns.
        x_col: First variable.
        y_col: Second variable.
        k: Number of bins per variable.
        scheme: Mapclassify scheme name.

    Returns:
        BivariateClasses with label series (e.g., "1-2") and bin edges.
    """
    x_classifier = mc.classify(data[x_col].dropna().to_numpy(), scheme=scheme, k=k)
    y_classifier = mc.classify(data[y_col].dropna().to_numpy(), scheme=scheme, k=k)

    x_bins = np.concatenate(([float("-inf")], x_classifier.bins))
    y_bins = np.concatenate(([float("-inf")], y_classifier.bins))

    x_ids = pd.cut(data[x_col], bins=x_bins, labels=False, include_lowest=True) + 1
    y_ids = pd.cut(data[y_col], bins=y_bins, labels=False, include_lowest=True) + 1

    labels = x_ids.astype("Int64").astype(str) + "-" + y_ids.astype("Int64").astype(str)
    return BivariateClasses(labels=labels, x_bins=x_bins, y_bins=y_bins)
