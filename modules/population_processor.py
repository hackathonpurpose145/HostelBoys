"""Aggregate WorldPop population rasters onto a planning grid."""

import geopandas as gpd

from modules.raster_processor import zonal_sum_raster


def process_population(grid, population_raster, children_raster=None, elderly_raster=None):
    if not isinstance(grid, gpd.GeoDataFrame):
        grid = gpd.GeoDataFrame(grid, geometry="geometry", crs="EPSG:4326")
    grid = grid.copy()
    population_total = []
    children = []
    elderly = []

    grid_crs = grid.crs.to_string() if grid.crs else "EPSG:4326"
    for geometry in grid.geometry:
        pop, _ = zonal_sum_raster(population_raster, geometry, geometry_crs=grid_crs)
        population_total.append(max(0.0, pop))
        if children_raster:
            child_value, _ = zonal_sum_raster(children_raster, geometry, geometry_crs=grid_crs)
            children.append(max(0.0, child_value))
        else:
            children.append(0.0)
        if elderly_raster:
            elderly_value, _ = zonal_sum_raster(elderly_raster, geometry, geometry_crs=grid_crs)
            elderly.append(max(0.0, elderly_value))
        else:
            elderly.append(0.0)

    grid["population_total"] = population_total
    grid["population_density_km2"] = grid.apply(
        lambda row: float(row["population_total"] * 1_000_000.0 / max(float(row["area_m2"]), 1.0)), axis=1
    )
    grid["children_0_14"] = children
    grid["elderly_65_plus"] = elderly
    grid["children_share"] = grid.apply(
        lambda row: float(row["children_0_14"] / row["population_total"])
        if row["population_total"] > 0 else 0.0,
        axis=1,
    )
    grid["elderly_share"] = grid.apply(
        lambda row: float(row["elderly_65_plus"] / row["population_total"])
        if row["population_total"] > 0 else 0.0,
        axis=1,
    )
    return grid
