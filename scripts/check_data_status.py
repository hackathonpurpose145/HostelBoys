"""Audit real dataset integrity and geographic coverage."""

from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def raster_status(path, boundary, expected_classes=None):
    if not path.exists():
        return "MISSING", "file does not exist"
    try:
        with rasterio.open(path) as dataset:
            if dataset.crs is None:
                return "INVALID", "missing CRS"
            if dataset.width < 1 or dataset.height < 1:
                return "INVALID", "empty raster"
            projected_boundary = boundary.to_crs(dataset.crs)
            bounds = dataset.bounds
            overlap = (
                bounds.left < projected_boundary.total_bounds[2]
                and bounds.right > projected_boundary.total_bounds[0]
                and bounds.bottom < projected_boundary.total_bounds[3]
                and bounds.top > projected_boundary.total_bounds[1]
            )
            if not overlap:
                return "INVALID", "no Kathmandu Valley overlap"
            if expected_classes:
                classes = set(np.unique(dataset.read(1)).tolist())
                if not classes.intersection(expected_classes):
                    return "INVALID", "no expected land-cover classes"
            return "VALID", f"CRS={dataset.crs}, resolution={dataset.res}, size={path.stat().st_size} bytes"
    except (rasterio.errors.RasterioError, OSError, ValueError) as exc:
        return "INVALID", str(exc)


def boundary_status(path):
    if not path.exists():
        return "MISSING", "file does not exist"
    try:
        boundary = gpd.read_file(path)
        if boundary.empty:
            return "INVALID", "empty GeoJSON"
        if boundary.crs is None:
            return "INVALID", "missing CRS"
        boundary = boundary.to_crs("EPSG:4326")
        if boundary.geometry.is_empty.any() or (~boundary.geometry.is_valid).any():
            return "INVALID", "empty or invalid geometry"
        min_lon, min_lat, max_lon, max_lat = boundary.total_bounds
        if not (85.05 <= min_lon <= max_lon <= 85.55 and 27.50 <= min_lat <= max_lat <= 27.95):
            return "INVALID", "bounds outside Kathmandu Valley"
        return "VALID", f"CRS={boundary.crs}, features={len(boundary)}, size={path.stat().st_size} bytes"
    except Exception as exc:
        return "INVALID", str(exc)


def main():
    print("\n======================================")
    print("       GREENSHIELD AI DATA AUDIT")
    print("======================================\n")

    boundary_path = DATA / "raw/boundaries/kathmandu_valley.geojson"
    status, detail = boundary_status(boundary_path)
    print(f"Kathmandu boundary: [{status}] {detail}")

    try:
        boundary = gpd.read_file(boundary_path).to_crs("EPSG:4326")
    except Exception:
        boundary = gpd.GeoDataFrame(geometry=[], crs="EPSG:4326")

    checks = (
        ("WorldPop population", DATA / "raw/worldpop/worldpop_population_nepal_2020_1km.tif", None),
        ("ESA WorldCover", DATA / "raw/worldcover/worldcover_2021_v200_kathmandu_10m.tif", {10, 20, 30, 40, 50, 60, 80}),
        ("Landsat temperature", DATA / "raw/landsat" / "dummy.tif", None),
        ("Sentinel-2 NDVI", DATA / "raw/sentinel2" / "dummy.tif", None),
    )

    real_status = []
    for name, path, classes in checks:
        if name == "Landsat temperature":
            candidates = list((DATA / "raw/landsat").glob("*.tif"))
            path = candidates[0] if candidates else path
        if name == "Sentinel-2 NDVI":
            candidates = list((DATA / "raw/sentinel2").glob("*.tif"))
            path = candidates[0] if candidates else path
        status, detail = raster_status(path, boundary, classes)
        print(f"{name}: [{status}] {detail}")
        real_status.append(status == "VALID")

    processed = DATA / "processed/planning_grid.geojson"
    if processed.exists():
        try:
            grid = gpd.read_file(processed)
            if grid.empty or "grid_id" not in grid or grid["grid_id"].duplicated().any():
                print("Processed planning grid: [INVALID] empty or duplicate grid IDs")
            else:
                print(f"Processed planning grid: [VALID] features={len(grid)}, CRS={grid.crs}")
        except Exception as exc:
            print(f"Processed planning grid: [INVALID] {exc}")
    else:
        print("Processed planning grid: [MISSING]")

    print("\nOpenStreetMap: [MISSING] no verified local feature cache")
    print("NASA POWER: [MISSING] no downloaded local data")
    print("Nepal census: [MISSING] no verified local data")


if __name__ == "__main__":
    main()
