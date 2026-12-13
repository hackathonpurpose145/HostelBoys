"""NASA POWER daily weather source client."""

import json
import time
from pathlib import Path

import requests

BASE_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"


def download_point(output_path, latitude=27.7172, longitude=85.3240,
                  start="20240101", end="20241231",
                  parameters="T2M_MAX,T2M_MIN,ALLSKY_SFC_SW_DWN"):
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    params = {
        "community": "SB",
        "parameters": parameters,
        "latitude": latitude,
        "longitude": longitude,
        "start": start,
        "end": end,
        "format": "JSON",
        "time-standard": "UTC",
    }
    for attempt in range(3):
        try:
            response = requests.get(BASE_URL, params=params, timeout=120)
            response.raise_for_status()
            payload = response.json()
            if "properties" not in payload:
                raise RuntimeError("NASA POWER response did not contain properties")
            target.write_text(json.dumps(payload, indent=2), encoding="utf-8")
            return {"valid": True, "path": str(target), "bytes": target.stat().st_size,
                    "latitude": latitude, "longitude": longitude,
                    "start": start, "end": end}
        except (requests.RequestException, json.JSONDecodeError, RuntimeError):
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def metadata():
    return {
        "dataset": "NASA POWER Daily Weather",
        "source_organization": "NASA POWER",
        "endpoint": BASE_URL,
        "spatial_resolution": "Coarse regional grid",
        "parameters": ["T2M_MAX", "T2M_MIN", "ALLSKY_SFC_SW_DWN"],
        "limitations": "Regional context only; not a street-level temperature map.",
    }
