"""ESA WorldCover 2021 10 m class aggregation."""

from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.mask import mask
from pyproj import Transformer
from shapely.ops import transform


CLASS_MAP = {10: "tree", 20: "shrub", 30: "grass", 40: "cropland", 50: "built", 60: "bare", 80: "water"}


def process_worldcover(grid, worldcover_raster):
    raster_path = Path(worldcover_raster)
    if not raster_path.exists():
        raise FileNotFoundError(worldcover_raster)
    if not isinstance(grid, gpd.GeoDataFrame):
        raise ValueError("grid must be a GeoDataFrame")
    grid = grid.copy()

    metrics = {key: [] for key in (
        "tree_cover_area_m2", "tree_cover_pct", "built_up_area_m2", "built_up_pct",
        "grassland_area_m2", "water_area_m2", "green_deficit")}

    with rasterio.open(raster_path) as dataset:
        transformer = Transformer.from_crs("EPSG:4326", dataset.crs, always_xy=True)
        for geometry in grid.geometry:
            working = transform(transformer.transform, geometry)
            try:
                data, transform_used = mask(dataset, [working], crop=True, all_touched=False)
            except ValueError:
                data = np.empty((1, 0, 0), dtype="uint8")
                transform_used = dataset.transform
            values = data[0].ravel()
            values = values[(values >= 0) & (values < 100)]
            resolution = abs(transform_used.a * transform_used.e)
            pixel_area = max(resolution, 100.0)
            counts = np.unique(values, return_counts=True)
            counts_by_class = dict(zip(counts[0].tolist(), counts[1].tolist()))

            total_pixels = int(sum(counts_by_class.values()))
            tree_pixels = int(counts_by_class.get(10, 0))
            built_pixels = int(counts_by_class.get(50, 0))
            grass_pixels = int(counts_by_class.get(30, 0))
            water_pixels = int(counts_by_class.get(80, 0))

            if total_pixels:
                tree_pct = 100.0 * tree_pixels / total_pixels
                built_pct = 100.0 * built_pixels / total_pixels
            else:
                tree_pct = 0.0
                built_pct = 0.0

            metrics["tree_cover_area_m2"].append(tree_pixels * pixel_area)
            metrics["tree_cover_pct"].append(tree_pct)
            metrics["built_up_area_m2"].append(built_pixels * pixel_area)
            metrics["built_up_pct"].append(built_pct)
            metrics["grassland_area_m2"].append(grass_pixels * pixel_area)
            metrics["water_area_m2"].append(water_pixels * pixel_area)
            metrics["green_deficit"].append(1.0 - tree_pct / 100.0)

    for key, values in metrics.items():
        grid[key] = values
    return grid
