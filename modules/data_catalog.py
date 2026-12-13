"""Source metadata definitions and availability labels."""

DATASETS = {
    "worldpop": {
        "name": "WorldPop Global2 R2025A population and age-sex",
        "organization": "WorldPop / University of Southampton",
        "endpoint": "https://api.worldpop.org/v3/raster",
        "resolution_m": 100,
        "crs": "EPSG:4326",
        "license": "CC BY 4.0",
    },
    "landsat": {
        "name": "Landsat 8/9 Collection 2 Level-2 surface temperature",
        "organization": "USGS / NASA",
        "endpoint": "LANDSAT/LC08/C02/T1_L2 and LANDSAT/LC09/C02/T1_L2",
        "resolution_m": 30,
        "license": "Public domain / USGS terms",
    },
    "sentinel2": {
        "name": "Sentinel-2 Level-2A Harmonized",
        "organization": "ESA / Copernicus",
        "endpoint": "COPERNICUS/S2_SR_HARMONIZED",
        "resolution_m": 10,
        "license": "Creative Commons Attribution 4.0",
    },
    "worldcover": {
        "name": "ESA WorldCover 2021 v200",
        "organization": "ESA WorldCover consortium",
        "endpoint": "ESA/WorldCover/v200",
        "resolution_m": 10,
        "license": "CC BY 4.0",
    },
    "osm": {
        "name": "OpenStreetMap Kathmandu Valley features",
        "organization": "OpenStreetMap contributors",
        "endpoint": "https://www.openstreetmap.org",
        "license": "ODbL",
    },
    "census": {
        "name": "Nepal National Population and Housing Census 2021",
        "organization": "National Statistics Office Nepal",
        "endpoint": "https://censusresults.nsonepal.gov.np/downloads/census-dataset",
        "license": "Source terms apply",
    },
    "nasa_power": {
        "name": "NASA POWER Daily Weather",
        "organization": "NASA POWER",
        "endpoint": "https://power.larc.nasa.gov/api/temporal/daily/point",
        "license": "Public use with NASA attribution",
    },
}
