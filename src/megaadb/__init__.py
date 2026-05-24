"""MegaADB — Universal Android device management toolkit.

This package contains modular components extracted from the original
single-file MegaADB_V7_ULTRA_PRO.py. Phase 2A extracted foundation
modules (config, logging, USB DB, deps installer). Phase 2B will extract
individual tab modules.

Usage:
    from megaadb import config
    from megaadb.logging_setup import setup_logging
    from megaadb.core.usb_db import USB_MODE_IDS
"""

__version__ = "7.18.2"
__author__ = "UGGAMER"
__license__ = "MIT"

from megaadb.config import (
    APP_VERSION, APP_VERSION_NUM,
    BG, BG2, BG3, PANEL, ACCENT,
    BLUE, GREEN, RED, YELLOW, ORANGE, PURPLE, PINK, TEAL,
    TEXT, FG, SUBTEXT, SUCCESS, WARNING, GLOW, ENTRY_BG,
    FONT, FONT_B, FONT_SM, FONT_BIG,
    ADB_DIR, ADB_PATH, FASTBOOT_PATH, ADB_URL,
    NO_WINDOW,
)
from megaadb.logging_setup import setup_logging, get_log_dir, log
from megaadb.deps import auto_install_deps
from megaadb.core.usb_db import USB_MODE_IDS

__all__ = [
    "__version__", "__author__", "__license__",
    # config
    "APP_VERSION", "APP_VERSION_NUM",
    "BG", "BG2", "BG3", "PANEL", "ACCENT",
    "BLUE", "GREEN", "RED", "YELLOW", "ORANGE", "PURPLE", "PINK", "TEAL",
    "TEXT", "FG", "SUBTEXT", "SUCCESS", "WARNING", "GLOW", "ENTRY_BG",
    "FONT", "FONT_B", "FONT_SM", "FONT_BIG",
    "ADB_DIR", "ADB_PATH", "FASTBOOT_PATH", "ADB_URL",
    "NO_WINDOW",
    # logging
    "setup_logging", "get_log_dir", "log",
    # deps
    "auto_install_deps",
    # USB
    "USB_MODE_IDS",
]
