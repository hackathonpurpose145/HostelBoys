"""Nepal Census 2021 source metadata and local file validation."""

from pathlib import Path


def validate_local_file(path):
    source = Path(path)
    if not source.exists():
        return {"valid": False, "error": "File does not exist"}
    if source.stat().st_size < 100:
        return {"valid": False, "error": "File is unexpectedly small"}
    return {"valid": True, "path": str(source), "bytes": source.stat().st_size}


def metadata():
    return {
        "dataset": "Nepal National Population and Housing Census 2021",
        "source_organization": "National Statistics Office Nepal",
        "endpoint": "https://censusresults.nsonepal.gov.np/downloads/census-dataset",
        "observation_year": 2021,
        "spatial_resolution": "Municipality or published aggregation only",
        "limitations": "Do not distribute municipal disability totals across 500 m grid cells.",
    }
