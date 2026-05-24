"""Tests for megaadb.ui.adb_core pure-logic helpers."""

from __future__ import annotations

import pytest

# AdbCoreMixin imports tkinter (for messagebox / filedialog) at module top
pytest.importorskip("tkinter")

from megaadb.ui.adb_core import AdbCoreMixin  # noqa: E402


class _Stub(AdbCoreMixin):
    """Minimal stub so we can call instance methods that don't need MegaADB state."""
    pass


class TestFmtBytes:
    """AdbCoreMixin._fmt_bytes formats byte counts as human-readable strings."""

    s = _Stub()

    def test_bytes(self):
        assert self.s._fmt_bytes(0) == "0.0B"
        assert self.s._fmt_bytes(512) == "512.0B"

    def test_kilobytes(self):
        assert self.s._fmt_bytes(1024) == "1.0KB"
        assert self.s._fmt_bytes(1536) == "1.5KB"

    def test_megabytes(self):
        assert self.s._fmt_bytes(1024 * 1024) == "1.0MB"
        assert self.s._fmt_bytes(int(2.5 * 1024 * 1024)) == "2.5MB"

    def test_gigabytes(self):
        assert self.s._fmt_bytes(1024 ** 3) == "1.0GB"

    def test_terabytes(self):
        assert self.s._fmt_bytes(1024 ** 4) == "1.0TB"
        assert self.s._fmt_bytes(2 * 1024 ** 4) == "2.0TB"


class TestUsbModeIdsClassAttr:
    """AdbCoreMixin carries USB_MODE_IDS as a class attribute."""

    def test_present_and_populated(self):
        assert isinstance(AdbCoreMixin.USB_MODE_IDS, dict)
        assert len(AdbCoreMixin.USB_MODE_IDS) >= 10

    def test_well_known_samsung_present(self):
        assert "04e8:685d" in AdbCoreMixin.USB_MODE_IDS
