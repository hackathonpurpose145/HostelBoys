# GreenShield AI

GreenShield AI is a Streamlit decision-support application for identifying equitable, feasible urban tree-planting opportunities in Kathmandu Valley.

## Installation on Windows

Python 3.11 or 3.12 is recommended.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Run the application:

```powershell
python -m streamlit run app.py
```

Run tests:

```powershell
python -m pytest
```

## Data modes

- **DEMO**: uses clearly labeled synthetic data in `data/demo/demo_grid.geojson`.
- **PARTIAL**: loads a local processed grid when available and leaves missing factors absent. It never silently replaces missing data with synthetic values.
- **REAL**: loads `data/processed/planning_grid.geojson` and requires validated source files and manifest entries.

The app keeps the demo mode as a safe fallback. A real-data result is only as complete as the local processed grid and manifest.

## Build the planning pipeline

The default planning grid is 500 m. A verified administrative boundary is strongly recommended.

Place a validated EPSG:4326 GeoJSON boundary at:

```text
data/raw/boundaries/kathmandu_valley.geojson
```

Then run:

```powershell
python -m scripts.build_planning_grid
python -m scripts.download_worldpop
python -m scripts.download_osm
python -m scripts.process_all_datasets
```

WorldPop rasters are cached under `data/raw/worldpop`. Population values are summed by 500 m planning cell. The 2025 year is configurable with `--year`.

## Google Earth Engine authentication

Earth Engine requires an authenticated account and a Google Cloud project registered for Earth Engine.

```powershell
earthengine authenticate
$env:EARTH_ENGINE_PROJECT="your-earth-engine-project-id"
python -m scripts.download_satellite_data
python -m scripts.download_landcover
```

Set the environment variable permanently in PowerShell:

```powershell
[Environment]::SetEnvironmentVariable("EARTH_ENGINE_PROJECT", "your-earth-engine-project-id", "User")
```

Never commit credentials or tokens.

## Source pipeline

- **WorldPop Global2 R2025A**: population, 0–14 and 65+ gridded counts at 100 m.
- **Landsat 8/9 Collection 2 Level-2**: ST_B10 surface temperature, QA_PIXEL masks and ST_QA uncertainty.
- **Sentinel-2 SR Harmonized**: median NDVI composite and SCL masking.
- **ESA WorldCover 2021 v200**: class-10 tree-cover and class-50 built-up percentages at 10 m.
- **OpenStreetMap**: green spaces, buildings, roads and public facilities. Candidates remain provisional.
- **Nepal Census 2021**: municipality-level context only. It must not be distributed across 500 m cells.
- **NASA POWER**: coarse regional weather and solar context, not neighborhood temperature.

## Dataset metadata

`data/metadata/dataset_manifest.json` records source status and validation information. Large rasters, GeoTIFFs, ZIP files and Parquet outputs are excluded from Git.

## Methodology boundaries

- Satellite land surface temperature is not pedestrian air temperature.
- NDVI measures vegetation activity, not tree canopy independently.
- OSM candidate locations are not verified planting sites.
- Cooling estimates are scenario assumptions, not guaranteed temperature reductions.
- Municipal census demographic values must remain at their published geographic resolution.

## Team

Team 33 - Hostel Boys

- Aarshad Parajuli
- Shubham Raj Joshi
- Aayush Thapa
- Sawan Yadav
