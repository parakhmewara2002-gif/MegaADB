"""Tab icons mixin.

Loads the 20 PNG category icons rendered by `scripts/build_tab_icons.py`
into `tk.PhotoImage` objects and serves them up via `_get_tab_icon`.

Design notes:

  * PhotoImage objects MUST be kept alive on `self`; if the only reference
    lives in a local variable they get garbage-collected and the tab strip
    shows a blank slot. We stash them in `self._tab_icon_cache`.
  * `tk.PhotoImage` can read PNG directly on Tk 8.6+. We avoid Pillow at
    runtime to keep the import-time fast and to dodge the headache of
    bundling PIL into the PyInstaller binary just for icons.
  * Lookup is best-effort: unknown category → `generic` icon → `None`.
    Callers must handle the `None` case (just skip the `image=` parameter).
  * Files are searched in two locations so the loader works both for the
    legacy script (`assets/tabs/<cat>.png` next to the entry script) and
    inside a PyInstaller bundle (`assets/tabs/<cat>.png` next to sys.executable).
"""
from __future__ import annotations

import os
import sys
import tkinter as tk
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:  # pragma: no cover
    pass


# ── Tab → category mapping ────────────────────────────────────────────
# Add new entries here when a new tab lands. Falls back to "generic" if
# a tab isn't listed.
TAB_CATEGORY = {
    # Files
    "files":            "files",
    "files_pro":        "files",
    "files_ultra":      "files",
    "file_explorer":    "files",
    "photo_transfer":   "files",
    "disk_analyzer":    "files",
    # Apps
    "apps":             "apps",
    "bulk_apk":         "apps",
    "split_apk":        "apps",
    "apk_builder":      "apps",
    "apk_re":           "apps",
    "app_analyzer":     "apps",
    "exe_builder":      "apps",
    # Flash family
    "bootloader":       "flash",
    "rom_flash":        "flash",
    "universal_flasher": "flash",
    "samsung_download": "flash",
    "qualcomm_edl":     "flash",
    "mtk_brom":         "flash",
    "magisk_patcher":   "flash",
    # Repair
    "phone_repair":     "repair",
    "repair_shop":      "repair",
    "crash_analyzer":   "repair",
    "autofix_center":   "repair",
    "health_center":    "repair",
    # Security
    "pc_antivirus":     "security",
    "malware_scanner":  "security",
    "stalkerware":      "security",
    "forensics":        "security",
    "security":         "security",
    "app_locker":       "security",
    "storage_privacy":  "security",
    "permission_manager": "security",
    # Diagnostics
    "device_info":      "diagnostics",
    "battery":          "diagnostics",
    "battery_lab":      "diagnostics",
    "thermal":          "diagnostics",
    "performance":      "diagnostics",
    "profiler":         "diagnostics",
    "hardware_test":    "diagnostics",
    "live_monitor":     "diagnostics",
    "net_monitor":      "diagnostics",
    # Dev tools
    "scrcpy_pro":       "devtools",
    "dev_tools":        "devtools",
    "mods_editor":      "devtools",
    "root_modules":     "devtools",
    "macro_recorder":   "devtools",
    "terminal":         "devtools",
    "cmd_history":      "devtools",
    "root_tools":       "devtools",
    "logcat":           "devtools",
    # AI
    "k3_ai":            "ai",
    "ai_assistant":     "ai",
    "ai_pro":           "ai",
    "cell_radar":       "ai",
    # Network
    "network":          "network",
    "network_suite":    "network",
    "wifi_connect":     "network",
    "web_remote":       "network",
    "phone_servers":    "network",
    # Backup/Cloud
    "backup_restore":   "backup",
    "backup_pro":       "backup",
    "auto_backup":      "backup",
    "device_cloner":    "backup",
    "cloud_remote":     "backup",
    # Comms
    "whatsapp":         "comms",
    "sms_contacts":     "comms",
    "sms_backup_pro":   "comms",
    # Multi-device
    "multi_device":     "multidevice",
    "device_farm":      "multidevice",
    "multi_transfer":   "multidevice",
    "bridge":           "multidevice",
    "cam_mic_pc":       "multidevice",
    "tv_watch_iot":     "multidevice",
    # Misc / Game
    "game_booster":     "misc",
    "camera_pro":       "misc",
    "pdf_reports":      "misc",
    # Settings
    "settings_v5":      "settings",
    "power_user":       "settings",
    "tutorial":         "settings",
    "notes":            "settings",
    "mini_tools":       "settings",
    # Detector
    "usb_mode_detector": "detector",
    "driver_install":   "detector",
    "webhook":          "detector",
    "notif_history":    "detector",
    # Automation
    "automation":       "automation",
    "auto_setup":       "automation",
    # Display
    "display":          "display",
    "display_lab":      "display",
    "screen_mirror":    "display",
    # Dashboard
    "dashboard":        "dashboard",
}

# Canonical list of category slugs (must match scripts/build_tab_icons.py
# CATEGORIES). Used to validate at import time.
CATEGORIES = (
    "files", "apps", "flash", "repair", "security", "diagnostics",
    "devtools", "ai", "network", "backup", "comms", "multidevice",
    "misc", "settings", "detector", "automation", "display",
    "bootloader", "dashboard", "generic",
)


def _icon_search_dirs() -> list[str]:
    """Where to look for assets/tabs/<cat>.png at runtime."""
    dirs: list[str] = []
    # 1. Next to the main script (legacy run via `python MegaADB_V7_ULTRA_PRO.py`)
    main = sys.modules.get("__main__")
    main_file = getattr(main, "__file__", None)
    if main_file:
        dirs.append(os.path.join(os.path.dirname(os.path.abspath(main_file)), "assets", "tabs"))
    # 2. Next to sys.executable (PyInstaller --onefile extracts to _MEIPASS)
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        dirs.append(os.path.join(meipass, "assets", "tabs"))
    # 3. Inside the megaadb package (installed via pip)
    here = os.path.dirname(os.path.abspath(__file__))
    pkg_root = os.path.dirname(os.path.dirname(here))  # .../src
    project_root = os.path.dirname(pkg_root)
    dirs.append(os.path.join(project_root, "assets", "tabs"))
    return [d for d in dirs if d]


class IconsMixin:
    """Mixin providing PhotoImage objects for the 20 tab categories."""

    # Cache populated lazily; survives for the lifetime of the MegaADB instance.
    _tab_icon_cache: dict[str, Optional[tk.PhotoImage]]

    def _get_tab_icon(self, tab_name: str) -> Optional[tk.PhotoImage]:
        """Return the PhotoImage for `tab_name`'s category, or None on failure.

        `tab_name` is the bare tab method name without the `_tab_` prefix
        (e.g. "files_pro", "k3_ai"). Unknown names fall back to "generic".
        """
        if not hasattr(self, "_tab_icon_cache"):
            self._tab_icon_cache = {}

        category = TAB_CATEGORY.get(tab_name, "generic")
        if category in self._tab_icon_cache:
            return self._tab_icon_cache[category]

        # Resolve a PNG path
        path: Optional[str] = None
        for base in _icon_search_dirs():
            candidate = os.path.join(base, f"{category}.png")
            if os.path.isfile(candidate):
                path = candidate
                break

        if not path:
            self._tab_icon_cache[category] = None
            return None

        try:
            img = tk.PhotoImage(master=self.root, file=path)
        except Exception:
            img = None

        self._tab_icon_cache[category] = img
        return img
