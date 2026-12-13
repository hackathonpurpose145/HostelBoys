"""Download and validate the Kathmandu Valley boundary from OpenStreetMap/Nominatim."""

import argparse
import hashlib
from datetime import date
from pathlib import Path
from urllib.parse import urlencode

from modules.boundary_loader import (
    BOUNDARY_PATH,
    SOURCE_LICENSE,
    SOURCE_URL,
    download_osm_boundary,
    load_boundary,
)
from modules.data_manifest import load_manifest, save_manifest


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def source_query_url():
    params = {
        "q": "Kathmandu Valley, Nepal",
        "format": "geojson",
        "polygon_geojson": "1",
        "limit": "5",
        "addressdetails": "1",
        "accept-language": "en",
    }
    return f"{SOURCE_URL}?{urlencode(params)}"


def main():
    parser = argparse.ArgumentParser(description="Download the verified Kathmandu Valley boundary")
    parser.add_argument("--force", action="store_true", help="Redownload even if a valid local boundary exists")
    args = parser.parse_args()

    boundary = download_osm_boundary(BOUNDARY_PATH, force=args.force)
    boundary = load_boundary(BOUNDARY_PATH)

    file_size = BOUNDARY_PATH.stat().st_size
    checksum = sha256(BOUNDARY_PATH)

    manifest = load_manifest()
    manifest["study_area"] = {
        "status": "verified",
        "boundary_file": str(BOUNDARY_PATH),
        "source_url": source_query_url(),
        "download_date": date.today().isoformat(),
        "license": SOURCE_LICENSE,
        "file_size_bytes": file_size,
        "sha256": checksum,
        "crs": "EPSG:4326",
        "geometry_type": ",".join(sorted(boundary.geometry.geom_type.unique().tolist())),
    }
    manifest.setdefault("datasets", {})["boundary"] = {
        "status": "available",
        "validated": True,
        "source_url": source_query_url(),
        "download_date": date.today().isoformat(),
        "license": SOURCE_LICENSE,
        "file_size_bytes": file_size,
        "sha256": checksum,
    }
    save_manifest(manifest)

    min_lon, min_lat, max_lon, max_lat = boundary.total_bounds
    print(f"Verified boundary: {BOUNDARY_PATH}")
    print(f"Features: {len(boundary)}")
    print(f"CRS: EPSG:4326")
    print(f"Bounds: {min_lon:.6f}, {min_lat:.6f}, {max_lon:.6f}, {max_lat:.6f}")
    print(f"File size: {file_size} bytes")
    print(f"SHA-256: {checksum}")


if __name__ == "__main__":
    main()
