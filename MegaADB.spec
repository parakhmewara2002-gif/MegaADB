# -*- mode: python ; coding: utf-8 -*-
"""Static PyInstaller spec for MegaADB V7 ULTRA PRO.

For most builds, prefer the auto-generated approach:

    python build_helper.py

This static spec is a portable, hand-maintainable starting point for users
who want to tweak build options or for CI lanes that don't need Tcl/Tk
bundling (the GitHub Actions runners have Tcl/Tk pre-installed alongside
Python, so `collect_all('tkinter')` is enough).

Build with:
    pyinstaller --noconfirm --clean MegaADB.spec
"""
from pathlib import Path

from PyInstaller.utils.hooks import collect_all, collect_submodules

HERE = Path(SPECPATH).resolve()  # noqa: F821 — PyInstaller provides SPECPATH
MAIN = HERE / "MegaADB_V7_ULTRA_PRO.py"
PKG = HERE / "src" / "megaadb"

block_cipher = None

# Discover every megaadb.* module so PyInstaller doesn't miss the
# mixin imports done dynamically inside the main file's try/except.
hidden = collect_submodules("megaadb")

# Pull in tkinter's runtime (init.tcl, ttk themes, ...).
tk_datas, tk_binaries, tk_hidden = collect_all("tkinter")
hidden += tk_hidden

datas = list(tk_datas)
if PKG.is_dir():
    datas.append((str(PKG), "megaadb"))
ASSETS = HERE / "assets"
if ASSETS.is_dir():
    datas.append((str(ASSETS), "assets"))
for extra in ("adb_tools", "platform-tools"):
    p = HERE / extra
    if p.is_dir():
        datas.append((str(p), extra))


def _pick_icon() -> str | None:
    """Use .icns on macOS, .ico everywhere else (PyInstaller ignores on Linux)."""
    import sys as _sys
    icns = HERE / "assets" / "megaadb.icns"
    ico = HERE / "assets" / "megaadb.ico"
    if _sys.platform == "darwin" and icns.is_file():
        return str(icns)
    if ico.is_file():
        return str(ico)
    if icns.is_file():
        return str(icns)
    return None


ICON = _pick_icon()


a = Analysis(
    [str(MAIN)],
    pathex=[str(HERE), str(HERE / "src")],
    binaries=list(tk_binaries),
    datas=datas,
    hiddenimports=hidden,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Heavy optional deps loaded lazily inside specific tabs.
        "whisper", "torch", "matplotlib", "pandas", "scipy",
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="MegaADB_V7_K3AI_UGGAMER",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=ICON,
)
