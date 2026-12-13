from pathlib import Path

import pytest

from modules.boundary_loader import BOUNDARY_PATH, load_boundary, validate_boundary


def test_verified_kathmandu_boundary_exists_and_validates():
    assert BOUNDARY_PATH.exists()
    boundary = load_boundary()
    assert len(boundary) == 1
    assert boundary.crs.to_string() == "EPSG:4326"
    assert boundary.geometry.notna().all()
    assert boundary.geometry.is_valid.all()


def test_validate_boundary_rejects_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        validate_boundary(tmp_path / "missing.geojson")
