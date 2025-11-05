"""Utility helpers for resolving resource paths at runtime.

This module centralises the logic required to locate read-only data files and
runtime output directories in both the standard source checkout and a frozen
Windows executable produced via PyInstaller.  The helpers are intentionally
lightweight so they can be imported by any module without introducing circular
dependencies.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path
from typing import Iterable, Optional


def _is_frozen() -> bool:
    """Return ``True`` when running inside a PyInstaller bundle."""

    return getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS")


def get_runtime_root() -> Path:
    """Return the directory that should contain writable files at runtime."""

    if _is_frozen():
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def get_bundle_root() -> Path:
    """Return the directory that stores bundled read-only assets."""

    if _is_frozen():
        return Path(getattr(sys, "_MEIPASS"))
    return get_runtime_root()


def get_data_directory() -> Path:
    """Return the writable data directory located next to the executable."""

    data_dir = get_runtime_root() / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


def ensure_runtime_data_dir(extra_files: Optional[Iterable[str]] = None) -> Path:
    """Ensure data files are available beside the executable and return the path."""

    runtime_dir = get_data_directory()
    bundle_dir = get_bundle_root() / "data"
    if bundle_dir.exists():
        for item in bundle_dir.iterdir():
            target = runtime_dir / item.name
            if target.exists():
                continue
            if item.is_file():
                shutil.copy2(item, target)
    if extra_files:
        for filename in extra_files:
            source = bundle_dir / filename
            destination = runtime_dir / filename
            if source.exists() and not destination.exists():
                shutil.copy2(source, destination)
    return runtime_dir


def resolve_data_path(filename: str) -> Path:
    """Return the path to a data file, raising ``FileNotFoundError`` if absent."""

    runtime_candidate = get_data_directory() / filename
    if runtime_candidate.exists():
        return runtime_candidate
    bundle_candidate = get_bundle_root() / "data" / filename
    if bundle_candidate.exists():
        return bundle_candidate
    raise FileNotFoundError(f"Data file '{filename}' not found in data directory.")


def find_data_path(filename: str) -> Optional[Path]:
    """Return the path to a data file when it exists, otherwise ``None``."""

    try:
        return resolve_data_path(filename)
    except FileNotFoundError:
        return None


def get_output_root() -> Path:
    """Return the output directory location and ensure it exists."""

    output_dir = get_runtime_root() / "output"
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def resolve_output_directory(name: str) -> Path:
    """Return a sub-directory inside the output folder."""

    directory = get_output_root() / name
    directory.mkdir(parents=True, exist_ok=True)
    return directory

