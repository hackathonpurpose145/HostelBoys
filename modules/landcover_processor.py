"""ESA WorldCover 2021 10 m class aggregation."""

from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.mask import mask


CLASS_MAP = {10: "tree", 20: "shrub", 30: "grass", 40: "cropland", 50: "built", 60: "bare", 80: "water"}


def process_worldcover(grid, worldcover_raster):
    raster_path = Path(worldcover_raster)
    if not raster_path.exists():
        raise FileNotFoundError(worldcover_raster)
    if not isinstance(grid, gpd.GeoDataFrame):
        raise ValueError("grid must be a GeoDataFrame")
    grid = grid.copy()

    metrics = {key: [] for key in (
        "tree_cover_area_m2", "shrubland_area_m2", "grassland_area_m2",
        "cropland_area_m2", "built_up_area_m2", "bare_area_m2", "water_area_m2",
        "tree_cover_pct", "shrubland_pct", "grassland_pct", "cropland_pct",
        "built_up_pct", "bare_pct", "water_pct", "green_deficit")}

    with rasterio.open(raster_path) as dataset:
        if dataset.crs is None:
            raise ValueError("WorldCover raster has no CRS")
        working_grid = grid.to_crs(dataset.crs)

        for geometry in working_grid.geometry:
            try:
                data, transform_used = mask(dataset, [geometry], crop=True, all_touched=False)
            except ValueError:
                data = np.empty((1, 0, 0), dtype="uint8")
                transform_used = dataset.transform

            values = data[0].ravel()
            if dataset.nodata is not None:
                values = values[values != dataset.nodata]
            values = values[np.isin(values, list(CLASS_MAP.keys()))]

            pixel_area = abs(transform_used.a * transform_used.e)
            if not np.isfinite(pixel_area) or pixel_area <= 0:
                raise ValueError("WorldCover raster has an invalid pixel area")

            counts = np.unique(values, return_counts=True)
            counts_by_class = dict(zip(counts[0].tolist(), counts[1].tolist()))
            total_pixels = int(sum(counts_by_class.values()))

            class_pixels = {class_id: int(counts_by_class.get(class_id, 0)) for class_id in CLASS_MAP}
            percentages = {
                class_id: (100.0 * class_pixels[class_id] / total_pixels if total_pixels else 0.0)
                for class_id in CLASS_MAP
            }

            metrics["tree_cover_area_m2"].append(class_pixels[10] * pixel_area)
            metrics["shrubland_area_m2"].append(class_pixels[20] * pixel_area)
            metrics["grassland_area_m2"].append(class_pixels[30] * pixel_area)
            metrics["cropland_area_m2"].append(class_pixels[40] * pixel_area)
            metrics["built_up_area_m2"].append(class_pixels[50] * pixel_area)
            metrics["bare_area_m2"].append(class_pixels[60] * pixel_area)
            metrics["water_area_m2"].append(class_pixels[80] * pixel_area)

            metrics["tree_cover_pct"].append(percentages[10])
            metrics["shrubland_pct"].append(percentages[20])
            metrics["grassland_pct"].append(percentages[30])
            metrics["cropland_pct"].append(percentages[40])
            metrics["built_up_pct"].append(percentages[50])
            metrics["bare_pct"].append(percentages[60])
            metrics["water_pct"].append(percentages[80])
            metrics["green_deficit"].append(1.0 - percentages[10] / 100.0)

    for key, values in metrics.items():
        grid[key] = values
    return grid
