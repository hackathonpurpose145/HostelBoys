# GreenShield AI

**GreenShield AI v1.0.0** is a GIS-based urban tree-planting decision-support system for Kathmandu Valley, Nepal. It brings population context, land cover, vegetation, and urban-heat indicators into a planning workflow to help identify where planting may provide the greatest environmental and social benefit.

This release is an initial public release, not a complete real-world data product. Its planning grid is labeled **PARTIAL** because several planned datasets have not been downloaded and validated. Demo values are synthetic and are labeled as such in the application.

## Problem Statement

Urban tree planting is constrained by limited space, uneven exposure to heat, and differences in population vulnerability. GreenShield AI provides an explainable way to explore potential priorities across the valley. Its scores and candidate locations support investigation; they do not establish planting permission, field suitability, or guaranteed cooling outcomes.

## Features

- Streamlit workspace with an overview dashboard and interactive GIS map.
- Map filters, selectable data layers, candidate inspection, and CSV/GeoJSON export.
- Explainable weighted priority scoring and demographic vulnerability summaries.
- Planting recommendations and budget-constrained allocation, with a PuLP optimizer and greedy fallback.
- Scenario-based canopy and shade comparison; outputs are illustrative, not measured temperature reductions.
- Separate DEMO, PARTIAL, and REAL data handling, with source status recorded in a local dataset manifest.
- GeoPandas/Rasterio pipeline for a 500 m planning grid and zonal raster processing.

## Screenshots

Screenshots are not included in this repository yet.

- Dashboard: screenshot placeholder.
- AI Priority Map: screenshot placeholder.
- Data Sources and Methodology: screenshot placeholder.

## Architecture

```mermaid
flowchart TD
	A[Raw boundary and geospatial sources] --> B[Download and validation scripts]
	B --> C[Raster and vector processors]
	C --> D[500 m planning grid]
	D --> E[Validated data loader]
	F[Synthetic demo grid] --> E
	G[Dataset manifest] --> E
	E --> H[Priority and vulnerability models]
	H --> I[Streamlit pages]
	I --> J[Maps, summaries, recommendations, scenarios, optimizer]
```

Main code areas:

- `app.py` and `app_pages/`: Streamlit entry point and user-facing pages.
- `models/`: priority, vulnerability, cooling-scenario, and budget-allocation logic.
- `modules/`: data loading, source clients, validation, spatial processing, mapping, and exports.
- `scripts/`: boundary, raster, OSM, and planning-grid workflows.
- `data/demo/`: clearly labeled synthetic sample data.
- `data/metadata/dataset_manifest.json`: current source and processing status.

## Dataset Availability

Statuses below describe the validated local project state for this release. Large raw raster files are not committed; a fresh clone may need to download the datasets again. The manifest uses repository-relative paths and checksums for the locally validated files.

| Dataset | Current status | Resolution / notes |
| --- | --- | --- |
| Kathmandu Valley boundary | Available and validated | GeoJSON; ODbL 1.0 source attribution is recorded in the boundary. |
| WorldPop Nepal population, 2020 | Available and validated locally | 1 km; raster is local-only and not included in Git. |
| ESA WorldCover 2021 v200 | Available and validated locally | 10 m; raster is local-only and not included in Git. |
| Landsat land surface temperature | Missing | No validated local Landsat LST raster. |
| Sentinel-2 NDVI | Missing | No validated local NDVI raster. |
| OpenStreetMap feature cache | Missing | No verified local OSM feature cache. |
| NASA POWER weather | Missing | No downloaded local weather data. |
| Nepal census | Missing | No verified local census data. |
| Planning grid | **PARTIAL** | Generated 500 m grid; not a complete real-world dataset. |

The boundary, WorldPop, and WorldCover availability claims above do not mean the raw WorldPop or WorldCover rasters are distributed with this repository. Third-party dataset terms remain separate from the project code license.

## Installation on Windows

Python 3.11 or 3.12 is recommended. From PowerShell:

```powershell
git clone https://github.com/hackathonpurpose145/HostelBoys.git
Set-Location HostelBoys
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If using Python 3.11, replace `-3.12` with `-3.11` in the virtual-environment command.

If PowerShell blocks virtual-environment activation, use `.\.venv\Scripts\python.exe` instead of `python` for the install and run commands.

## Run the Application

```powershell
python -m streamlit run app.py
```

The application starts in DEMO mode with clearly labeled synthetic values. Interactive MapTiler basemaps require a MapTiler API key; without one, the app still starts, but the map reports that the selected basemap is unavailable. Set the key for the current PowerShell session with:

```powershell
$env:MAPTILER_API_KEY = "your-maptiler-api-key"
```

Do not commit API keys, `.env` files, or `.streamlit/secrets.toml`.

To run tests and the local data audit:

```powershell
python -m pytest
python -m scripts.check_data_status
```

## Build a Windows Executable

The standalone Windows build packages the Python runtime and app dependencies in a folder. From PowerShell, with the project virtual environment active:

```powershell
python -m pip install -r requirements-build.txt
.\build_windows_exe.bat
```

Run `dist\GreenShieldAI\GreenShieldAI.exe`. Keep the entire `dist\GreenShieldAI` folder together; the executable uses files alongside it. The build includes the demo data and, when present, the PARTIAL planning grid. It excludes raw downloaded rasters, secrets, and API keys. The app opens in a browser and binds only to localhost. A MapTiler key is optional and must be provided separately as `MAPTILER_API_KEY` before starting the executable.

Build the executable on Windows with the same Python architecture/version intended for the target computer. The output is ignored by Git and should be distributed as a ZIP release asset, not committed to the source repository.

## Data Modes and Processing

- **DEMO** uses synthetic sample features from `data/demo/demo_grid.geojson`. These are not measurements.
- **PARTIAL** loads a processed grid when available and does not replace missing factors with synthetic values. This release's generated planning grid is PARTIAL.
- **REAL** is reserved for a grid produced with all required real raster sources validated. The current manifest does not qualify as REAL.

The grid builder uses the verified Kathmandu boundary and defaults to 500 m cells:

```powershell
python -m scripts.build_planning_grid
```

The WorldPop and WorldCover downloader scripts are available for local data setup. Landsat and Sentinel-2 download workflows use Google Earth Engine and require an authenticated account and an Earth Engine-enabled Google Cloud project. Store `EARTH_ENGINE_PROJECT` and any credentials outside the repository. OpenStreetMap downloads use OSMnx; comply with its service and dataset terms. Run `python -m scripts.check_data_status` and review `data/metadata/dataset_manifest.json` after processing.

## Limitations

- Dataset coverage is incomplete; the planning grid remains **PARTIAL**.
- WorldPop 2020 is 1 km data, which is much coarser than the 500 m planning grid. Grid aggregation does not create finer source detail.
- Satellite land surface temperature, when added, is not pedestrian-level air temperature.
- NDVI represents vegetation activity and is not, by itself, a tree-canopy measurement.
- Demo values and demo-mode model outputs are synthetic and must not be cited as observations.
- OSM locations do not confirm ownership, permission, soil condition, utilities, or planting feasibility.
- Census values must remain at their published geographic resolution rather than being artificially disaggregated to grid cells.
- Cooling scenarios are assumptions for comparison, not validated temperature forecasts.
- Map tiles require an externally managed MapTiler API key.

## Future Improvements

- Download, validate, and document the outstanding Landsat, Sentinel-2, OSM, NASA POWER, and census inputs.
- Improve temporal coverage and source-quality reporting for satellite composites.
- Add field verification and municipal permissions to candidate review.
- Expand automated coverage for clean-clone setup, data modes, exports, and user workflows.
- Add reviewed screenshots and reproducible release artifacts.

## License

Project code is distributed under the MIT License. Dataset licenses and attribution requirements are independent and are not changed by the project license.
