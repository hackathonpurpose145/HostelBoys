"""WorldPop Nepal gridded population data source client."""

import os
import time
from pathlib import Path

import requests

BASE_URL = "https://api.worldpop.org/v3"
OFFICIAL_RASTER_URL = (
    "https://data.worldpop.org/GIS/Population/Global_2000_2020_1km/2020/NPL/"
    "npl_ppp_2020_1km_Aggregated.tif"
)


def _retry_get(url, params=None, timeout=120, retries=3):
    for attempt in range(retries):
        try:
            headers = {}
            api_key = os.getenv("WORLDPOP_API_KEY")
            if api_key:
                headers["X-API-Key"] = api_key
            response = requests.get(url, params=params, headers=headers, timeout=timeout)
            if response.status_code in (429, 503, 504) and attempt + 1 < retries:
                time.sleep(2 ** attempt)
                continue
            response.raise_for_status()
            return response
        except requests.RequestException:
            if attempt + 1 == retries:
                raise
            time.sleep(2 ** attempt)
    raise RuntimeError("WorldPop request failed")


def download_raster(boundary_geojson, output_path, year=2025, resolution="100m", layer="population", age_range=None, sex="both"):
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "geojson": boundary_geojson,
        "year": year,
        "resolution": resolution,
        "layer": layer,
    }
    if layer == "agesex":
        payload.update({"age_range": age_range or [0, 14], "sex": sex, "bands": "sum"})

    try:
        headers = {"Content-Type": "application/json"}
        api_key = os.getenv("WORLDPOP_API_KEY")
        if api_key:
            headers["X-API-Key"] = api_key
        response = requests.post(f"{BASE_URL}/raster", json=payload, headers=headers, timeout=180)
        response.raise_for_status()
        if not response.content.startswith(b"II") and not response.content.startswith(b"MM"):
            raise RuntimeError("WorldPop response is not a TIFF file")
        output.write_bytes(response.content)
        return {"valid": True, "path": str(output), "bytes": len(response.content),
                "data_year": year, "resolution": resolution, "layer": layer}
    except requests.RequestException as exc:
        raise RuntimeError(f"WorldPop raster download failed: {exc}") from exc


def catalog_metadata():
    return {
        "dataset": "WorldPop Global 2000-2020, Nepal 2020 1 km aggregated population",
        "source_organization": "WorldPop / University of Southampton",
        "endpoint": OFFICIAL_RASTER_URL,
        "api_endpoint": f"{BASE_URL}/raster",
        "data_year": 2020,
        "spatial_resolution": "1 km",
        "resolution_type": "aggregated",
        "population_type": "population count",
        "license": "CC BY 4.0",
        "citation": "WorldPop (www.worldpop.org), University of Southampton.",
    }
