"""Start an Earth Engine ESA WorldCover 2021 export task."""

import argparse
import os


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=str, default=os.getenv("EARTH_ENGINE_PROJECT"))
    args = parser.parse_args()
    if not args.project:
        raise SystemExit("EARTH_ENGINE_PROJECT is not set")

    from modules.boundary_loader import load_boundary
    boundary = load_boundary()
    if not bool(boundary.iloc[0].get("verified_boundary", False)):
        raise SystemExit("A verified boundary is required")

    import ee
    ee.Initialize(project=args.project)
    geometry = ee.Geometry(boundary.geometry.union_all().__geo_interface__)
    from modules.data_sources.worldcover import export_to_drive
    print(export_to_drive(ee, geometry))


if __name__ == "__main__":
    main()
