"""Validated data loader for real, partial, and demo planning modes."""

import json
from pathlib import Path

import geopandas as gpd
import pandas as pd

from modules.data_manifest import load_manifest

from config import DEMO_LABEL

BASE = Path(__file__).resolve().parent.parent
DEMO_PATH = BASE / "data" / "demo" / "demo_grid.geojson"
PROCESSED_GRID = BASE / "data" / "processed" / "planning_grid.geojson"


def load_demo_data(path=None):
    source = Path(path) if path else DEMO_PATH
    if source.exists():
        frame = gpd.read_file(source)
        if not frame.empty:
            frame = frame.to_crs("EPSG:4326")
            projected_centroids = frame.to_crs("EPSG:32645").geometry.centroid.to_crs("EPSG:4326")
            frame["lat"] = projected_centroids.y
            frame["lon"] = projected_centroids.x
            if "children_share" not in frame:
                frame["children_share"] = 0.20
            if "elderly_share" not in frame:
                frame["elderly_share"] = 0.12
            frame["data_mode"] = "DEMO"
            frame.attrs["data_mode"] = "DEMO"
            frame.attrs["data_label"] = DEMO_LABEL
            return frame

    frame = gpd.GeoDataFrame([{
        "grid_id": "DEMO-FALLBACK-01",
        "demo_name": "Synthetic Valley Sample A",
        "lat": 27.7172,
        "lon": 85.3240,
        "heat_exposure": 0.72,
        "population_exposure": 0.68,
        "green_deficit": 0.74,
        "built_density": 0.65,
        "vulnerability": 0.69,
        "children_share": 0.20,
        "elderly_share": 0.12,
        "canopy_pct": 12.0,
        "tree_cover_pct": 12.0,
        "vegetation_coverage_pct": 35.0,
        "grid_size_m": 500,
        "is_candidate": True,
        "cost": 95.0,
        "estimated_benefit": 0.78,
    }], geometry=gpd.points_from_xy([85.3240], [27.7172]), crs="EPSG:4326")
    frame["data_mode"] = "DEMO"
    frame.attrs["data_mode"] = "DEMO"
    frame.attrs["data_label"] = DEMO_LABEL
    return frame


def _percentile_normalize(series):
    values = pd.to_numeric(series, errors="coerce")
    valid = values.dropna()
    if valid.empty:
        return pd.Series([0.0] * len(values), index=values.index)
    low, high = valid.quantile(0.05), valid.quantile(0.95)
    if high <= low:
        return pd.Series([0.5] * len(values), index=values.index)
    return ((values - low) / (high - low)).clip(0.0, 1.0)


def _prepare_real_grid(grid):
    grid = grid.copy()
    grid["data_mode"] = grid.get("data_mode", "REAL")

    if "population_density_km2" in grid:
        grid["population_exposure"] = _percentile_normalize(grid["population_density_km2"])
    elif "population_total" in grid:
        grid["population_exposure"] = _percentile_normalize(grid["population_total"])

    if "lst_median_c" in grid:
        grid["heat_exposure"] = _percentile_normalize(grid["lst_median_c"])

    if "ndvi_median" in grid:
        grid["ndvi_median"] = pd.to_numeric(grid["ndvi_median"], errors="coerce")

    if "tree_cover_pct" in grid:
        grid["green_deficit"] = (1.0 - pd.to_numeric(grid["tree_cover_pct"], errors="coerce").fillna(0.0).clip(0.0, 100.0) / 100.0)
    elif "vegetation_coverage_pct" in grid:
        grid["green_deficit"] = (1.0 - pd.to_numeric(grid["vegetation_coverage_pct"], errors="coerce").fillna(0.0).clip(0.0, 100.0) / 100.0)

    grid["children_share_available"] = "children_share" in grid or "children_0_14" in grid
    grid["elderly_share_available"] = "elderly_share" in grid or "elderly_65_plus" in grid

    grid["data_completeness"] = grid[[column for column in (
        "population_total", "children_0_14", "elderly_65_plus", "lst_median_c",
        "ndvi_median", "tree_cover_pct", "candidate_area_m2"
    ) if column in grid]].notna().mean(axis=1)
    grid["data_quality_score"] = grid["data_completeness"].clip(0.0, 1.0)
    return grid


def load_planning_data(mode="AUTO", processed_path=None):
    if mode == "DEMO":
        frame = load_demo_data()
        frame.attrs["data_mode"] = "DEMO"
        return frame

    source = Path(processed_path) if processed_path else PROCESSED_GRID
    if source.exists():
        try:
            grid = gpd.read_file(source)
            if not grid.empty:
                grid = grid.to_crs("EPSG:4326")
                grid = _prepare_real_grid(grid)
                manifest = load_manifest()
                manifest_real = manifest.get("processing", {}).get("data_mode") == "REAL"
                grid_real = grid["data_mode"].eq("REAL").all() if "data_mode" in grid else False
                selected_mode = "REAL" if mode != "DEMO" and manifest_real and grid_real else "PARTIAL"
                grid.attrs["data_mode"] = selected_mode
                grid.attrs["data_label"] = "REAL DATA - VERIFIED PIPELINE OUTPUT" if selected_mode == "REAL" else "PARTIAL DATA - INCOMPLETE SOURCE COVERAGE"
                return grid
        except (OSError, ValueError, json.JSONDecodeError):
            pass

    if mode == "REAL":
        grid = gpd.GeoDataFrame(columns=["grid_id", "geometry"], geometry="geometry", crs="EPSG:4326")
        grid.attrs["data_mode"] = "PARTIAL"
        grid.attrs["data_label"] = "PARTIAL DATA - PROCESSED GRID NOT AVAILABLE"
        return grid

    if mode == "PARTIAL":
        grid = gpd.GeoDataFrame(columns=["grid_id", "geometry"], geometry="geometry", crs="EPSG:4326")
        grid.attrs["data_mode"] = "PARTIAL"
        grid.attrs["data_label"] = "PARTIAL DATA - NO VERIFIED GRID LOADED"
        return grid

    frame = load_demo_data()
    frame.attrs["data_mode"] = "DEMO"
    return frame
