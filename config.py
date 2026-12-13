"""Application configuration for GreenShield AI."""

CENTER_LAT = 27.7172
CENTER_LON = 85.3240
GRID_SIZE_M = 500
FALLBACK_GRID_SIZE_M = 250
DEMO_LABEL = "DEMO DATA - SYNTHETIC KATHMANDU VALLEY"

PRIORITY_WEIGHTS = {
    "heat_exposure": 0.30,
    "population_exposure": 0.25,
    "green_deficit": 0.20,
    "built_density": 0.15,
    "vulnerability": 0.10,
}

COLORS = {
    "low": "#2A9D8F",
    "medium": "#E9C46A",
    "high": "#F4A261",
    "critical": "#E76F51",
}

MAP_BOUNDS = {
    "min_lat": 27.62,
    "max_lat": 27.82,
    "min_lon": 85.22,
    "max_lon": 85.42,
}
