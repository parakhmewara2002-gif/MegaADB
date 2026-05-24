"""Unit tests for megaadb.config — constants, paths, and platform flags."""

from __future__ import annotations

import os
import sys

from megaadb import config


def test_app_version_format():
    assert isinstance(config.APP_VERSION, str)
    assert config.APP_VERSION  # non-empty
    assert isinstance(config.APP_VERSION_NUM, tuple)
    assert len(config.APP_VERSION_NUM) == 2
    assert all(isinstance(p, int) for p in config.APP_VERSION_NUM)


def test_adb_paths_under_project_root():
    """ADB_DIR / ADB_PATH / FASTBOOT_PATH all anchor under the project root."""
    assert os.path.isabs(config.ADB_DIR)
    assert os.path.isabs(config.ADB_PATH)
    assert os.path.isabs(config.FASTBOOT_PATH)
    # ADB_PATH must be inside ADB_DIR
    assert config.ADB_PATH.startswith(config.ADB_DIR)
    assert config.FASTBOOT_PATH.startswith(config.ADB_DIR)


def test_adb_url_is_https():
    assert config.ADB_URL.startswith("https://")


def test_no_window_flag_platform_appropriate():
    """NO_WINDOW: 0x08000000 on Windows, 0 elsewhere."""
    if sys.platform == "win32":
        assert config.NO_WINDOW == 0x08000000
    else:
        assert config.NO_WINDOW == 0


def test_color_palette_hex_codes():
    """All exported colors are valid #RRGGBB hex strings."""
    for name in ("BG", "BG2", "BG3", "PANEL", "ENTRY_BG", "ACCENT",
                 "BLUE", "GREEN", "ORANGE", "PURPLE", "RED", "SUBTEXT",
                 "SUCCESS", "TEAL", "TEXT", "WARNING", "YELLOW", "FG"):
        v = getattr(config, name)
        assert isinstance(v, str), f"{name} should be str, got {type(v)}"
        assert v.startswith("#"), f"{name}={v!r} should start with #"
        assert len(v) == 7, f"{name}={v!r} should be 7 chars (#RRGGBB)"
        # Validate hex digits
        int(v[1:], 16)


def test_font_tuples():
    for name in ("FONT", "FONT_B", "FONT_BIG", "FONT_SM"):
        v = getattr(config, name)
        assert isinstance(v, tuple), f"{name} should be tuple"
        assert len(v) in (2, 3), f"{name} tuple should be (family, size) or (family, size, weight)"
        assert isinstance(v[0], str)  # family name
        assert isinstance(v[1], int)  # size
