"""Build the planning grid and aggregate available local datasets."""

from pathlib import Path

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


def process_all():
    boundary = load_boundary()
    grid = build_polygon_grid(boundary, grid_size_m=500)
    manifest = load_manifest()

    population = RAW / "worldpop" / "worldpop_population_2025_100m.tif"
    children = RAW / "worldpop" / "worldpop_children_0_14_2025_100m.tif"
    elderly = RAW / "worldpop" / "worldpop_elderly_65_plus_2025_100m.tif"
    if population.exists():
        grid = process_population(grid, population,
                                  children if children.exists() else None,
                                  elderly if elderly.exists() else None)
        manifest["datasets"]["worldpop"] = {"status": "available", "validated": True,
                                             "output_filename": str(population)}
    else:
        manifest["datasets"]["worldpop"] = {"status": "missing", "validated": False}

    lst_candidates = list((RAW / "landsat").glob("*.tif"))
    if lst_candidates:
        grid = process_landsat(grid, lst_candidates[0])
        manifest["datasets"]["landsat"] = {"status": "available", "validated": True,
                                           "output_filename": str(lst_candidates[0])}
    else:
        manifest["datasets"]["landsat"] = {"status": "missing", "validated": False}

    ndvi_candidates = list((RAW / "sentinel2").glob("*.tif"))
    if ndvi_candidates:
        grid = process_ndvi(grid, ndvi_candidates[0])
        manifest["datasets"]["sentinel2"] = {"status": "available", "validated": True,
                                               "output_filename": str(ndvi_candidates[0])}
    else:
        manifest["datasets"]["sentinel2"] = {"status": "missing", "validated": False}

    worldcover_candidates = list((RAW / "worldcover").glob("*.tif"))
    if worldcover_candidates:
        grid = process_worldcover(grid, worldcover_candidates[0])
        manifest["datasets"]["worldcover"] = {"status": "available", "validated": True,
                                                "output_filename": str(worldcover_candidates[0])}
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

    geojson_path, parquet_path = save_planning_grid(grid)
    manifest["study_area"] = {
        "status": "verified" if bool(boundary.iloc[0].get("verified_boundary", False)) else "fallback_bounds",
        "boundary_file": str(BASE / "data" / "raw" / "boundaries" / "kathmandu_valley.geojson"),
    }
    manifest["processing"] = {"status": "completed", "planning_grid": str(geojson_path)}
    save_manifest(manifest)

    print(f"Processed {len(grid)} planning cells")
    print(f"Planning grid: {geojson_path}")
    return grid, manifest


def main():
    process_all()


if __name__ == "__main__":
    main()
