"""Land surface temperature raster validation and grid aggregation."""

import geopandas as gpd

from modules.raster_processor import zonal_percentile_raster, temperature_celsius_from_landsat


def process_landsat(grid, temperature_raster, uncertainty_raster=None, observation_raster=None):
    if not isinstance(grid, gpd.GeoDataFrame):
        raise ValueError("grid must be a GeoDataFrame")
    grid = grid.copy()
    means, medians, p90s, counts = [], [], [], []
    uncertainties = []

    for geometry in grid.geometry:
        stats = zonal_percentile_raster(temperature_raster, geometry, geometry_crs="EPSG:4326")
        means.append(stats["mean"])
        medians.append(stats["median"])
        p90s.append(stats["p90"])
        counts.append(stats["count"])

        if uncertainty_raster:
            uncertainty = zonal_percentile_raster(uncertainty_raster, geometry, geometry_crs="EPSG:4326")
            uncertainties.append(uncertainty["median"])
        else:
            uncertainties.append(None)

    grid["lst_mean_c"] = means
    grid["lst_median_c"] = medians
    grid["lst_p90_c"] = p90s
    grid["lst_observation_count"] = counts
    grid["lst_uncertainty_c"] = uncertainties
    return grid
