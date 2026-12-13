# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path

import pyogrio
from PyInstaller.utils.hooks import collect_all, collect_data_files


project_root = Path(SPECPATH)
datas = []
binaries = []
hiddenimports = []


def add_tree(source, destination):
    source = project_root / source
    if not source.exists():
        return
    for path in source.rglob("*"):
        if path.is_file() and "__pycache__" not in path.parts:
            relative_parent = path.relative_to(source).parent
            target = Path(destination) / relative_parent
            datas.append((str(path), target.as_posix()))


for source in ("app.py", "config.py"):
    datas.append((str(project_root / source), "."))

for source, destination in (
    ("app_pages", "app_pages"),
    ("models", "models"),
    ("modules", "modules"),
    ("assets", "assets"),
    (".streamlit", ".streamlit"),
    ("data/demo", "data/demo"),
    ("data/metadata", "data/metadata"),
):
    add_tree(source, destination)

planning_grid = project_root / "data/processed/planning_grid.geojson"
if planning_grid.exists():
    datas.append((str(planning_grid), "data/processed"))

for package in ("streamlit", "streamlit_folium", "folium"):
    package_datas, package_binaries, package_hiddenimports = collect_all(package)
    datas += package_datas
    binaries += package_binaries
    hiddenimports += [
        name for name in package_hiddenimports
        if not any(part in name.split(".") for part in ("tests", "testing", "hello"))
        and not name.startswith(("streamlit.elements.plotly_chart", "streamlit.elements.pyplot"))
    ]

datas += collect_data_files("pyproj", includes=["proj_dir/share/proj/**/*"])
datas += collect_data_files("pyogrio", includes=["gdal_data/**/*"])

pyogrio_libs = Path(pyogrio.__file__).resolve().parent.parent / "pyogrio.libs"
if pyogrio_libs.exists():
    binaries += [(str(path), "pyogrio.libs") for path in pyogrio_libs.glob("*.dll")]
hiddenimports += [
    f"pyogrio.{path.name.split('.')[0]}"
    for path in Path(pyogrio.__file__).resolve().parent.glob("*.pyd")
]

for package_root in ("models", "modules"):
    package_dir = project_root / package_root
    for source in package_dir.rglob("*.py"):
        if "__pycache__" in source.parts:
            continue
        module_name = source.relative_to(project_root).with_suffix("").as_posix().replace("/", ".")
        if module_name.endswith(".__init__"):
            module_name = module_name[: -len(".__init__")]
        if module_name not in ("models", "modules"):
            hiddenimports.append(module_name)

hiddenimports += [
    "pandas",
    "numpy",
    "geopandas",
    "pyogrio",
    "shapely",
    "rasterio",
    "pyproj",
    "requests",
    "pulp",
]

analysis = Analysis(
    [str(project_root / "run_greenshield.py")],
    pathex=[str(project_root)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(analysis.pure)
executable = EXE(
    pyz,
    analysis.scripts,
    [],
    exclude_binaries=True,
    name="GreenShieldAI",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,
    disable_windowed_traceback=False,
)
COLLECT(
    executable,
    analysis.binaries,
    analysis.datas,
    strip=False,
    upx=False,
    name="GreenShieldAI",
)