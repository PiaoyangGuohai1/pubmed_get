# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller specification for building the PubMedGet Windows executable."""

from pathlib import Path

from PyInstaller.utils.hooks import collect_submodules

block_cipher = None

THIS_DIR = Path(__file__).resolve().parent
REPO_ROOT = THIS_DIR.parents[2]
SCRIPT_DIR = REPO_ROOT / "script"
DATA_DIR = REPO_ROOT / "data"

hiddenimports = sorted(
    set(collect_submodules("eventlet") + collect_submodules("bs4"))
)

datas = []
if DATA_DIR.exists():
    datas.append((str(DATA_DIR), "data"))

a = Analysis(
    [str(SCRIPT_DIR / "main.py")],
    pathex=[str(SCRIPT_DIR)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports
    + [
        "pandas._libs.tslibs.np_datetime",
        "pandas._libs.tslibs.nattype",
        "pandas._libs.skiplist",
        "pandas._libs.tslibs.timestamps",
        "pandas._libs.tslibs.timedeltas",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="PubMedGet",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="PubMedGet",
)

