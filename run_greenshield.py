"""Launch GreenShield AI from a PyInstaller bundle or source checkout."""

import os
import socket
import sys
import threading
import webbrowser
from pathlib import Path

APP_ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
_DLL_DIRECTORY_HANDLES = []
_pyogrio_dll_dir = APP_ROOT / "pyogrio.libs"
if _pyogrio_dll_dir.exists():
    os.environ["PATH"] = str(_pyogrio_dll_dir) + os.pathsep + os.environ.get("PATH", "")
    if hasattr(os, "add_dll_directory"):
        _DLL_DIRECTORY_HANDLES.append(os.add_dll_directory(str(_pyogrio_dll_dir)))
_gdal_data_dir = APP_ROOT / "pyogrio" / "gdal_data"
if _gdal_data_dir.exists():
    os.environ.setdefault("GDAL_DATA", str(_gdal_data_dir))
_proj_data_dir = APP_ROOT / "pyproj" / "proj_dir" / "share" / "proj"
if _proj_data_dir.exists():
    os.environ.setdefault("PROJ_LIB", str(_proj_data_dir))
    os.environ.setdefault("PROJ_DATA", str(_proj_data_dir))

from streamlit.web import cli as streamlit_cli


def _available_port():
    with socket.socket() as server_socket:
        server_socket.bind(("127.0.0.1", 0))
        return server_socket.getsockname()[1]


def main():
    app_root = APP_ROOT
    os.chdir(app_root)
    os.environ.setdefault("STREAMLIT_BROWSER_GATHER_USAGE_STATS", "false")

    port = _available_port()
    url = f"http://127.0.0.1:{port}"
    threading.Timer(2.0, webbrowser.open, args=(url,)).start()

    sys.argv = [
        "streamlit",
        "run",
        str(app_root / "app.py"),
        "--global.developmentMode=false",
        "--server.address=127.0.0.1",
        f"--server.port={port}",
        "--server.headless=true",
    ]
    streamlit_cli.main()


if __name__ == "__main__":
    main()