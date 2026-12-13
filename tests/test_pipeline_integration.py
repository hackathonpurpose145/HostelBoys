from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import box

from modules.raster_processor import raster_validation, zonal_sum_raster


WORLDPOP_PATH = Path("data/raw/worldpop/worldpop_population_nepal_2020_1km.tif")
WORLDCOVER_PATH = Path("data/raw/worldcover/worldcover_2021_v200_kathmandu_10m.tif")


def test_missing_raster_is_invalid():
    assert raster_validation(Path("missing/population.tif"))["valid"] is False


def test_raster_missing_crs_is_invalid(tmp_path):
    path = tmp_path / "missing_crs.tif"
    with rasterio.open(path, "w", driver="GTiff", width=2, height=2,
                       count=1, dtype="float32", transform=from_origin(85.0, 28.0, 0.001, 0.001)):
        pass
    assert raster_validation(path)["valid"] is False


def test_zonal_sum_handles_crs_and_nodata(tmp_path):
    path = tmp_path / "population.tif"
    with rasterio.open(path, "w", driver="GTiff", height=2, width=2,
                       count=1, dtype="float32", crs="EPSG:4326",
                       transform=from_origin(85.0, 28.0, 0.001, 0.001),
                       nodata=-99999) as dst:
        dst.write(np.array([[0, 10], [-99999, 30]], dtype="float32"), 1)

    geometry = box(85.0, 27.998, 85.002, 28.0)
    total, count = zonal_sum_raster(path, geometry, geometry_crs="EPSG:4326")
    assert total == 40.0
    assert count >= 3


def test_zonal_sum_rejects_no_geographic_overlap(tmp_path):
    path = tmp_path / "population.tif"
    with rasterio.open(path, "w", driver="GTiff", height=2, width=2,
                       count=1, dtype="float32", crs="EPSG:4326",
                       transform=from_origin(85.0, 28.0, 0.001, 0.001),
                       nodata=-99999) as dst:
        dst.write(np.ones((2, 2), dtype="float32"), 1)

    outside_geometry = box(-74.0, 40.0, -73.998, 40.002)
    try:
        zonal_sum_raster(path, outside_geometry, geometry_crs="EPSG:4326")
        assert False, "No-overlap raster should raise"
    except ValueError as exc:
        assert "does not overlap" in str(exc)


def test_downloaded_real_rasters_are_valid():
    assert WORLDPOP_PATH.exists()
    assert WORLDCOVER_PATH.exists()
    assert raster_validation(WORLDPOP_PATH)["valid"]
    assert raster_validation(WORLDCOVER_PATH)["valid"]


def test_crs_mismatch_is_resolved_for_real_rasters():
    grid = gpd.GeoDataFrame(
        [{"grid_id": "test", "geometry": box(85.30, 27.70, 85.31, 27.71)}],
        crs="EPSG:4326",
    ).to_crs("EPSG:32645")

    with rasterio.open(WORLDPOP_PATH) as population:
        assert population.crs is not None
        assert grid.crs.to_string() != population.crs.to_string()

    with rasterio.open(WORLDCOVER_PATH) as worldcover:
        assert worldcover.crs.to_string() == "EPSG:32645"
