"""Aggregate cached OSM green spaces, buildings, roads, and facilities."""

from pathlib import Path

import geopandas as gpd


def _read(path):
    source = Path(path)
    if not source.exists():
        return None
    try:
        return gpd.read_file(source).to_crs("EPSG:4326")
    except Exception:
        return None


def process_osm(grid, osm_dir=None):
    base = Path(osm_dir) if osm_dir else Path(__file__).resolve().parent.parent / "data" / "raw" / "osm"
    green = _read(base / "green_spaces.geojson")
    grass = _read(base / "grass_spaces.geojson")
    buildings = _read(base / "buildings.geojson")
    facilities = _read(base / "facilities.geojson")

    grid = grid.copy()
    grid = grid.to_crs("EPSG:4326")
    candidate_area = []
    candidate_count = []
    building_density = []
    facility_count = []

    for geometry in grid.geometry:
        if green is not None:
            green_mask = green.geometry.intersects(geometry)
            green_parts = green[green_mask].geometry.intersection(geometry)
            green_area = float(green_parts.to_crs("EPSG:32645").area.sum())
        else:
            green_area = 0.0
        if grass is not None:
            grass_mask = grass.geometry.intersects(geometry)
            grass_parts = grass[grass_mask].geometry.intersection(geometry)
            grass_area = float(grass_parts.to_crs("EPSG:32645").area.sum())
        else:
            grass_area = 0.0

        candidate_area_m2 = green_area + grass_area
        candidate_area.append(candidate_area_m2)
        candidate_count.append(int(candidate_area_m2 > 100.0))

        if buildings is not None:
            building_density.append(int(buildings.geometry.intersects(geometry).sum()))
        else:
            building_density.append(0)
        if facilities is not None:
            facility_count.append(int(facilities.geometry.intersects(geometry).sum()))
        else:
            facility_count.append(0)

    grid["candidate_area_m2"] = candidate_area
    grid["candidate_count"] = candidate_count
    grid["building_density"] = building_density
    grid["facility_count"] = facility_count

    maximum_area = grid["candidate_area_m2"].max() if len(grid) else 0.0
    grid["planting_feasibility"] = grid["candidate_area_m2"].apply(
        lambda value: 1.0 if maximum_area <= 0 else min(1.0, value / maximum_area)
    )
    grid["is_candidate"] = grid["candidate_count"] > 0
    grid["provisional_planting_sites"] = grid["candidate_count"]
    return grid
