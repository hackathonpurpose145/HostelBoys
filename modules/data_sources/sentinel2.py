"""Google Earth Engine Sentinel-2 NDVI source client."""

import os


def initialize(project_id=None):
    import ee
    project = project_id or os.getenv("EARTH_ENGINE_PROJECT")
    if not project:
        raise RuntimeError("Set EARTH_ENGINE_PROJECT or pass project_id")
    ee.Initialize(project=project)
    return ee


def build_ndvi_composite(ee, geometry, start="2024-03-01", end="2026-05-31", cloud_max=20):
    def mask_scl(image):
        scl = image.select("SCL")
        invalid = scl.eq(3).Or(scl.eq(8)).Or(scl.eq(9)).Or(scl.eq(10)).Or(scl.eq(11)).Or(scl.eq(2))
        return image.updateMask(invalid.Not())

    collection = (ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
                  .filterBounds(geometry)
                  .filterDate(start, end)
                  .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", cloud_max))
                  .map(mask_scl))
    ndvi = collection.map(lambda image: image.normalizedDifference(["B8", "B4"]).rename("ndvi"))
    median = ndvi.median().rename("ndvi_median")
    mean = ndvi.mean().rename("ndvi_mean")
    count = ndvi.count().rename("ndvi_observation_count")
    return ee.Image.cat([median, mean, count]).clip(geometry)


def export_to_drive(image, geometry, description="greenshield_sentinel2", folder="GreenShieldAI", scale=10):
    import ee
    task = ee.batch.Export.image.toDrive(
        image=image,
        description=description,
        folder=folder,
        fileNamePrefix=description,
        region=geometry,
        scale=scale,
        maxPixels=1e13,
    )
    task.start()
    return {"task_id": task.id, "status": task.status()}


def metadata():
    return {
        "dataset": "Sentinel-2 Level-2A Harmonized",
        "asset_id": "COPERNICUS/S2_SR_HARMONIZED",
        "spatial_resolution": "10 m",
        "processing": "SCL masks, median NDVI = (B8-B4)/(B8+B4)",
    }
