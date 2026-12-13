"""Start Earth Engine Landsat and Sentinel-2 export tasks."""

import argparse
import os


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=str, default=os.getenv("EARTH_ENGINE_PROJECT"))
    parser.add_argument("--start", type=str, default="2022-03-01")
    parser.add_argument("--end", type=str, default="2026-05-31")
    args = parser.parse_args()

    if not args.project:
        raise SystemExit("EARTH_ENGINE_PROJECT is not set. Run earthengine authenticate, then set EARTH_ENGINE_PROJECT.")

    from modules.boundary_loader import load_boundary
    boundary = load_boundary()
    if not bool(boundary.iloc[0].get("verified_boundary", False)):
        raise SystemExit("A verified Kathmandu Valley boundary is required before satellite exports.")

    try:
        import ee
    except ImportError:
        raise SystemExit("Install earthengine-api from requirements.txt")

    ee.Initialize(project=args.project)
    geometry = ee.Geometry(boundary.geometry.union_all().__geo_interface__)

    from modules.data_sources.landsat import build_composite, export_to_drive
    from modules.data_sources.sentinel2 import build_ndvi_composite
    from modules.data_sources.sentinel2 import export_to_drive as export_ndvi

    lst_image = build_composite(ee, geometry, args.start, args.end)
    ndvi_image = build_ndvi_composite(ee, geometry, args.start, args.end)
    lst_task = export_to_drive(lst_image, geometry)
    ndvi_task = export_ndvi(ndvi_image, geometry)
    print("Landsat task:", lst_task)
    print("Sentinel-2 task:", ndvi_task)


if __name__ == "__main__":
    main()
