"""ESA WorldCover 2021 source client."""

import os


def initialize(project_id=None):
    import ee
    project = project_id or os.getenv("EARTH_ENGINE_PROJECT")
    if not project:
        raise RuntimeError("Set EARTH_ENGINE_PROJECT or pass project_id")
    ee.Initialize(project=project)
    return ee


def worldcover_image(ee):
    return ee.Image("ESA/WorldCover/v200").select("Map")


def export_to_drive(ee, geometry, description="greenshield_worldcover", folder="GreenShieldAI", scale=10):
    task = ee.batch.Export.image.toDrive(
        image=worldcover_image(ee).clip(geometry),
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
        "dataset": "ESA WorldCover 2021 v200",
        "asset_id": "ESA/WorldCover/v200",
        "spatial_resolution": "10 m",
        "license": "CC BY 4.0",
        "class_10": "Tree cover",
        "class_50": "Built-up",
    }
