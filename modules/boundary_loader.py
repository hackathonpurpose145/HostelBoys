"""Download and validate a genuine Kathmandu Valley boundary."""

import json
from pathlib import Path

import geopandas as gpd
import requests

BOUNDARY_PATH = Path(__file__).resolve().parent.parent / "data" / "raw" / "boundaries" / "kathmandu_valley.geojson"
SOURCE_URL = "https://nominatim.openstreetmap.org/search"
SOURCE_LICENSE = "ODbL 1.0"
BOUNDS = {"min_lon": 85.05, "max_lon": 85.55, "min_lat": 27.50, "max_lat": 27.95}


def validate_boundary(path_or_gdf):
    if isinstance(path_or_gdf, (str, Path)):
        source = Path(path_or_gdf)
        if not source.exists():
            raise FileNotFoundError(f"Boundary file does not exist: {source}")
        if source.stat().st_size == 0:
            raise ValueError("Boundary file is empty")
        try:
            boundary = gpd.read_file(source)
        except Exception as exc:
            raise ValueError(f"Boundary file is not valid GeoJSON: {exc}") from exc
    elif isinstance(path_or_gdf, gpd.GeoDataFrame):
        boundary = path_or_gdf.copy()
    else:
        raise TypeError("Boundary must be a file path or GeoDataFrame")

    if boundary.empty:
        raise ValueError("Boundary geometry is empty")
    if boundary.geometry.isna().any() or boundary.geometry.is_empty.any():
        raise ValueError("Boundary contains empty geometry")
    if not boundary.geometry.is_valid.all():
        raise ValueError("Boundary contains invalid geometry")
    if not all(geometry.geom_type in ("Polygon", "MultiPolygon") for geometry in boundary.geometry):
        raise ValueError("Boundary geometry must be Polygon or MultiPolygon")

    if boundary.crs is None:
        boundary = boundary.set_crs("EPSG:4326")
    else:
        boundary = boundary.to_crs("EPSG:4326")

    min_lon, min_lat, max_lon, max_lat = boundary.total_bounds
    if not (
        BOUNDS["min_lon"] <= min_lon <= max_lon <= BOUNDS["max_lon"]
        and BOUNDS["min_lat"] <= min_lat <= max_lat <= BOUNDS["max_lat"]
    ):
        raise ValueError(
            f"Boundary bounds are not plausible for Kathmandu Valley: "
            f"{min_lon:.5f},{min_lat:.5f},{max_lon:.5f},{max_lat:.5f}"
        )

    centroid = boundary.geometry.union_all().centroid
    if not (85.20 <= centroid.x <= 85.45 and 27.60 <= centroid.y <= 27.80):
        raise ValueError(f"Boundary centroid is outside Kathmandu Valley: {centroid.x:.5f},{centroid.y:.5f}")

    boundary["name"] = "Kathmandu Valley"
    boundary["verified_boundary"] = True
    boundary["boundary_source"] = SOURCE_URL
    boundary["boundary_license"] = SOURCE_LICENSE
    return boundary


def load_boundary(path=None):
    source = Path(path) if path else BOUNDARY_PATH
    if not source.exists():
        raise FileNotFoundError(
            f"Verified Kathmandu Valley boundary is missing: {source}. "
            "Run: python -m scripts.download_boundary"
        )
    return validate_boundary(source)


def download_osm_boundary(output_path=None, force=False):
    """Download a repeatable Nominatim/OpenStreetMap boundary when needed."""
    target = Path(output_path) if output_path else BOUNDARY_PATH

    if target.exists() and not force:
        try:
            return validate_boundary(target)
        except (FileNotFoundError, ValueError, TypeError):
            pass

    params = {
        "q": "Kathmandu Valley, Nepal",
        "format": "geojson",
        "polygon_geojson": "1",
        "limit": "5",
        "addressdetails": "1",
        "accept-language": "en",
    }
    headers = {"User-Agent": "GreenShieldAI/1.0 (Kathmandu Valley GIS boundary validation)"}

    try:
        response = requests.get(SOURCE_URL, params=params, headers=headers, timeout=30)
        response.raise_for_status()
        payload = response.json()
    except (requests.RequestException, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Kathmandu Valley boundary download failed: {exc}") from exc

    features = payload.get("features", []) if isinstance(payload, dict) else []
    candidates = []
    for feature in features:
        properties = feature.get("properties", {})
        name = str(properties.get("name", properties.get("display_name", ""))).lower()
        osm_type = str(properties.get("osm_type", "")).lower()
        if "kathmandu valley" in name and (osm_type == "relation" or osm_type == ""):
            candidates.append(feature)

    if not candidates:
        raise RuntimeError("Nominatim did not return a relation polygon named Kathmandu Valley")

    boundary = gpd.GeoDataFrame.from_features(candidates, crs="EPSG:4326")
    boundary = validate_boundary(boundary)

    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(target.suffix + ".tmp")
    boundary.to_crs("EPSG:4326").to_file(temporary, driver="GeoJSON")
    validate_boundary(temporary)
    temporary.replace(target)

    return load_boundary(target)
