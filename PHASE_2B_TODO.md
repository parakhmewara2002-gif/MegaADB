# Phase 2B Tab Extraction — Historical Handoff Doc

> **STATUS: ✅ COMPLETE** — all 91 tab mixins were extracted. This file is
> preserved as a historical reference for how the refactor was planned and
> executed; it is no longer an active TODO.
>
> If you're starting fresh, read `.ai-context.md` instead — it has the
> current architecture and conventions.

---

## 📊 Current state (as of 2026-05-24)

| | Count | Notes |
|---|---|---|
| **Total tabs** in original app | 91 (47 baseline + 44 added in v7.1-v7.17) | |
| **Extracted to package** | **91 ✅** | `src/megaadb/tabs/*.py` |
| **Remaining in main file** | **0** | 🎉 Phase 2B DONE |
| **Main file lines** | 4,828 (was 28,164, −83%) | |

```
Progress: ████████████████████████████ 100% — Phase 2B COMPLETE ✅
```

---

## 🎯 The mixin pattern (RECIPE)

Every tab is extracted as a **mixin class** that gets added to `MegaADB`'s
bases tuple. The mixin methods call `self._adb`, `self._btn`, `self._log_widget`,
`self.nb` etc. — these are defined on `MegaADB` and resolved through Python's
MRO at runtime.

### Step-by-step for ONE tab extraction:

#### 1. Find the tab boundaries in main file

```bash
grep -n "def _tab_<NAME>\|def _<PREFIX>_" MegaADB_V7_ULTRA_PRO.py
```

Note the line number of `def _tab_<NAME>` and the **next** `def _tab_*` —
everything in between (plus helper methods sharing the `_<prefix>_` convention)
belongs to this tab.

#### 2. Read the tab's code

```python
# Use Read tool with offset=<tab_start_line>, limit=<tab_extent>
```

#### 3. Create the mixin file

Path: `src/megaadb/tabs/<name>.py`

Template:

```python
"""<Tab title> tab — <one-line description>."""

from __future__ import annotations

# Standard library imports — only what's actually used
import os
import threading
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from typing import TYPE_CHECKING

# Project imports — colors / constants from config
from megaadb.config import (
    BG, BG3, PANEL, ENTRY_BG, BLUE, GREEN, RED, YELLOW, ORANGE, PURPLE, TEAL,
    TEXT, SUBTEXT, FONT, FONT_B, FONT_SM, FONT_BIG, NO_WINDOW, ADB_PATH, FASTBOOT_PATH,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class <NAME>TabMixin(TabMixinBase):
    """Adds the '<emoji> <tab name>' tab to MegaADB."""

    def _tab_<name>(self):
        # ... copy code from main file ...
        # Just paste the method body verbatim. References to BG/GREEN/etc.
        # now come from the megaadb.config import.

    def _<prefix>_<method>(self):
        # ... copy each helper method ...
```

**Important conversion rules**:
- Replace `_NO_WINDOW` → `NO_WINDOW`
- Replace `import re as _re` patterns with module-level `import re`
- Replace `import urllib.request as _u` → use `import urllib.request` at top
- Replace `os.path.dirname(os.path.abspath(__file__))` (which referred to
  main file location) with a helper:
  ```python
  import sys
  def _project_root():
      return os.path.dirname(os.path.abspath(
          getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()
  ```

#### 4. Delete the tab's methods from main file

```bash
# Find boundaries first
grep -n "def _tab_<NAME>\|def _tab_<NEXT_TAB>" MegaADB_V7_ULTRA_PRO.py
# Then sed delete the range (BOTTOM-UP if doing multiple tabs in one batch)
sed -i '<start>,<end>d' MegaADB_V7_ULTRA_PRO.py
```

If multiple tabs in same batch: **always delete from highest line number first**
so earlier line numbers don't shift.

#### 5. Add import + class base in main file

Open `MegaADB_V7_ULTRA_PRO.py`, around line 18-95:

**In the `try:` block (around line 18)**, add:
```python
from megaadb.tabs.<name> import <Name>TabMixin
```

**In the `except ImportError:` fallback (around line 45)**, add:
```python
class <Name>TabMixin:          # type: ignore
    pass
```

**In the `class MegaADB(...)` definition (around line 190)**, add the mixin
name to the bases tuple.

#### 6. Verify

```bash
python3 -m py_compile MegaADB_V7_ULTRA_PRO.py
python3 -m py_compile src/megaadb/tabs/*.py
```

Both must say no errors. (Tkinter `ModuleNotFoundError` is OK — that's
the runtime environment, not the code.)

#### 7. Commit

```bash
git add -A
git commit -m "refactor(phase-2B): extract <name> tab (<NEW_COUNT> of 91 — <PCT>%)"
```

---

## 📋 Remaining 68 tabs (alphabetical)

### Already extracted ✅ (63 tabs in `src/megaadb/tabs/`)
ai_pro, app_locker, auto_backup, automation, apk_builder, apk_re,
autofix_center, backup_pro, backup_restore, battery, battery_lab,
bridge, cam_mic_pc, camera_pro, cell_radar, cloud_remote, cmd_history,
crash_analyzer, dashboard, dev_tools, device_farm, device_info, display,
display_lab, exe_builder, forensics, game_booster, hardware_test,
live_monitor, magisk_patcher, malware_scanner, mini_tools, mods_editor,
mtk_brom, multi_device, multi_transfer, net_monitor, network,
network_suite, notes, notif_history, pdf_reports, performance,
permission_manager, phone_servers, photo_transfer, power_user, profiler,
root_modules, scrcpy_pro, security, sms_backup_pro, sms_contacts,
split_apk, stalkerware, storage_privacy, thermal, tutorial, tv_watch_iot,
usb_mode_detector, web_remote, webhook, wifi_connect

### Remaining ⏳ (28 tabs)

#### Original baseline (44 tabs from v7.0 — mostly small-medium, 50-200 lines each)

```
ai_assistant      — AI chat (uses K3 AI key)
app_analyzer      — APK static analysis
app_locker        — Per-app lock UI
apps              — App manager (install/uninstall/launch)
auto_backup       — Scheduled backups
bootloader        — Bootloader unlock guide + actions
bulk_apk          — Mass APK installer
device_cloner     — Device cloner tab
driver_install    — USB driver installer guide
file_explorer     — Basic file explorer (the original — Files tab)
health_center     — System health overview
k3_ai             — Built-in Claude chat (large — 700+ lines, complex)
logcat            — Live logs viewer
macro_recorder    — Touch macro record/replay
phone_repair      — Repair toolkit (large — 3000+ lines, has many submodules)
rom_flash         — Custom ROM flash helper
root_tools        — Root tools (sub-tabbed)
screen_mirror     — Screen mirror (original — scrcpy launcher)
settings_v5       — Settings tab (large — 500+ lines)
sms_backup_pro    — Advanced SMS export
terminal          — Interactive ADB shell
web_remote        — Browser-based remote (has HTTP server)
whatsapp          — WhatsApp + Business transfer
```

#### Added in v7.1-v7.17 (24 remaining of the new tabs)

```
ai_pro            — Voice + Whisper + AI logcat (290 lines)
auto_setup        — Dependency installer (~360 lines)
cam_mic_pc        — Phone cam/mic as PC peripheral (~350 lines)
cell_radar        — RF radar visualization (~400 lines)
cloud_remote      — rclone + Telegram bot + Discord (~360 lines)
dev_tools         — ADB builder + Intent + SQLite + Prefs (sub-tabbed, ~410 lines)
disk_analyzer     — WinDirStat treemap (~460 lines)
files_pro         — Pro file manager (~625 lines, USES _make_tree, _show_popup)
files_ultra       — Mega file manager (~870 lines — LARGEST, multi-tabs + grid + viewer)
forensics         — Data extract suite (~345 lines)
hardware_test     — HW test suite (~400 lines)
mods_editor       — build.prop / hosts / DNS / MAC / fonts (~360 lines)
mtk_brom          — MediaTek BROM flasher (~360 lines)
net_monitor       — Per-app live bandwidth (~180 lines)
network_suite     — WiFi/BT/port scan (~210 lines)
pc_antivirus      — PC AV scanner (massive ~760 lines — DETAILED, uses class attr AV_REGISTRY)
power_user        — Themes/plugins/lang/profiles (~280 lines)
qualcomm_edl      — Qualcomm EDL flasher (~440 lines)
repair_shop       — FRP/Pattern/IMEI/Knox + brand guides (~545 lines)
root_modules      — Magisk + LSPosed module manager (~240 lines)
samsung_download  — Samsung DL + Heimdall (~335 lines)
storage_privacy   — Disk + privacy (~245 lines)
universal_flasher — Universal firmware flasher (~790 lines — DETAILED state machine)
usb_mode_detector — USB mode detector (~180 lines, USES USB_MODE_IDS from config)
```

---

## 🎯 Suggested extraction order

Start with **small + simple** tabs to build momentum, then tackle big complex ones:

### Batch A (5 small): ~600 lines ✅ DONE
~~notes, security, device_info, performance, autofix_center~~

### Batch B (5 small): ~700 lines ✅ DONE
~~display, battery, network, multi_device, dashboard~~

### Batch C (5 medium): ~900 lines ✅ DONE
~~backup_restore, wifi_connect, sms_contacts, cmd_history, malware_scanner~~

### Batch D (5 medium): ~1100 lines ✅ DONE
~~permission_manager, app_locker, exe_builder, live_monitor, photo_transfer~~

### Batch E (5 medium): ~1200 lines ✅ DONE
~~pdf_reports, auto_backup, crash_analyzer, sms_backup_pro, web_remote~~

### Batch F (5 new medium): ~1100 lines ✅ DONE
~~usb_mode_detector, root_modules, net_monitor, storage_privacy, network_suite~~

### Batch G (5 new medium): ~1500 lines ✅ DONE
~~power_user, ai_pro, mods_editor, hardware_test, forensics~~

**Special**: `ai_pro` tab had its own `_ai_call` helper conflicting with
MegaADB's existing multi-provider `_ai_call`. Renamed mixin's version to
`_aip_call` to avoid MRO collision.

### Batch H (5 big new): ~2300 lines ✅ DONE
~~cell_radar, cam_mic_pc, dev_tools, cloud_remote, mtk_brom~~

### Batch I (5 big new): ~2200 lines ✅ DONE
~~samsung_download, qualcomm_edl, auto_setup, disk_analyzer, repair_shop~~

### Batch J (5 mega): ~3700 lines (the giants)
files_pro, pc_antivirus, universal_flasher, files_ultra, k3_ai

### Batch K (last few originals)
apps, app_analyzer, screen_mirror, settings_v5, terminal, root_tools,
bootloader, rom_flash, driver_install, ai_assistant, health_center,
device_cloner, macro_recorder, phone_repair, file_explorer, whatsapp,
logcat, bulk_apk

---

## ⚠ Special cases / gotchas

### Tabs with class attributes
Some tabs have class-level constants that need to move into the mixin too:
- **stalkerware** (done): `STALKERWARE_PKGS`, `STALKERWARE_PATHS`
- **pc_antivirus** (done): `AV_REGISTRY` moved into `src/megaadb/tabs/pc_antivirus.py`
- **usb_mode_detector** (done): imports `USB_MODE_IDS` from `megaadb.core.usb_db`
- **tutorial** (done): `TU_CONTENT`

### Tabs that reference USB_MODE_IDS
`usb_mode_detector`, `samsung_download`, `qualcomm_edl`, `mtk_brom`,
`universal_flasher`, `cell_radar`, `device_farm` (done), `pc_antivirus`

These need: `from megaadb.core.usb_db import USB_MODE_IDS`
(or `from megaadb.config import USB_MODE_IDS` — both work)

### Tabs that reference `_project_root()`
Any tab that writes to a file relative to the main script needs the
`_project_root()` helper (see recipe step 3). Examples:
- backup_pro (done), webhook (done), automation (done), split_apk (done),
  multi_transfer (done), mini_tools (done — `_mn_rip_pkg`)

### Large tabs (split into batches)
**files_ultra** (~870 lines), **pc_antivirus** (~760 lines),
**universal_flasher** (~790 lines), **k3_ai** (~700 lines),
**files_pro** (~625 lines), **repair_shop** (~545 lines)

These are big. Don't try to do them in the same batch as 4 others —
do them individually with full attention.

### `_tab_universal_flasher` references many helper methods
It calls `self._bl_*`, `self._sam_*`, `self._edl_*`, `self._mtk_*` —
which live in OTHER tabs (bootloader, samsung_download, edl, mtk_brom).
**Extract those tabs FIRST**, otherwise universal_flasher's runtime
behavior depends on methods that won't be in MRO chain.

---

## 🛠 Commands cheat sheet

```bash
# Compile check (always do this after every batch)
python3 -m py_compile MegaADB_V7_ULTRA_PRO.py
python3 -m py_compile src/megaadb/tabs/*.py

# Line count
wc -l MegaADB_V7_ULTRA_PRO.py src/megaadb/tabs/*.py

# Find tab boundaries
grep -n "^    def _tab_" MegaADB_V7_ULTRA_PRO.py

# Find a tab's helper methods (replace XX with prefix like 'mp' for magisk_patcher)
grep -n "def _XX_" MegaADB_V7_ULTRA_PRO.py

# Verify all mixins import (in environment with tkinter)
python3 -c "import sys; sys.path.insert(0, 'src'); from megaadb.tabs import tutorial; print('OK')"

# Git commit pattern
git add -A
git commit -m "refactor(phase-2B): extract <name> tab (<N> of 91)"
```

---

## 📚 Reference: how the 23 already-done tabs were structured

Look at these as **templates** for the pattern:

| Tab | Lines | Complexity | Notable features |
|---|---|---|---|
| `tabs/tutorial.py` | 217 | Easy | Class attr `TU_CONTENT`, PDF export |
| `tabs/display_lab.py` | 92 | Easy | Pure ADB shell commands |
| `tabs/notif_history.py` | 78 | Easy | Simple notif viewer |
| `tabs/camera_pro.py` | 95 | Easy | Torch + strobe |
| `tabs/game_booster.py` | 135 | Easy | Boost actions |
| `tabs/battery_lab.py` | 143 | Easy | Live canvas graph |
| `tabs/magisk_patcher.py` | 157 | Medium | File picker + flash |
| `tabs/mini_tools.py` | 165 | Medium | Sub-tabbed (4 sub-tabs) |
| `tabs/webhook.py` | 164 | Medium | Background watcher thread |
| `tabs/automation.py` | 192 | Medium | Tasker-style rules engine |
| `tabs/stalkerware.py` | 168 | Medium | Class attrs PKGS + PATHS |
| `tabs/phone_servers.py` | 172 | Medium | HTTP server, Termux integration |
| `tabs/bridge.py` | 165 | Medium | Multiple sub-features |
| `tabs/scrcpy_pro.py` | 190 | Medium | Subprocess management |
| `tabs/thermal.py` | 195 | Medium | Live canvas + treeview |
| `tabs/tv_watch_iot.py` | 190 | Medium | Sub-tabbed, mDNS scan |
| `tabs/multi_transfer.py` | 202 | Medium | Cross-device file ops |
| `tabs/profiler.py` | 240 | Medium | Multiple metrics + live graph |
| `tabs/apk_builder.py` | 205 | Medium | apksigner + apktool wrappers |
| `tabs/apk_re.py` | 165 | Medium | Reverse engineering tools |
| `tabs/backup_pro.py` | 225 | Medium-Hard | AES encryption + rclone |
| `tabs/split_apk.py` | 242 | Medium-Hard | XAPK detection + install |
| `tabs/device_farm.py` | 180 | Medium-Hard | Scrolling grid canvas |

---

## ✅ Definition of "Phase 2B done"

When all 68 remaining tabs are in `src/megaadb/tabs/`, the main file should
shrink from ~25,000 lines to ~5,000 lines (just the `MegaADB` class
constructor, helpers like `_btn`/`_log_widget`/`_adb`, and the entry point).

Those helpers (Phase 2C) can then move to `src/megaadb/ui/` and the main
file becomes a thin entry point (~200 lines).

---

**Last updated**: 2026-05-24 — Phase 2B COMPLETE after 25 commits, 91/91 tabs extracted.
**Final commit**: `refactor(phase-2B): extract phone_repair MEGA — Phase 2B COMPLETE 🎉 (91 of 91 — 100%)`
