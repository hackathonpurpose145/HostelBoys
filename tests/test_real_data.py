import numpy as np
import geopandas as gpd
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import box

from models.priority_model import calculate_priority
from models.vulnerability_model import calculate_vulnerability
from modules.raster_processor import temperature_celsius_from_landsat, sentinel_ndvi, raster_validation
from modules.spatial_processor import build_polygon_grid
from modules.population_processor import process_population


def test_landsat_temperature_conversion():
    celsius = temperature_celsius_from_landsat(np.array([30_000.0]))
    assert np.isclose(celsius[0], -21.61, atol=0.2)


def test_sentinel_ndvi():
    ndvi = sentinel_ndvi(np.array([0.1]), np.array([0.3]))
    assert np.isclose(ndvi[0], 0.5)


def test_population_sum_not_mean(tmp_path):
    raster_path = tmp_path / "population.tif"
    transform = from_origin(85.0, 28.0, 0.001, 0.001)
    with rasterio.open(raster_path, "w", driver="GTiff", height=2, width=2,
                       count=1, dtype="float32", crs="EPSG:4326", transform=transform,
                       nodata=-99999) as dst:
        dst.write(np.array([[10, 20], [-99999, 30]], dtype="float32"), 1)

    grid = gpd.GeoDataFrame(
        [{"grid_id": "test", "area_m2": 250_000,
          "geometry": box(85.0, 27.998, 85.002, 28.0)}],
        crs="EPSG:4326",
    )
    result = process_population(grid, raster_path)
    assert result.loc[0, "population_total"] >= 60


def test_raster_validation(tmp_path):
    raster_path = tmp_path / "valid.tif"
    transform = from_origin(85.0, 28.0, 0.001, 0.001)
    with rasterio.open(raster_path, "w", driver="GTiff", height=2, width=2,
                       count=1, dtype="float32", crs="EPSG:4326", transform=transform) as dst:
        dst.write(np.ones((1, 2, 2), dtype="float32"))
    assert raster_validation(raster_path)["valid"]


def test_projected_polygon_grid():
    boundary = gpd.GeoDataFrame(
        {"name": ["test"], "verified_boundary": [True]},
        geometry=[box(85.31, 27.70, 85.32, 27.71)], crs="EPSG:4326"
    )
    grid = build_polygon_grid(boundary, 500)
    assert len(grid) > 0
    assert grid.crs.to_string() == "EPSG:32645"
    assert grid["grid_id"].is_unique


def test_demographic_vulnerability():
    result = calculate_vulnerability({"children_share": 0.30, "elderly_share": 0.10})
    assert result == 0.2


def test_priority_missing_factor_adjustment():
    score, tier, contributions = calculate_priority({"heat_exposure": 0.8, "vulnerability": 0.6})
    assert 0.0 <= score <= 1.0
    assert "green_deficit" not in contributions
