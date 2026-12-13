"""Load or acquire a Kathmandu Valley study boundary."""

from pathlib import Path

import geopandas as gpd
from shapely.geometry import box

BOUNDARY_PATH = Path(__file__).resolve().parent.parent / "data" / "raw" / "boundaries" / "kathmandu_valley.geojson"


def fallback_valley_bounds():
    """Clearly marked bounding extent, not an administrative boundary."""
    return gpd.GeoDataFrame(
        {"name": ["Kathmandu Valley bounding extent (not administrative)"],
         "verified_boundary": [False]},
        geometry=[box(85.22, 27.62, 85.42, 27.82)],
        crs="EPSG:4326",
    )


def load_boundary(path=None):
    source = Path(path) if path else BOUNDARY_PATH
    if not source.exists():
        return fallback_valley_bounds()
    boundary = gpd.read_file(source)
    if boundary.empty:
        return fallback_valley_bounds()
    boundary = boundary.to_crs("EPSG:4326")
    boundary = boundary[boundary.geometry.notna() & ~boundary.geometry.is_empty]
    if boundary.empty:
        return fallback_valley_bounds()
    boundary["verified_boundary"] = bool(boundary.attrs.get("verified_boundary", True))
    return boundary


def download_osm_boundary(output_path=None):
    """Acquire an administrative boundary through Nominatim/OSMnx when network access exists."""
    try:
        import osmnx as ox
        gdf = ox.geocode_to_gdf("Kathmandu Valley, Nepal")
        gdf = gdf.to_crs("EPSG:4326")
        gdf = gdf[["geometry"]].copy()
        gdf["name"] = "Kathmandu Valley"
        gdf["verified_boundary"] = True
        target = Path(output_path) if output_path else BOUNDARY_PATH
        target.parent.mkdir(parents=True, exist_ok=True)
        gdf.to_file(target, driver="GeoJSON")
        return gdf
    except Exception as exc:
        raise RuntimeError(f"OSM boundary download failed: {exc}") from exc
