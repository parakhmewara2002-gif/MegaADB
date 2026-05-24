"""Tests for megaadb.core.usb_db USB Vendor:Product ID database."""

from __future__ import annotations

from megaadb.core.usb_db import USB_MODE_IDS


def test_usb_mode_ids_is_dict():
    assert isinstance(USB_MODE_IDS, dict)
    assert len(USB_MODE_IDS) > 0


def test_usb_mode_ids_format():
    """Every entry is keyed by 'vid:pid' and maps to (mode_key, friendly)."""
    for key, value in USB_MODE_IDS.items():
        # Key format: "04e8:685d" — 4 hex digits + : + 4 hex digits
        assert isinstance(key, str)
        parts = key.split(":")
        assert len(parts) == 2, f"USB key {key!r} should be vid:pid"
        vid, pid = parts
        assert len(vid) == 4 and len(pid) == 4, f"USB key {key!r} should be 4:4 hex digits"
        int(vid, 16); int(pid, 16)  # valid hex

        # Value: (mode_key, friendly_description)
        assert isinstance(value, tuple)
        assert len(value) == 2
        mode_key, friendly = value
        assert isinstance(mode_key, str) and mode_key
        assert isinstance(friendly, str) and friendly


def test_well_known_modes_present():
    """Known special modes used by samsung_download / qualcomm_edl / mtk_brom tabs."""
    # Samsung Download Mode
    assert "04e8:685d" in USB_MODE_IDS
    assert USB_MODE_IDS["04e8:685d"][0] == "samsung_download"
    # Qualcomm EDL 9008
    assert "05c6:9008" in USB_MODE_IDS
    assert USB_MODE_IDS["05c6:9008"][0] == "qualcomm_edl"
    # MediaTek BROM
    assert "0e8d:2000" in USB_MODE_IDS
    assert USB_MODE_IDS["0e8d:2000"][0] == "mtk_brom"
