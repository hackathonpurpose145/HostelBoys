"""Projected 500 m polygon grid and spatial aggregation helpers."""

import math
from pathlib import Path

import geopandas as gpd
import pandas as pd
from shapely.geometry import box

PROJECTED_CRS = "EPSG:32645"


def haversine_m(lat1, lon1, lat2, lon2):
    radius = 6371000.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * radius * math.asin(math.sqrt(a))


def build_polygon_grid(boundary, grid_size_m=500, projected_crs=PROJECTED_CRS):
    if boundary is None or boundary.empty:
        raise ValueError("Study boundary is empty")
    projected = boundary.to_crs(projected_crs)
    projected = projected[projected.geometry.notna() & ~projected.geometry.is_empty]
    if projected.empty:
        raise ValueError("Study boundary has no valid polygons")

    union = projected.geometry.union_all()
    minx, miny, maxx, maxy = union.bounds
    cells = []
    row_index = 0
    y = miny
    while y < maxy:
        col_index = 0
        x = minx
        while x < maxx:
            polygon = box(x, y, min(x + grid_size_m, maxx), min(y + grid_size_m, maxy))
            if polygon.intersects(union):
                clipped = polygon.intersection(union)
                if not clipped.is_empty:
                    cells.append({
                        "grid_id": f"KV-{row_index:04d}-{col_index:04d}",
                        "geometry": clipped,
                        "grid_row": row_index,
                        "grid_col": col_index,
                        "area_m2": float(clipped.area),
                        "municipal_name": "",
                        "grid_size_m": grid_size_m,
                    })
            x += grid_size_m
            col_index += 1
        y += grid_size_m
        row_index += 1

    if not cells:
        raise ValueError("No grid cells intersected the study boundary")
    grid = gpd.GeoDataFrame(cells, crs=projected_crs)
    grid = grid.drop_duplicates("grid_id")
    projected_centroids = grid.geometry.centroid
    centroids = gpd.GeoSeries(projected_centroids, crs=projected_crs).to_crs("EPSG:4326")
    grid["centroid_lat"] = centroids.y
    grid["centroid_lon"] = centroids.x
    grid["lat"] = grid["centroid_lat"]
    grid["lon"] = grid["centroid_lon"]
    return grid


def save_planning_grid(grid, geojson_path=None, parquet_path=None):
    project_root = Path(__file__).resolve().parent.parent
    geojson_target = Path(geojson_path) if geojson_path else project_root / "data" / "processed" / "planning_grid.geojson"
    parquet_target = Path(parquet_path) if parquet_path else project_root / "data" / "processed" / "planning_grid.parquet"
    geojson_target.parent.mkdir(parents=True, exist_ok=True)
    grid.to_crs("EPSG:4326").to_file(geojson_target, driver="GeoJSON")
    try:
        grid.to_crs("EPSG:4326").to_parquet(parquet_target)
    except Exception:
        parquet_target = None
    return geojson_target, parquet_target


def load_planning_grid(path=None):
    project_root = Path(__file__).resolve().parent.parent
    source = Path(path) if path else project_root / "data" / "processed" / "planning_grid.geojson"
    if not source.exists():
        return None
    grid = gpd.read_file(source)
    if grid.empty:
        return None
    grid = grid.to_crs("EPSG:4326")
    if "lat" not in grid:
        grid["lat"] = grid.geometry.centroid.y
    if "lon" not in grid:
        grid["lon"] = grid.geometry.centroid.x
    if "grid_id" not in grid or grid["grid_id"].duplicated().any():
        raise ValueError("Planning grid has missing or duplicate grid IDs")
    return grid


def nearest_grid(df, lat, lon, limit=5):
    frame = df.copy()
    frame["distance_m"] = frame.apply(
        lambda row: haversine_m(lat, lon, row["lat"], row["lon"]), axis=1
    )
    return frame.sort_values("distance_m").head(limit)


def summarize_grid(df):
    numeric = df.select_dtypes(include="number")
    return numeric.mean(numeric_only=True).to_dict()
