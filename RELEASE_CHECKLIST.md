# v1.0.0 Release Checklist

- [x] Documentation complete: README, changelog, license, and release notes added or reviewed.
- [x] Dependencies checked against application, data pipeline, and test imports; unused Plotly and SciPy requirements removed.
- [x] Tests executed and results recorded below.
- [x] Secrets checked; tracked-file scan for common credential signatures found no matches.
- [x] Data manifest checked for current availability, relative paths, and PARTIAL status.
- [x] Demo mode verified with the data loader and running dashboard.
- [x] PARTIAL mode verified with the data loader and local planning grid.
- [x] Git status reviewed; no changes have been staged.
- [ ] Release tag `v1.0.0` created after approval.

## Verification Record

Verification performed 2026-12-13:

- `python -m compileall -q app.py config.py app_pages modules models scripts tests`: passed.
- `python -m pytest -q` in `.venv`: 25 passed.
- `python -m scripts.check_data_status` in `.venv`: boundary, WorldPop, WorldCover, and 2,104-cell planning grid valid; Landsat, Sentinel-2, OSM, NASA POWER, and census missing.
- `.venv` runtime import check and DEMO/PARTIAL loader assertions: passed; DEMO returned 12 rows and PARTIAL returned 2,104 rows.
- `.venv` `pip check`: no broken requirements found.
- Streamlit startup and browser smoke check: dashboard rendered in DEMO mode on `http://localhost:8503`. No `MAPTILER_API_KEY` was configured, so the basemap itself was unavailable.
- Credential signature scan of tracked files: no matches. This is a pattern-based scan, not a guarantee against every possible secret format.

Do not mark the release tag complete until it has been created by an authorized maintainer.