"""Download and validate ESA WorldCover 2021 v200 for Kathmandu Valley."""

import argparse
import hashlib
from datetime import date
from pathlib import Path

import numpy as np
import rasterio
import requests
from rasterio.mask import mask
from rasterio.warp import Resampling, calculate_default_transform, reproject
from rasterio.windows import from_bounds

from modules.boundary_loader import BOUNDARY_PATH, load_boundary
from modules.data_manifest import load_manifest, save_manifest

SOURCE_URL = (
    "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/"
    "ESA_WorldCover_10m_2021_v200_N27E084_Map.tif"
)
SOURCE_LICENSE = "CC BY 4.0"
CLASS_MAP = {10: "Tree cover", 20: "Shrubland", 30: "Grassland", 40: "Cropland",
             50: "Built-up", 60: "Bare or sparse vegetation", 80: "Permanent water bodies"}
OFFICIAL_WORLD_COVER_CLASSES = {0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 100}
RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw" / "worldcover"
SOURCE_PATH = RAW_DIR / "ESA_WorldCover_10m_2021_v200_N27E084_Map.tif"
OUTPUT_PATH = RAW_DIR / "worldcover_2021_v200_kathmandu_10m.tif"
PROJECTED_CRS = "EPSG:32645"


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_raster(path, boundary, projected=False):
    with rasterio.open(path) as dataset:
        if dataset.crs is None:
            raise ValueError("WorldCover raster has no CRS")
        if dataset.count != 1 or dataset.width < 1 or dataset.height < 1:
            raise ValueError("WorldCover raster is empty or has an unexpected band count")

        working_boundary = boundary.to_crs(dataset.crs)
        raster_bounds = rasterio.coords.BoundingBox(*dataset.bounds)
        if not (
            raster_bounds.left < working_boundary.total_bounds[2]
            and raster_bounds.right > working_boundary.total_bounds[0]
            and raster_bounds.bottom < working_boundary.total_bounds[3]
            and raster_bounds.top > working_boundary.total_bounds[1]
        ):
            raise ValueError("WorldCover raster does not overlap Kathmandu Valley")

        data = dataset.read(1)
        unique = np.unique(data)
        valid_classes = np.array([int(class_id) for class_id in CLASS_MAP if class_id in unique])
        unknown = np.array([int(value) for value in unique if int(value) not in OFFICIAL_WORLD_COVER_CLASSES])

        if unknown.size:
            raise ValueError(f"WorldCover raster contains unexpected class values: {unknown.tolist()}")

        if projected:
            resolution = (abs(dataset.transform.a), abs(dataset.transform.e))
            if not (8.0 <= resolution[0] <= 12.0 and 8.0 <= resolution[1] <= 12.0):
                raise ValueError(f"WorldCover projected resolution is not 10 m: {resolution}")

        return {
            "crs": dataset.crs.to_string(),
            "resolution": (float(abs(dataset.transform.a)), float(abs(dataset.transform.e))),
            "bounds": [float(value) for value in dataset.bounds],
            "width": dataset.width,
            "height": dataset.height,
            "nodata": dataset.nodata,
            "classes": valid_classes.tolist(),
        }


def download_source(force=False):
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if SOURCE_PATH.exists() and not force:
        validation = validate_raster(SOURCE_PATH, load_boundary(BOUNDARY_PATH), projected=False)
        return validation

    download_tmp = SOURCE_PATH.with_suffix(".download.tif")
    response = requests.get(SOURCE_URL, timeout=600, stream=True)
    response.raise_for_status()

    content_type = response.headers.get("Content-Type", "")
    with download_tmp.open("wb") as handle:
        for chunk in response.iter_content(chunk_size=1024 * 1024):
            if chunk:
                handle.write(chunk)

    validation = validate_raster(download_tmp, load_boundary(BOUNDARY_PATH), projected=False)
    download_tmp.replace(SOURCE_PATH)
    return validation


def process_source(boundary, force=False):
    if OUTPUT_PATH.exists() and not force:
        return validate_raster(OUTPUT_PATH, boundary, projected=True)

    if not SOURCE_PATH.exists():
        raise FileNotFoundError("ESA WorldCover source tile was not downloaded")

    with rasterio.open(SOURCE_PATH) as source:
        boundary_4326 = boundary.to_crs(source.crs)
        source_window = from_bounds(*boundary_4326.geometry.union_all().bounds,
                                   transform=source.transform)
        source_window = source_window.round_offsets().round_lengths()
        source_data = source.read(1, window=source_window)
        source_transform = rasterio.windows.transform(source_window, source.transform)

        window_bounds = rasterio.windows.bounds(source_window, source.transform)
        transform, width, height = calculate_default_transform(
            source.crs, PROJECTED_CRS, source_window.width, source_window.height,
            *window_bounds
        )
        profile = source.profile.copy()
        profile.update(
            driver="GTiff",
            crs=PROJECTED_CRS,
            transform=transform,
            width=width,
            height=height,
            dtype="uint8",
            count=1,
            nodata=0,
            compress="deflate",
        )

        reprojected_tmp = OUTPUT_PATH.with_suffix(".reprojected.tif")
        with rasterio.open(reprojected_tmp, "w", **profile) as destination:
            reproject(
                source=source_data,
                destination=rasterio.band(destination, 1),
                src_transform=source_transform,
                src_crs=source.crs,
                dst_transform=transform,
                dst_crs=PROJECTED_CRS,
                src_nodata=source.nodata,
                dst_nodata=0,
                resampling=Resampling.nearest,
            )

    with rasterio.open(reprojected_tmp) as reprojected:
        projected_boundary = boundary.to_crs(PROJECTED_CRS)
        clipped, clipped_transform = mask(reprojected, [projected_boundary.geometry.union_all()], crop=True)
        clipped_profile = reprojected.profile.copy()
        clipped_profile.update(
            height=clipped.shape[1],
            width=clipped.shape[2],
            transform=clipped_transform,
            compress="deflate",
            nodata=0,
        )

        tmp_output = OUTPUT_PATH.with_suffix(".tmp.tif")
        with rasterio.open(tmp_output, "w", **clipped_profile) as destination:
            destination.write(clipped)
            destination.update_tags(
                dataset="ESA WorldCover",
                version="v200",
                year="2021",
                resolution="10 m",
                source_url=SOURCE_URL,
                license=SOURCE_LICENSE,
            )

    reprojected_tmp.unlink(missing_ok=True)
    validation = validate_raster(tmp_output, boundary, projected=True)
    tmp_output.replace(OUTPUT_PATH)
    return validation


def main():
    parser = argparse.ArgumentParser(description="Download ESA WorldCover 2021 v200 for Kathmandu Valley")
    parser.add_argument("--force", action="store_true", help="Redownload the official tile and regenerate the clipped raster")
    args = parser.parse_args()

    boundary = load_boundary()
    source_validation = download_source(force=args.force)
    output_validation = process_source(boundary, force=args.force)

    manifest = load_manifest()
    manifest.setdefault("datasets", {})["worldcover"] = {
        "status": "available",
        "validated": True,
        "dataset": "ESA WorldCover 2021 v200",
        "data_year": 2021,
        "dataset_version": "v200",
        "source_url": SOURCE_URL,
        "download_date": date.today().isoformat(),
        "license": SOURCE_LICENSE,
        "resolution": "10 m",
        "resolution_m": 10,
        "crs": output_validation["crs"],
        "source_file": str(SOURCE_PATH),
        "source_file_size_bytes": SOURCE_PATH.stat().st_size,
        "source_sha256": sha256(SOURCE_PATH),
        "processed_file": str(OUTPUT_PATH),
        "processed_file_size_bytes": OUTPUT_PATH.stat().st_size,
        "processed_sha256": sha256(OUTPUT_PATH),
        "raster_width": output_validation["width"],
        "raster_height": output_validation["height"],
        "bounds": output_validation["bounds"],
        "classes": CLASS_MAP,
    }
    save_manifest(manifest)

    print(f"ESA source tile: {SOURCE_PATH}")
    print(f"Clipped raster: {OUTPUT_PATH}")
    print(f"Dataset: ESA WorldCover 2021 v200")
    print(f"Resolution: 10 m")
    print(f"CRS: {output_validation['crs']}")
    print(f"Classes: {output_validation['classes']}")
    print(f"Source SHA-256: {sha256(SOURCE_PATH)}")
    print(f"Processed SHA-256: {sha256(OUTPUT_PATH)}")


if __name__ == "__main__":
    main()
