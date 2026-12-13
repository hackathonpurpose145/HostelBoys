"""Dataset manifest loading and status helpers."""

import json
from datetime import date
from pathlib import Path

MANIFEST_PATH = Path(__file__).resolve().parent.parent / "data" / "metadata" / "dataset_manifest.json"


def empty_manifest():
    return {
        "generated_on": date.today().isoformat(),
        "datasets": {},
        "study_area": {"status": "missing", "boundary_file": None},
        "processing": {"status": "not_run"},
    }


def load_manifest(path=None):
    source = Path(path) if path else MANIFEST_PATH
    if not source.exists():
        return empty_manifest()
    try:
        with source.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, json.JSONDecodeError):
        return empty_manifest()


def save_manifest(manifest, path=None):
    target = Path(path) if path else MANIFEST_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    manifest["generated_on"] = date.today().isoformat()
    with target.open("w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2)
