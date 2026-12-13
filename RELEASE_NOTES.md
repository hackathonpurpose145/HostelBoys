# GreenShield AI v1.0.0 — Initial Public Release

GreenShield AI v1.0.0 is the first public release of a GIS-based decision-support application for exploring potential urban tree-planting priorities in Kathmandu Valley, Nepal.

## What Works

- The Streamlit application provides a dashboard, interactive map, recommendations, vulnerability analysis, cooling-scenario comparison, budget optimizer, methodology view, and settings.
- DEMO mode runs with explicitly synthetic sample values. PARTIAL mode can load the generated planning grid without silently substituting missing source factors.
- The project includes a 500 m grid workflow, spatial/raster processing, source validation, explainable priority scoring, and map data export.
- The Kathmandu Valley boundary has been validated. WorldPop Nepal population 2020 at 1 km and ESA WorldCover 2021 v200 at 10 m have also been downloaded and validated in the local working data environment.

## Data Availability

The current planning grid is **PARTIAL**, not complete real-world coverage. The manifest records these sources as available and validated locally:

- Kathmandu Valley boundary.
- WorldPop Nepal population 2020, 1 km resolution.
- ESA WorldCover 2021 v200, 10 m resolution.

The WorldPop and WorldCover raw rasters are not committed or distributed with the repository. A fresh checkout must obtain the files locally before running the data-dependent real-raster tests or rebuilding those layers.

These planned sources are still missing and are not represented as available: Landsat land surface temperature, Sentinel-2 NDVI, OpenStreetMap feature cache, NASA POWER weather data, and Nepal census data.

## Limitations

- The **PARTIAL** planning grid does not support claims of complete source coverage.
- DEMO data and values are synthetic; do not cite them as real measurements.
- A 1 km population source does not become 500 m population detail through grid aggregation.
- Satellite surface temperature is not pedestrian air temperature. Vegetation indices do not independently measure tree canopy.
- Mapped planting candidates require site, soil, utility, ownership, and permission checks. Cooling scenarios are assumptions, not validated temperature reductions.
- Interactive MapTiler basemaps require a user-provided API key.

For setup and source attribution details, see [README.md](README.md). Project code is under the MIT License; third-party data licenses remain unchanged.