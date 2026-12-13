"""Raster validation and zonal aggregation helpers."""

from pathlib import Path

import numpy as np
import rasterio
from rasterio.mask import mask
from rasterio.warp import calculate_default_transform, reproject, Resampling
from rasterio.crs import CRS
from shapely.geometry import box
from shapely.ops import transform as shapely_transform
from pyproj import Transformer


def raster_validation(path):
    source = Path(path)
    if not source.exists():
        return {"valid": False, "error": "File does not exist"}
    try:
        with rasterio.open(source) as dataset:
            if dataset.crs is None:
                return {"valid": False, "error": "Missing CRS"}
            if dataset.width <= 0 or dataset.height <= 0:
                return {"valid": False, "error": "Empty raster"}
            bounds = tuple(float(value) for value in dataset.bounds)
            resolution = tuple(float(value) for value in dataset.res)
            return {"valid": True, "crs": dataset.crs.to_string(), "width": dataset.width,
                    "height": dataset.height, "count": dataset.count, "nodata": dataset.nodata,
                    "bounds": bounds, "resolution": resolution}
    except rasterio.errors.RasterioError as exc:
        return {"valid": False, "error": str(exc)}


def reproject_raster(source_path, target_path, target_crs):
    source_path, target_path = Path(source_path), Path(target_path)
    target_path.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(source_path) as source:
        transform, width, height = calculate_default_transform(source.crs, target_crs,
                                                               source.width, source.height,
                                                               *source.bounds)
        profile = source.profile.copy()
        profile.update(crs=target_crs, transform=transform, width=width, height=height)
        with rasterio.open(target_path, "w", **profile) as destination:
            for index in range(1, source.count + 1):
                reproject(source=rasterio.band(source, index),
                          destination=rasterio.band(destination, index),
                          src_transform=source.transform, src_crs=source.crs,
                          dst_transform=transform, dst_crs=target_crs,
                          resampling=Resampling.nearest)
    return target_path


def zonal_sum_raster(raster_path, geometry, geometry_crs="EPSG:4326"):
    with rasterio.open(raster_path) as dataset:
        source_crs = CRS.from_user_input(geometry_crs)
        if source_crs != dataset.crs:
            transformer = Transformer.from_crs(source_crs, dataset.crs, always_xy=True)
            geometry = shapely_transform(transformer.transform, geometry)
        raster_box = box(*dataset.bounds)
        if not raster_box.intersects(geometry):
            raise ValueError("Geometry does not overlap raster")
        try:
            data, _ = mask(dataset, [geometry], crop=True, all_touched=False)
        except ValueError:
            return 0.0, 0
        nodata = dataset.nodata
        values = data[0].astype("float64")
        if nodata is not None:
            values = np.where(values == nodata, np.nan, values)
        values = values[np.isfinite(values) & (values >= 0)]
        return float(np.nansum(values)), int(values.size)


def zonal_percentile_raster(raster_path, geometry, geometry_crs="EPSG:4326"):
    with rasterio.open(raster_path) as dataset:
        source_crs = CRS.from_user_input(geometry_crs)
        working_geometry = geometry
        if source_crs != dataset.crs:
            transformer = Transformer.from_crs(source_crs, dataset.crs, always_xy=True)
            working_geometry = shapely_transform(transformer.transform, geometry)
        raster_box = box(*dataset.bounds)
        if not raster_box.intersects(working_geometry):
            raise ValueError("Geometry does not overlap raster")
        try:
            data, _ = mask(dataset, [working_geometry], crop=True, all_touched=False)
        except ValueError:
            return {"mean": np.nan, "median": np.nan, "p90": np.nan, "count": 0}
        nodata = dataset.nodata
        values = data[0].astype("float64")
        if nodata is not None:
            values = np.where(values == nodata, np.nan, values)
        values = values[np.isfinite(values) & (values > -99900)]
        if values.size == 0:
            return {"mean": np.nan, "median": np.nan, "p90": np.nan, "count": 0}
        return {"mean": float(np.nanmean(values)), "median": float(np.nanmedian(values)),
                "p90": float(np.nanpercentile(values, 90)), "count": int(values.size)}


def temperature_celsius_from_landsat(dn, scale=0.00341802, offset=149.0):
    return np.asarray(dn, dtype="float64") * scale + offset - 273.15


def sentinel_ndvi(red, nir):
    red = np.asarray(red, dtype="float64")
    nir = np.asarray(nir, dtype="float64")
    denominator = nir + red
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.divide(nir - red, denominator, out=np.full_like(denominator, np.nan), where=denominator != 0)
