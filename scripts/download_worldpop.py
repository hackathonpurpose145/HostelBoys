"""Download WorldPop Global2 population rasters for Kathmandu Valley."""

import argparse

from modules.boundary_loader import load_boundary
from modules.data_sources.worldpop import download_raster
from modules.raster_processor import raster_validation


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--year", type=int, default=2025)
    parser.add_argument("--boundary", type=str, default=None)
    args = parser.parse_args()

    boundary = load_boundary(args.boundary)
    if not bool(boundary.iloc[0].get("verified_boundary", False)):
        raise SystemExit("A verified Kathmandu Valley boundary is required before a clipped WorldPop download.")
    polygon = boundary.geometry.union_all().__geo_interface__
    base = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "raw" / "worldpop"

    downloads = [
        ("population", None, base / f"worldpop_population_{args.year}_100m.tif"),
        ("agesex", [0, 14], base / f"worldpop_children_0_14_{args.year}_100m.tif"),
        ("agesex", [65, 90], base / f"worldpop_elderly_65_plus_{args.year}_100m.tif"),
    ]
    for layer, age_range, target in downloads:
        print(f"Downloading {target.name}...")
        result = download_raster(polygon, target, year=args.year, resolution="100m", layer=layer,
                                age_range=age_range, sex="both")
        validation = raster_validation(target)
        print(result)
        print(validation)


if __name__ == "__main__":
    main()
