"""Validation for planning grids, model outputs, and source data."""

import math

import geopandas as gpd


def validate_dataframe(df):
    issues = []
    if df is None or df.empty:
        return ["Planning data is empty"]
    if "grid_id" not in df:
        issues.append("Missing grid_id")
    elif df["grid_id"].duplicated().any():
        issues.append("Duplicate grid_id values")
    if "lat" not in df or "lon" not in df:
        issues.append("Missing latitude or longitude")
    for field in ("heat_exposure", "population_exposure", "green_deficit", "vulnerability"):
        if field not in df:
            issues.append(f"Missing model factor: {field}")
    for _, row in df.iterrows():
        for field in ("lat", "lon"):
            value = float(row.get(field, 0))
            if not math.isfinite(value):
                issues.append(f"Invalid {field} at {row.get('grid_id')}")
    if isinstance(df, gpd.GeoDataFrame):
        if df.geometry.isna().any() or (~df.geometry.is_valid).any():
            issues.append("Invalid or missing geometries")
        if not df.crs:
            issues.append("Planning grid has no CRS")
    return issues


def validate_score(score):
    return 0.0 <= float(score) <= 1.0


def validate_raster_values(values, nodata=None):
    import numpy as np
    array = np.asarray(values, dtype="float64")
    if nodata is not None:
        array = np.where(array == nodata, np.nan, array)
    return bool(np.isfinite(array).any())
