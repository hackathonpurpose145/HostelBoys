from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio

from modules.landcover_processor import process_worldcover


SOURCE_PATH = Path("data/raw/worldcover/ESA_WorldCover_10m_2021_v200_N27E084_Map.tif")
CLIPPED_PATH = Path("data/raw/worldcover/worldcover_2021_v200_kathmandu_10m.tif")
BOUNDARY_PATH = Path("data/raw/boundaries/kathmandu_valley.geojson")


def test_worldcover_source_and_clipped_rasters_are_valid():
    assert SOURCE_PATH.exists()
    assert CLIPPED_PATH.exists()

    with rasterio.open(SOURCE_PATH) as source:
        assert source.crs is not None
        assert np.isin(np.unique(source.read(1)), [10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 100]).all()

    with rasterio.open(CLIPPED_PATH) as clipped:
        assert clipped.crs.to_string() == "EPSG:32645"
        assert 8.0 <= abs(clipped.transform.a) <= 12.0
        assert 8.0 <= abs(clipped.transform.e) <= 12.0
        assert np.isin(np.unique(clipped.read(1)), [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 100]).all()


def test_worldcover_processor_returns_real_class_metrics():
    boundary = gpd.read_file(BOUNDARY_PATH).to_crs("EPSG:4326")
    grid = gpd.GeoDataFrame(
        [{"grid_id": "test-1", "geometry": boundary.geometry.iloc[0]}],
        crs="EPSG:4326",
    ).to_crs("EPSG:4326")

    result = process_worldcover(grid, CLIPPED_PATH)
    assert "tree_cover_pct" in result
    assert "built_up_pct" in result
    assert float(result["tree_cover_pct"].iloc[0]) >= 0.0
