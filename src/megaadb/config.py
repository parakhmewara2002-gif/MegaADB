"""Module-level constants for MegaADB.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2A refactor.
All UI colors, fonts, paths, and version strings live here so they can
be imported by any module (tabs, helpers, plugins) without circular deps.
"""

from __future__ import annotations

import os
import subprocess
import sys

# ─────────────────────────────────────────
#  VERSION
# ─────────────────────────────────────────
APP_VERSION = "7.18.1 ULTRA PRO"
APP_VERSION_NUM = (7, 18)   # (major, minor) for comparison

# ─────────────────────────────────────────
#  PATHS
# ─────────────────────────────────────────
# ADB / fastboot live in adb_tools/ next to the main script. We compute
# the path lazily so the package works regardless of install location.

def _project_root() -> str:
    """Best-effort: directory of main script if known, else CWD."""
    # When imported by MegaADB_V7_ULTRA_PRO.py, __main__ has __file__
    try:
        import __main__ as _m
        if hasattr(_m, "__file__") and _m.__file__:
            return os.path.dirname(os.path.abspath(_m.__file__))
    except Exception:
        pass
    return os.getcwd()


ADB_DIR = os.path.join(_project_root(), "adb_tools")
ADB_PATH = os.path.join(ADB_DIR, "adb.exe" if sys.platform == "win32" else "adb")
FASTBOOT_PATH = os.path.join(ADB_DIR, "fastboot.exe" if sys.platform == "win32" else "fastboot")
ADB_URL = "https://dl.google.com/android/repository/platform-tools-latest-windows.zip"

# ─────────────────────────────────────────
#  WINDOWS SUBPROCESS — suppress console flash
# ─────────────────────────────────────────
NO_WINDOW = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
# Backwards-compatible alias used throughout the legacy file
_NO_WINDOW = NO_WINDOW

# ══════════════════════════════════════════════
#  ULTRA PRO CYBERPUNK PALETTE — UGGAMER V7
# ══════════════════════════════════════════════
BG       = "#040408"   # Near-black abyss
BG2      = "#080812"   # Deep space
BG3      = "#0c0c1a"   # Dark panel
PANEL    = "#0f0f22"   # Card background
ACCENT   = "#0a0a1f"   # Subtle accent bg
BLUE     = "#00d4ff"   # Neon cyan
GREEN    = "#00ff88"   # Electric mint
RED      = "#ff2d55"   # Hot coral
YELLOW   = "#ffe600"   # Plasma yellow
ORANGE   = "#ff6b00"   # Neon orange
PURPLE   = "#bf00ff"   # Ultra violet
PINK     = "#ff00aa"   # Cyber pink
TEAL     = "#00ffcc"   # Aqua teal
TEXT     = "#e8eaf6"   # Near white
FG       = "#e8eaf6"   # Alias for TEXT
SUBTEXT  = "#5c6bc0"   # Indigo muted
SUCCESS  = "#00ff88"
WARNING  = "#ffe600"
GLOW     = "#00d4ff"
ENTRY_BG = "#080818"

# ─────────────────────────────────────────
#  TYPOGRAPHY — monospace terminal feel
# ─────────────────────────────────────────
FONT     = ("Consolas", 9)
FONT_B   = ("Consolas", 9, "bold")
FONT_SM  = ("Consolas", 8)
FONT_BIG = ("Consolas", 13, "bold")
