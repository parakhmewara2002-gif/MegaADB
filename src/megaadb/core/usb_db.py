"""USB Vendor:Product ID database for special device modes.

Used by Mode Detector tab to identify devices in flashing/recovery modes
that don't show up via `adb devices` or `fastboot devices`.

Format:  "vid:pid" → (mode_key, friendly_name)

Mode keys are used by the routing logic in Universal Flasher to pick the
right flashing tool (Heimdall for Samsung, edl.py for Qualcomm, etc.).
"""

from __future__ import annotations

USB_MODE_IDS: dict[str, tuple[str, str]] = {
    # ── Samsung ──
    "04e8:685d": ("samsung_download", "Samsung Download Mode (Odin)"),
    "04e8:6860": ("samsung_download", "Samsung Download Mode (legacy)"),

    # ── Qualcomm EDL (9008) ──
    "05c6:9008": ("qualcomm_edl",  "Qualcomm HS-USB QDLoader 9008 (EDL)"),
    "05c6:9006": ("qualcomm_diag", "Qualcomm Diagnostic Port"),
    "05c6:900e": ("qualcomm_diag", "Qualcomm Diag (alt)"),

    # ── MediaTek BROM / Preloader ──
    "0e8d:0003": ("mtk_preloader", "MediaTek Preloader (DA mode)"),
    "0e8d:2000": ("mtk_brom",      "MediaTek BROM (bootrom)"),
    "0e8d:2001": ("mtk_brom",      "MediaTek BROM (alt)"),

    # ── Spreadtrum / Unisoc ──
    "1782:4d00": ("spd_bootrom",   "Spreadtrum (SPD) Bootrom"),

    # ── LG ──
    "1004:633e": ("lg_download",   "LG Download Mode"),

    # ── Huawei ──
    "12d1:107e": ("huawei_dload",  "Huawei DLOAD (Updater)"),
    "12d1:d00d": ("huawei_dload",  "Huawei DLOAD (alt)"),

    # ── Sony ──
    "0fce:adde": ("sony_flash",    "Sony Flash Mode"),
    "0fce:b00b": ("sony_flash",    "Sony Flash Mode (alt)"),
}


# Reverse lookup: mode_key → list of (vid:pid, friendly_name) supporting it
def get_ids_for_mode(mode_key: str) -> list[tuple[str, str]]:
    """Return all USB IDs that match a given mode_key."""
    return [(vp, friendly) for vp, (mk, friendly) in USB_MODE_IDS.items()
            if mk == mode_key]


# Color-coding for UI consistency (Mode Detector / Universal Flasher)
MODE_COLORS = {
    "samsung_download": "#ff6b00",  # ORANGE
    "qualcomm_edl":     "#ff2d55",  # RED
    "qualcomm_diag":    "#ff00aa",  # PINK
    "mtk_preloader":    "#bf00ff",  # PURPLE
    "mtk_brom":         "#bf00ff",  # PURPLE
    "spd_bootrom":      "#00ffcc",  # TEAL
    "lg_download":      "#ff6b00",  # ORANGE
    "huawei_dload":     "#ff6b00",  # ORANGE
    "sony_flash":       "#00d4ff",  # BLUE
}
