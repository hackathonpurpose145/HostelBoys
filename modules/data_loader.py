"""Load the bundled synthetic grid and provide a resilient fallback."""

import json
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
DEMO_PATH = BASE / "data" / "demo" / "demo_grid.geojson"


def load_demo_data(path=None):
    source = Path(path) if path else DEMO_PATH
    if source.exists():
        with source.open("r", encoding="utf-8") as handle:
            geojson = json.load(handle)
        rows = []
        for feature in geojson.get("features", []):
            row = dict(feature.get("properties", {}))
            coordinates = feature.get("geometry", {}).get("coordinates", [])
            if feature.get("geometry", {}).get("type") == "Point":
                row["lon"], row["lat"] = coordinates[0], coordinates[1]
            elif feature.get("geometry", {}).get("type") == "Polygon" and coordinates:
                ring = coordinates[0]
                row["lon"] = sum(point[0] for point in ring) / len(ring)
                row["lat"] = sum(point[1] for point in ring) / len(ring)
            rows.append(row)
        if rows:
            return pd.DataFrame(rows)

    return pd.DataFrame([
        {"grid_id": "DEMO-FALLBACK-01", "demo_name": "Synthetic Valley Sample A",
         "lat": 27.7172, "lon": 85.3240, "heat_exposure": 0.72,
         "population_exposure": 0.68, "green_deficit": 0.74,
         "built_density": 0.65, "vulnerability": 0.69,
         "canopy_pct": 12.0, "shade_pct": 18.0, "evaporative_pct": 8.0,
         "grid_size_m": 500, "is_candidate": True, "cost": 95.0,
         "estimated_benefit": 0.78},
    ])
