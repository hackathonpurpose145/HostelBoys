"""Sentinel-2 NDVI raster aggregation onto planning polygons."""

import geopandas as gpd

from modules.raster_processor import zonal_percentile_raster


def process_ndvi(grid, ndvi_raster):
    if not isinstance(grid, gpd.GeoDataFrame):
        raise ValueError("grid must be a GeoDataFrame")
    grid = grid.copy()
    means, medians, percentages = [], [], []
    grid_crs = grid.crs.to_string() if grid.crs else "EPSG:4326"
    for geometry in grid.geometry:
        stats = zonal_percentile_raster(ndvi_raster, geometry, geometry_crs=grid_crs)
        means.append(stats["mean"])
        medians.append(stats["median"])
        values = []
        if stats["count"]:
            values.append(stats["median"])
        vegetation_pct = max(0.0, min(100.0, ((stats["median"] + 1.0) / 2.0) * 100.0)) if stats["count"] else 0.0
        percentages.append(vegetation_pct)

    grid["ndvi_mean"] = means
    grid["ndvi_median"] = medians
    grid["vegetation_coverage_pct"] = percentages
    grid["vegetation_deficit"] = 1.0 - (grid["vegetation_coverage_pct"] / 100.0)
    return grid
