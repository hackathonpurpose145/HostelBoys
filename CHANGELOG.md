# Changelog

Notable changes to GreenShield AI are documented here.

## [1.0.0] - 2026-12-13

Initial public release.

### Added

- Streamlit dashboard, interactive map, recommendations, vulnerability analysis, cooling scenarios, budget optimizer, methodology, and settings views.
- Explainable priority and vulnerability scoring for urban tree-planting decision support.
- DEMO, PARTIAL, and REAL data handling with a dataset manifest and validation utilities.
- Kathmandu Valley boundary and 500 m planning-grid workflows, plus WorldPop, WorldCover, Landsat, Sentinel-2, and OpenStreetMap processing/download support.
- CSV and GeoJSON export from the map workflow.
- Windows setup guidance and automated tests for core models, data handling, and geospatial processing.

### Known limitations

- Current planning grid is **PARTIAL**. Landsat land surface temperature, Sentinel-2 NDVI, an OpenStreetMap feature cache, NASA POWER weather data, and Nepal census data are missing.
- WorldPop Nepal 2020 at 1 km and ESA WorldCover 2021 v200 at 10 m are validated locally, but the raw rasters are not included in the repository.
- Demo-mode values are synthetic, candidate sites are provisional, and cooling simulations are illustrative rather than measured results.
- MapTiler basemaps require a user-provided API key.
- See [README.md](README.md) for installation, dataset status, and methodology limitations.