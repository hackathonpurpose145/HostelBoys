"""Build the planning grid and aggregate available local datasets."""

import hashlib
from pathlib import Path

import rasterio
from pyproj import CRS

from modules.boundary_loader import load_boundary
from modules.spatial_processor import build_polygon_grid, save_planning_grid
from modules.population_processor import process_population
from modules.temperature_processor import process_landsat
from modules.vegetation_processor import process_ndvi
from modules.landcover_processor import process_worldcover
from modules.osm_processor import process_osm
from modules.data_manifest import load_manifest, save_manifest

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
PROCESSED = BASE / "data" / "processed"

REQUIRED_REAL_DATASETS = ("worldpop", "worldcover", "landsat", "sentinel2")


def _sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _validate_raster(path, boundary, expected_classes=None):
    source = Path(path)
    if not source.exists():
        return False
    try:
        with rasterio.open(source) as dataset:
            if dataset.crs is None or dataset.width < 1 or dataset.height < 1:
                return False
            if not dataset.crs:
                return False
            raster_bounds = dataset.bounds
            projected_boundary = boundary.to_crs(dataset.crs)
            if not (
                raster_bounds.left < projected_boundary.total_bounds[2]
                and raster_bounds.right > projected_boundary.total_bounds[0]
                and raster_bounds.bottom < projected_boundary.total_bounds[3]
                and raster_bounds.top > projected_boundary.total_bounds[1]
            ):
                return False
            if expected_classes:
                classes = set(__import__("numpy").unique(dataset.read(1)).tolist())
                if not classes.intersection(expected_classes):
                    return False
            return True
    except (rasterio.errors.RasterioError, ValueError, OSError):
        return False


def process_all():
    boundary = load_boundary()
    grid = build_polygon_grid(boundary, grid_size_m=500)
    manifest = load_manifest()

    population = RAW / "worldpop" / "worldpop_population_nepal_2020_1km.tif"
    if _validate_raster(population, boundary):
        grid = process_population(grid, population)
        manifest["datasets"]["worldpop"] = {"status": "available", "validated": True,
                                             "output_filename": str(population),
                                             "sha256": _sha256(population)}
    else:
        manifest["datasets"]["worldpop"] = {"status": "missing", "validated": False}

    lst_candidates = list((RAW / "landsat").glob("*.tif"))
    if lst_candidates and _validate_raster(lst_candidates[0], boundary):
        grid = process_landsat(grid, lst_candidates[0])
        manifest["datasets"]["landsat"] = {"status": "available", "validated": True,
                                           "output_filename": str(lst_candidates[0]),
                                           "sha256": _sha256(lst_candidates[0])}
    else:
        manifest["datasets"]["landsat"] = {"status": "missing", "validated": False}

    ndvi_candidates = list((RAW / "sentinel2").glob("*.tif"))
    if ndvi_candidates and _validate_raster(ndvi_candidates[0], boundary):
        grid = process_ndvi(grid, ndvi_candidates[0])
        manifest["datasets"]["sentinel2"] = {"status": "available", "validated": True,
                                               "output_filename": str(ndvi_candidates[0]),
                                               "sha256": _sha256(ndvi_candidates[0])}
    else:
        manifest["datasets"]["sentinel2"] = {"status": "missing", "validated": False}

    preferred_worldcover = RAW / "worldcover" / "worldcover_2021_v200_kathmandu_10m.tif"
    worldcover_candidates = [preferred_worldcover] if preferred_worldcover.exists() else []
    if worldcover_candidates:
        worldcover = worldcover_candidates[0]
        if _validate_raster(worldcover, boundary, expected_classes={10, 20, 30, 40, 50, 60, 80}):
            grid = process_worldcover(grid, worldcover)
            manifest["datasets"]["worldcover"] = {"status": "available", "validated": True,
                                                    "output_filename": str(worldcover),
                                                    "sha256": _sha256(worldcover)}
        else:
            manifest["datasets"]["worldcover"] = {"status": "invalid", "validated": False}
    else:
        manifest["datasets"]["worldcover"] = {"status": "missing", "validated": False}

    if (RAW / "osm" / "green_spaces.geojson").exists():
        grid = process_osm(grid, RAW / "osm")
        manifest["datasets"]["osm"] = {"status": "available", "validated": True,
                                       "output_filename": str(RAW / "osm")}
    else:
        manifest["datasets"]["osm"] = {"status": "missing", "validated": False}

    if "green_deficit" not in grid and "tree_cover_pct" in grid:
        grid["green_deficit"] = 1.0 - grid["tree_cover_pct"].clip(0, 100) / 100.0

    validated_real = all(
        bool(manifest["datasets"].get(name, {}).get("validated", False))
        for name in REQUIRED_REAL_DATASETS
    )
    grid["data_mode"] = "REAL" if validated_real else "PARTIAL"

    geojson_path, parquet_path = save_planning_grid(grid)
    manifest["study_area"] = {
        "status": "verified" if bool(boundary.iloc[0].get("verified_boundary", False)) else "fallback_bounds",
        "boundary_file": str(BASE / "data" / "raw" / "boundaries" / "kathmandu_valley.geojson"),
    }
    manifest["processing"] = {
        "status": "completed",
        "data_mode": "REAL" if validated_real else "PARTIAL",
        "planning_grid": str(geojson_path),
    }
    save_manifest(manifest)

    print(f"Processed {len(grid)} planning cells")
    print(f"Planning grid: {geojson_path}")
    return grid, manifest


def main():
    process_all()


if __name__ == "__main__":
    main()
