"""Build the clipped 500 m Kathmandu Valley planning grid."""

import argparse

from modules.boundary_loader import load_boundary
from modules.spatial_processor import build_polygon_grid, save_planning_grid


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--boundary", type=str, default=None)
    parser.add_argument("--grid-size-m", type=int, default=500)
    args = parser.parse_args()

    boundary = load_boundary(args.boundary)
    grid = build_polygon_grid(boundary, grid_size_m=args.grid_size_m)
    geojson_path, parquet_path = save_planning_grid(grid)
    print(f"Created {len(grid)} planning cells")
    print(f"GeoJSON: {geojson_path}")
    if parquet_path:
        print(f"Parquet: {parquet_path}")


if __name__ == "__main__":
    main()
