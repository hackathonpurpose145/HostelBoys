"""Export a cloud-masked Sentinel-2 median NDVI raster to Google Drive and cache it locally."""

import argparse
import hashlib
import json
import os
import time
from datetime import date
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from pyproj import CRS

from modules.boundary_loader import BOUNDARY_PATH, load_boundary
from modules.data_manifest import load_manifest, save_manifest

COLLECTION_ID = "COPERNICUS/S2_SR_HARMONIZED"
SOURCE_URL = "https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED"
SOURCE_LICENSE = "Sentinel data terms / ESA"
OUTPUT_PATH = Path(__file__).resolve().parent.parent / "data" / "raw" / "sentinel2" / "sentinel2_ndvi_median.tif"
METADATA_PATH = OUTPUT_PATH.with_suffix(".metadata.json")
PROJECTED_CRS = "EPSG:32645"


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_ndvi(path, boundary):
    with rasterio.open(path) as dataset:
        if dataset.crs is None:
            raise ValueError("NDVI raster has no CRS")
        if dataset.count < 1:
            raise ValueError("NDVI raster has no bands")
        if dataset.width < 1 or dataset.height < 1:
            raise ValueError("NDVI raster is empty")

        projected_boundary = boundary.to_crs(dataset.crs)
        bounds = dataset.bounds
        overlap = (
            bounds.left < projected_boundary.total_bounds[2]
            and bounds.right > projected_boundary.total_bounds[0]
            and bounds.bottom < projected_boundary.total_bounds[3]
            and bounds.top > projected_boundary.total_bounds[1]
        )
        if not overlap:
            raise ValueError("NDVI raster does not overlap Kathmandu Valley")

        data = dataset.read(1, masked=True)
        valid = data.compressed()
        valid = valid[np.isfinite(valid)]
        if valid.size == 0:
            raise ValueError("NDVI raster contains no valid values")
        if valid.min() < -1.0001 or valid.max() > 1.0001:
            raise ValueError("NDVI raster contains values outside [-1, 1]")

        return {
            "valid": True,
            "crs": dataset.crs.to_string(),
            "resolution": [float(abs(dataset.transform.a)), float(abs(dataset.transform.e))],
            "bounds": [float(value) for value in dataset.bounds],
            "width": dataset.width,
            "height": dataset.height,
            "nodata": dataset.nodata,
            "valid_count": int(valid.size),
            "valid_min": float(valid.min()),
            "valid_max": float(valid.max()),
        }


def wait_for_drive_file(folder, filename, timeout=7200):
    """Wait for an Earth Engine Drive export and return the local downloaded path."""
    try:
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build
    except ImportError as exc:
        raise RuntimeError("Google API packages are missing. Install google-api-python-client and google-auth-oauthlib.") from exc

    home = Path.home() / ".config" / "earthengine" / "credentials"
    if not home.exists():
        raise RuntimeError(
            'Earth Engine credentials were not found. Authenticate first with:\n'
            '& ".\\.venv\\Scripts\\python.exe" -c "import ee; ee.Authenticate()"'
        )

    try:
        from google.oauth2.credentials import Credentials
        with home.open("r", encoding="utf-8") as handle:
            credential_data = json.load(handle)
        credentials = Credentials(
            token=None,
            refresh_token=credential_data.get("refresh_token"),
            token_uri=credential_data.get("token_uri", "https://oauth2.googleapis.com/token"),
            client_id=credential_data.get("client_id"),
            client_secret=credential_data.get("client_secret"),
            scopes=credential_data.get("scopes"),
        )
        if not credentials.refresh_token:
            raise RuntimeError("Earth Engine credentials do not contain a refresh token")
    except Exception as exc:
        raise RuntimeError(f"Could not load Earth Engine/Google credentials: {exc}") from exc

    if credentials.expired:
        from google.auth.transport.requests import Request
        credentials.refresh(Request())

    service = build("drive", "v3", credentials=credentials)
    folder_result = service.files().list(
        q=f"name='{folder}' and mimeType='application/vnd.google-apps.folder' and trashed=false",
        fields="files(id,name)",
    ).execute().get("files", [])
    if not folder_result:
        raise RuntimeError(f"Google Drive folder '{folder}' was not found")
    folder_id = folder_result[0]["id"]
    query = f"name='{filename}' and '{folder_id}' in parents and trashed=false"
    deadline = time.time() + timeout

    while time.time() < deadline:
        files = service.files().list(q=query, fields="files(id,name,modifiedTime)", orderBy="modifiedTime desc").execute().get("files", [])
        if files:
            file_id = files[0]["id"]
            request = service.files().get_media(fileId=file_id)
            OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
            tmp = OUTPUT_PATH.with_suffix(".download.tif")
            with tmp.open("wb") as handle:
                from googleapiclient.http import MediaIoBaseDownload
                downloader = MediaIoBaseDownload(handle, request, chunksize=1024 * 1024)
                done = False
                while not done:
                    _, done = downloader.next_chunk()
            tmp.replace(OUTPUT_PATH)
            return OUTPUT_PATH
        time.sleep(30)

    raise TimeoutError("Timed out waiting for the Google Drive Sentinel-2 export")


def main():
    parser = argparse.ArgumentParser(description="Export Sentinel-2 median NDVI from Google Earth Engine")
    parser.add_argument("--project", default=os.getenv("EARTH_ENGINE_PROJECT"))
    parser.add_argument("--start", default="2024-03-01")
    parser.add_argument("--end", default="2026-05-31")
    parser.add_argument("--cloud-max", type=int, default=20)
    parser.add_argument("--folder", default="GreenShieldAI")
    parser.add_argument("--timeout", type=int, default=7200)
    parser.add_argument("--authenticate", action="store_true", help="Start Earth Engine authentication")
    args = parser.parse_args()

    if args.authenticate:
        import ee
        ee.Authenticate()

    if not args.project:
        raise SystemExit(
            "EARTH_ENGINE_PROJECT is not set. Setup:\n"
            "1. Configure a Google Cloud project and register it for Earth Engine.\n"
            '2. Authenticate: & ".\\.venv\\Scripts\\python.exe" -c "import ee; ee.Authenticate()"\n'
            "3. Set: $env:EARTH_ENGINE_PROJECT=\"your-project-id\"\n"
            "4. Run this command again."
        )

    try:
        import ee
    except ImportError:
        raise SystemExit("earthengine-api is not installed. Run: python -m pip install earthengine-api")

    try:
        ee.Initialize(project=args.project)
    except Exception as exc:
        raise SystemExit(f"Earth Engine initialization failed: {exc}")

    boundary = load_boundary()
    if not bool(boundary.iloc[0].get("verified_boundary", False)):
        raise SystemExit("A verified Kathmandu Valley boundary is required")

    geometry = ee.Geometry(boundary.geometry.union_all().__geo_interface__)
    collection = (
        ee.ImageCollection(COLLECTION_ID)
        .filterBounds(geometry)
        .filterDate(args.start, args.end)
        .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", args.cloud_max))
    )

    image_count = int(collection.size().getInfo())
    if image_count < 1:
        raise SystemExit("No Sentinel-2 images were found for the configured boundary and date range")

    from modules.data_sources.sentinel2 import build_ndvi_composite, export_to_drive

    export_image = build_ndvi_composite(
        ee,
        geometry,
        start=args.start,
        end=args.end,
        cloud_max=args.cloud_max,
    )

    description = "greenshield_sentinel2_ndvi"
    filename = "greenshield_sentinel2_ndvi"

    task_result = export_to_drive(
        export_image,
        geometry,
        description=description,
        folder=args.folder,
        scale=10,
        crs=PROJECTED_CRS,
    )
    task_id = task_result["task_id"]

    print(f"Earth Engine task started: {task_id}")
    print(f"Waiting for Drive file: {args.folder}/{filename}.tif")

    wait_for_drive_file(args.folder, f"{filename}.tif", timeout=args.timeout)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    validation = validate_ndvi(OUTPUT_PATH, boundary)
    metadata = {
        "source": "Google Earth Engine / Copernicus Sentinel-2",
        "collection_id": COLLECTION_ID,
        "source_url": SOURCE_URL,
        "license": SOURCE_LICENSE,
        "acquisition_start": args.start,
        "acquisition_end": args.end,
        "contributing_images": image_count,
        "resolution_m": 10,
        "crs": validation["crs"],
        "download_date": date.today().isoformat(),
        "file_size_bytes": OUTPUT_PATH.stat().st_size,
        "sha256": sha256(OUTPUT_PATH),
        "validation_status": "valid",
        "nodata": validation["nodata"],
        "valid_ndvi_range": [validation["valid_min"], validation["valid_max"]],
    }
    METADATA_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    manifest = load_manifest()
    manifest.setdefault("datasets", {})["sentinel2"] = {
        "status": "available",
        "validated": True,
        "dataset": "Sentinel-2 Level-2A Harmonized median NDVI",
        "collection_id": COLLECTION_ID,
        "source_url": SOURCE_URL,
        "license": SOURCE_LICENSE,
        "acquisition_start": args.start,
        "acquisition_end": args.end,
        "contributing_images": image_count,
        "resolution_m": 10,
        "crs": validation["crs"],
        "download_date": date.today().isoformat(),
        "file": str(OUTPUT_PATH),
        "metadata_file": str(METADATA_PATH),
        "file_size_bytes": OUTPUT_PATH.stat().st_size,
        "sha256": sha256(OUTPUT_PATH),
        "validation_status": "valid",
    }
    manifest.setdefault("processing", {})["planning_grid"] = manifest.get("processing", {}).get("planning_grid")
    save_manifest(manifest)

    print(f"Verified raster: {OUTPUT_PATH}")
    print(f"CRS: {validation['crs']}")
    print(f"Resolution: {validation['resolution']} m/pixel")
    print(f"Contributing images: {image_count}")
    print(f"Valid NDVI range: {validation['valid_min']:.6f} to {validation['valid_max']:.6f}")
    print(f"SHA-256: {sha256(OUTPUT_PATH)}")


if __name__ == "__main__":
    main()
