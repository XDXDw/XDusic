"""Runtime resource and writable-data paths for source and PyInstaller builds."""
from pathlib import Path
import os
import sys


def resource_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    return Path(__file__).resolve().parent


def data_root() -> Path:
    override = os.environ.get("XDUSIC_DATA_DIR")
    if override:
        path = Path(override)
    elif sys.platform == "win32":
        path = Path(sys.executable).resolve().parent / "data" if getattr(sys, "frozen", False) else Path(__file__).resolve().parent.parent / "data"
        try:
            path.mkdir(parents=True, exist_ok=True)
        except OSError:
            path = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local")) / "XDusic"
    else:
        path = Path.home() / ".local" / "share" / "XDusic"
    path.mkdir(parents=True, exist_ok=True)
    return path


def resource_path(name: str) -> Path:
    return resource_root() / name
