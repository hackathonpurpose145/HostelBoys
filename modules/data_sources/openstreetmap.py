"""OSMnx-based OpenStreetMap download and caching client."""

from pathlib import Path


def download_features(place="Kathmandu Valley, Nepal", cache_dir=None):
    try:
        import osmnx as ox
    except ImportError as exc:
        raise RuntimeError("OSMnx is not installed") from exc

    target = Path(cache_dir) if cache_dir else Path(__file__).resolve().parents[2] / "data" / "raw" / "osm"
    target.mkdir(parents=True, exist_ok=True)
    ox.settings.use_cache = True
    ox.settings.cache_folder = str(target)

    boundary = ox.geocode_to_gdf(place).to_crs("EPSG:4326")
    polygon = boundary.geometry.union_all()

    parks = ox.features_from_polygon(polygon, {"leisure": ["park", "garden"]})
    grass = ox.features_from_polygon(polygon, {"landuse": "grass"})
    buildings = ox.features_from_polygon(polygon, {"building": True})
    roads = ox.graph_from_polygon(polygon, network_type="all")
    facilities = ox.features_from_polygon(polygon, {"amenity": ["school", "hospital", "clinic", "bus_station"],
                                                    "public_transport": ["stop_position", "platform"]})

    boundary.to_file(target / "boundary.geojson", driver="GeoJSON")
    parks.to_file(target / "green_spaces.geojson", driver="GeoJSON")
    grass.to_file(target / "grass_spaces.geojson", driver="GeoJSON")
    buildings.to_file(target / "buildings.geojson", driver="GeoJSON")
    facilities.to_file(target / "facilities.geojson", driver="GeoJSON")
    ox.save_graph_geopackage(roads, filepath=str(target / "road_network.gpkg"))

    return {
        "valid": True,
        "boundary": str(target / "boundary.geojson"),
        "green_spaces": str(target / "green_spaces.geojson"),
        "grass_spaces": str(target / "grass_spaces.geojson"),
        "buildings": str(target / "buildings.geojson"),
        "facilities": str(target / "facilities.geojson"),
        "roads": str(target / "road_network.gpkg"),
    }


def metadata():
    return {
        "dataset": "OpenStreetMap Kathmandu Valley",
        "source_organization": "OpenStreetMap contributors",
        "endpoint": "https://www.openstreetmap.org",
        "license": "ODbL",
        "limitations": "Unverified; permissions and suitability must be checked in the field.",
    }
