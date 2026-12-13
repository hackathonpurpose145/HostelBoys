"""Google Earth Engine Landsat 8/9 surface-temperature source client."""

import os


def initialize(project_id=None):
    try:
        import ee
    except ImportError as exc:
        raise RuntimeError("Earth Engine API is not installed") from exc
    project = project_id or os.getenv("EARTH_ENGINE_PROJECT")
    if not project:
        raise RuntimeError("Set EARTH_ENGINE_PROJECT or pass project_id")
    ee.Initialize(project=project)
    return ee


def build_composite(ee, geometry, start="2022-03-01", end="2026-05-31", cloud_max=20):
    qa_fill = 1
    qa_dilated = 1 << 1
    qa_cirrus = 1 << 2
    qa_cloud = 1 << 3
    qa_shadow = 1 << 3
    qa_snow = 1 << 5

    def mask_collection(collection, include_uncertainty):
        def process(image):
            qa = image.select("QA_PIXEL")
            mask = qa.bitwiseAnd(1).eq(0)
            mask = mask.And(qa.bitwiseAnd(1 << 1).eq(0))
            mask = mask.And(qa.bitwiseAnd(1 << 2).eq(0))
            mask = mask.And(qa.bitwiseAnd(1 << 3).eq(0))
            mask = mask.And(qa.bitwiseAnd(1 << 4).eq(0))
            mask = mask.And(qa.bitwiseAnd(1 << 5).eq(0))
            temperature = image.select("ST_B10").multiply(0.00341802).add(149.0).subtract(273.15).rename("lst_c")
            if include_uncertainty:
                uncertainty = image.select("ST_QA").multiply(0.01).rename("lst_uncertainty_c")
                return image.addBands([temperature, uncertainty]).updateMask(mask)
            return image.addBands(temperature).updateMask(mask)
        return collection.map(process)

    l8 = ee.ImageCollection("LANDSAT/LC08/C02/T1_L2").filterBounds(geometry).filterDate(start, end)
    l9 = ee.ImageCollection("LANDSAT/LC09/C02/T1_L2").filterBounds(geometry).filterDate(start, end)
    combined = l8.merge(l9)
    combined = combined.filter(ee.Filter.lt("CLOUD_COVER", cloud_max))
    processed = mask_collection(combined, True)
    median = processed.select("lst_c").median().rename("lst_median_c")
    observation_count = processed.select("lst_c").count().rename("lst_observation_count")
    uncertainty = processed.select("lst_uncertainty_c").median().rename("lst_uncertainty_c")
    p90 = processed.select("lst_c").reduce(ee.Reducer.percentile([90])).rename("lst_p90_c")
    mean = processed.select("lst_c").mean().rename("lst_mean_c")
    return ee.Image.cat([mean, median, p90, observation_count, uncertainty]).clip(geometry)


def export_to_drive(image, geometry, description="greenshield_landsat", folder="GreenShieldAI", scale=30):
    try:
        import ee
    except ImportError as exc:
        raise RuntimeError("Earth Engine API is not installed") from exc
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
        "dataset": "Landsat 8/9 Collection 2 Level-2",
        "source_organization": "USGS / NASA",
        "asset_ids": ["LANDSAT/LC08/C02/T1_L2", "LANDSAT/LC09/C02/T1_L2"],
        "spatial_resolution": "30 m",
        "processing": "QA_PIXEL masks, ST_B10 scale 0.00341802 + 149.0 K, median, mean, p90, observation count",
        "authentication": "EARTH_ENGINE_PROJECT environment variable",
    }
