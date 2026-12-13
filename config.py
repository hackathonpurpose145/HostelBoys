"""Application configuration for GreenShield AI."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data"
PROCESSED_DIR = DATA_DIR / "processed"
RAW_DIR = DATA_DIR / "raw"
METADATA_DIR = DATA_DIR / "metadata"

CENTER_LAT = 27.7172
CENTER_LON = 85.3240
GRID_SIZE_M = 500
FALLBACK_GRID_SIZE_M = 250
ANALYSIS_CRS = "EPSG:32645"
EXCHANGE_CRS = "EPSG:4326"
WORLDPOP_YEAR = 2020
WORLDPOP_RESOLUTION_M = 1000
WARM_SEASON = {"start_month": 3, "start_day": 1, "end_month": 5, "end_day": 31}

DEMO_LABEL = "DEMO DATA - SYNTHETIC KATHMANDU VALLEY"
REAL_LABEL = "REAL DATA - VERIFIED PIPELINE OUTPUT"
PARTIAL_LABEL = "PARTIAL DATA - INCOMPLETE SOURCE COVERAGE"

PRIORITY_WEIGHTS = {
    "heat_exposure": 0.35,
    "vulnerability": 0.25,
    "population_exposure": 0.20,
    "green_deficit": 0.20,
}

VULNERABILITY_WEIGHTS = {
    "elderly_share": 0.50,
    "children_share": 0.50,
}

COLORS = {
    "low": "#2A9D8F",
    "medium": "#E9C46A",
    "high": "#F4A261",
    "critical": "#E76F51",
}

MAP_PROVIDERS = {
    "CARTO Positron": "carto_positron",
    "CARTO Voyager": "carto_voyager",
    "CARTO Dark Matter": "carto_dark",
    "MapTiler Streets": "maptiler_streets",
    "MapTiler Satellite": "maptiler_satellite",
}

MAP_BOUNDS = {
    "min_lat": 27.62,
    "max_lat": 27.82,
    "min_lon": 85.22,
    "max_lon": 85.42,
}
