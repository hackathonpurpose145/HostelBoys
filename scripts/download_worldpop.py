"""Download and validate the official Nepal 2020 WorldPop population raster."""

import argparse
import hashlib
from datetime import date
from pathlib import Path

import geopandas as gpd
import rasterio
import requests
from rasterio.mask import mask
from shapely.geometry import box

from modules.boundary_loader import BOUNDARY_PATH, load_boundary
from modules.data_manifest import load_manifest, save_manifest
from modules.data_sources.worldpop import OFFICIAL_RASTER_URL, catalog_metadata

OUTPUT_PATH = Path(__file__).resolve().parent.parent / "data" / "raw" / "worldpop" / "worldpop_population_nepal_2020_1km.tif"


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_raster(path, boundary):
    with rasterio.open(path) as dataset:
        if dataset.crs is None:
            raise ValueError("WorldPop raster has no CRS")
        if dataset.count < 1 or dataset.width < 1 or dataset.height < 1:
            raise ValueError("WorldPop raster is empty")

        raster_bounds = box(*dataset.bounds)
        boundary_raster = boundary.to_crs(dataset.crs)
        if not raster_bounds.intersects(boundary_raster.geometry.union_all()):
            raise ValueError("WorldPop raster does not overlap the Kathmandu Valley boundary")

        data = dataset.read(1, masked=True)
        valid = data.compressed()
        valid = valid[(valid >= 0) & (valid != dataset.nodata if dataset.nodata is not None else True)]
        if valid.size == 0:
            raise ValueError("WorldPop raster contains no valid population count values")

        return {
            "valid": True,
            "crs": dataset.crs.to_string(),
            "resolution": [float(abs(dataset.transform.a)), float(abs(dataset.transform.e))],
            "width": dataset.width,
            "height": dataset.height,
            "nodata": dataset.nodata,
            "bounds": [float(value) for value in dataset.bounds],
            "valid_min": float(valid.min()),
            "valid_max": float(valid.max()),
        }


def download_clipped_raster(target, boundary, force=False):
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() and not force:
        try:
            return validate_raster(target, boundary)
        except (rasterio.errors.RasterioError, ValueError):
            pass

    download_target = target.with_suffix(".download.tif")
    response = requests.get(OFFICIAL_RASTER_URL, timeout=300, stream=True)
    response.raise_for_status()

    content_type = response.headers.get("Content-Type", "")
    with download_target.open("wb") as handle:
        for chunk in response.iter_content(chunk_size=1024 * 1024):
            if chunk:
                handle.write(chunk)

    validation = validate_raster(download_target, boundary)

    with rasterio.open(download_target) as source:
        boundary_raster = boundary.to_crs(source.crs)
        clipped, clipped_transform = mask(source, [boundary_raster.geometry.union_all()], crop=True)
        profile = source.profile.copy()
        profile.update(
            height=clipped.shape[1],
            width=clipped.shape[2],
            transform=clipped_transform,
        )
        profile.setdefault("compress", "deflate")
        temporary = target.with_suffix(".tmp.tif")
        with rasterio.open(temporary, "w", **profile) as destination:
            destination.write(clipped)
            destination.update_tags(
                dataset="WorldPop Global 2000-2020",
                data_year="2020",
                population_type="population count",
                resolution="1 km",
                source_url=OFFICIAL_RASTER_URL,
                license="CC BY 4.0",
            )

    download_target.unlink(missing_ok=True)
    validation = validate_raster(temporary, boundary)
    temporary.replace(target)
    return validation


def main():
    parser = argparse.ArgumentParser(description="Download official Nepal 2020 WorldPop population data")
    parser.add_argument("--boundary", type=str, default=str(BOUNDARY_PATH))
    parser.add_argument("--force", action="store_true", help="Redownload the raster")
    args = parser.parse_args()

    boundary = load_boundary(args.boundary)
    if not bool(boundary.iloc[0].get("verified_boundary", False)):
        raise SystemExit("A verified Kathmandu Valley boundary is required")

    validation = download_clipped_raster(OUTPUT_PATH, boundary, force=args.force)
    checksum = sha256(OUTPUT_PATH)

    manifest = load_manifest()
    metadata = catalog_metadata()
    manifest.setdefault("datasets", {})["worldpop"] = {
        "status": "available",
        "validated": True,
        "source_url": OFFICIAL_RASTER_URL,
        "download_date": date.today().isoformat(),
        "license": metadata["license"],
        "dataset": metadata["dataset"],
        "data_year": 2020,
        "resolution": "1 km",
        "resolution_m": 1000,
        "population_type": "population count",
        "file": str(OUTPUT_PATH),
        "file_size_bytes": OUTPUT_PATH.stat().st_size,
        "sha256": checksum,
        "crs": validation["crs"],
        "raster_width": validation["width"],
        "raster_height": validation["height"],
        "nodata": validation["nodata"],
        "bounds": validation["bounds"],
        "valid_population_range": [validation["valid_min"], validation["valid_max"]],
    }
    save_manifest(manifest)

    print(f"WorldPop raster: {OUTPUT_PATH}")
    print(f"Year: 2020")
    print(f"Resolution: 1 km")
    print(f"CRS: {validation['crs']}")
    print(f"Nodata: {validation['nodata']}")
    print(f"Bounds: {validation['bounds']}")
    print(f"File size: {OUTPUT_PATH.stat().st_size} bytes")
    print(f"SHA-256: {checksum}")


if __name__ == "__main__":
    main()
