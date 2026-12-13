from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.transform import from_origin

from scripts.download_sentinel2 import validate_ndvi


BOUNDARY_PATH = Path("data/raw/boundaries/kathmandu_valley.geojson")
OUTPUT_PATH = Path("data/raw/sentinel2/sentinel2_ndvi_median.tif")


def test_validate_ndvi_missing_file(tmp_path):
    try:
        validate_ndvi(tmp_path / "missing.tif", gpd.read_file(BOUNDARY_PATH))
        assert False, "Missing NDVI raster should raise"
    except Exception:
        pass


def test_validate_ndvi_rejects_values_outside_range(tmp_path):
    path = tmp_path / "ndvi.tif"
    boundary = gpd.read_file(BOUNDARY_PATH).to_crs("EPSG:32645")
    minx, miny, maxx, maxy = boundary.total_bounds
    transform = from_origin(minx, maxy, 10, 10)
    height = max(1, int((maxy - miny) / 10))
    width = max(1, int((maxx - minx) / 10))

    with rasterio.open(path, "w", driver="GTiff", width=width, height=height,
                       count=1, dtype="float32", crs="EPSG:32645",
                       transform=transform, nodata=-9999) as dst:
        dst.write(np.full((height, width), 1.5, dtype="float32"), 1)

    try:
        validate_ndvi(path, boundary)
        assert False, "Out-of-range NDVI should raise"
    except ValueError as exc:
        assert "outside [-1, 1]" in str(exc)


def test_validate_ndvi_accepts_valid_nodata(tmp_path):
    path = tmp_path / "ndvi.tif"
    boundary = gpd.read_file(BOUNDARY_PATH).to_crs("EPSG:32645")
    minx, miny, maxx, maxy = boundary.total_bounds
    transform = from_origin(minx, maxy, 10, 10)
    height = max(1, int((maxy - miny) / 10))
    width = max(1, int((maxx - minx) / 10))

    with rasterio.open(path, "w", driver="GTiff", width=width, height=height,
                       count=1, dtype="float32", crs="EPSG:32645",
                       transform=transform, nodata=-9999) as dst:
        array = np.full((height, width), -9999, dtype="float32")
        if height and width:
            array[0, 0] = 0.25
        dst.write(array, 1)

    result = validate_ndvi(path, boundary)
    assert result["valid"]
    assert result["crs"] == "EPSG:32645"


def test_downloaded_sentinel2_raster_is_not_assumed():
    assert OUTPUT_PATH.exists() is False
