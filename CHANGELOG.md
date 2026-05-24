# Changelog

All notable changes to MegaADB will be documented here.
Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versioning follows [SemVer](https://semver.org/).

## [Unreleased]

Nothing yet.

## [7.18.3] - 2026-05-24 — Drop the GitHub Pages frontend

### Removed
- GitHub Pages landing site (`docs/index.html` + `docs/style.css` +
  `docs/404.html`) and its auto-deploy workflow
  (`.github/workflows/pages.yml`). Pages site disabled at the repo
  level. The GitHub Releases page remains the canonical download
  source — README header no longer links to a landing URL.

The Windows .exe / Linux AppImage / macOS .app binaries shipped in
this release are functionally identical to v7.18.2 (same sidebar UI,
same 91 tabs). The version bump exists to keep the changelog honest
about what's on `main`.

## [7.18.2] - 2026-05-24 — Sidebar layout + performance pass

The horizontal `ttk.Notebook` with 91 tabs was both visually cluttered
(5–7 rows of text-heavy tabs wrapping) and slow (Notebook recomputes
the layout of every tab strip entry on every resize / tab switch).

### Changed
- **Sidebar layout** (`src/megaadb/ui/sidebar.py` → `SidebarNotebook`)
  is now the default tab container. Drop-in replacement for
  `ttk.Notebook` — same `.add()` / `.select()` / `.tabs()` / `.bind()`
  API, so the 91 existing tab mixin methods keep working unchanged.
  Visual: left vertical sidebar (240 px) with the 20 categories
  collapsible-grouped + search box at top; right pane shows the
  selected tab's content. Treeview only renders visible rows → far
  fewer widgets active at any moment.
- **`_draw_tab_indicator` no-op when sidebar is active** — Treeview
  handles selection styling natively, so the 300 ms reschedule loop
  is skipped entirely (was burning CPU once every 300 ms across the
  app's lifetime).

### Notes
- The 8 immediate-built tabs (Dashboard / File Explorer / Apps /
  Device Info / Logcat / Terminal / AI Assistant / Settings) now
  pass their category to the sidebar via `set_pending_category()`,
  so each lands in the right group on startup.
- Lazy tabs (the other 83) derive their category automatically from
  `TAB_CATEGORY` keyed by the builder method's name.
- Falls back to `ttk.Notebook` if the `megaadb` package isn't on
  `sys.path` (legacy script-only run path).

## [7.18.1] - 2026-05-24 — Hotfix: restore lost startup methods + onedir build

Hotfix for v7.18.0 which crashed on startup with
`AttributeError: 'MegaADB' object has no attribute '_tick_clock'`.

### Fixed
- `_tick_clock` and `_draw_tab_indicator` — both methods were
  accidentally dropped during the Phase 2C theme extraction (referenced
  by `_build_ui` but no longer defined anywhere). Restored into
  `src/megaadb/ui/theme.py` (ThemeMixin) where they belong.
- PyInstaller onedir spec was missing `exclude_binaries=True` on EXE().
  Caused the Linux AppImage + macOS .app builds to fail with
  "Resource '<path>' is not a valid file!" during the COLLECT step.
- pytest tab-count assertion was hard-coded to 88; updated to 91 to
  match the actual extracted module count.

### Added — Tab category icons
- 20 hand-drawn cyberpunk category icons (files, apps, flash, repair,
  security, diagnostics, devtools, ai, network, backup, comms,
  multidevice, misc, settings, detector, automation, display,
  bootloader, dashboard, generic) rendered programmatically via Pillow.
- `scripts/build_tab_icons.py` — re-render anytime with
  `python scripts/build_tab_icons.py` or `make tab-icons`. Outputs
  24×24 PNG + 48×48 `@2x` variant per category into `assets/tabs/`.
- `src/megaadb/ui/icons.py` (`IconsMixin`) — maps each of the 91 tabs
  to a category and loads matching `tk.PhotoImage` with caching.
  Three search paths (script dir, PyInstaller `_MEIPASS`, package
  parent) so it works for the legacy script, the .exe bundle, and
  `pip install megaadb`.
- Main file wires the icon into both the lazy placeholder tab and the
  real built tab — `image=` + `compound=tk.LEFT`. Falls back silently
  to text-only if the package or PNG files are missing.

## [7.18.0] - 2026-05-24 — Full refactor + distribution pipeline 🎉

This is the culmination of the multi-phase refactor that turned the
single 28k-line `MegaADB_V7_ULTRA_PRO.py` into a modular Python package
with tests, CI, and a tag-driven release pipeline. **No new user-facing
features land in this release** — the user-visible app is identical to
v7.17.0. Everything below is structural: the codebase, the build
pipeline, and the contributor experience.

### Phase 2B — Tab mixin extraction (91 of 91 ✅)
- All 91 tabs now live as separate mixin classes under
  `src/megaadb/tabs/<name>.py`. The `MegaADB` class composes them via
  multiple inheritance.
- Main file: 28,164 → 4,828 lines (−83%) just from 2B.
- Extracted across 25 commits in 3 sessions. See `git log --grep="phase-2B"`.

### Phase 2C — Shared helper extraction (8 sub-mixins ✅)
- `src/megaadb/ui/widgets.py` (UiWidgetsMixin) — `_btn`, `_log_widget`,
  `_make_tree`, `_show_popup`, `_section`, `_setstatus`, `_sq`, ...
- `src/megaadb/ui/adb_core.py` (AdbCoreMixin) — `_adb`, `_shell`, `_dev`,
  `_refresh_devices`, USB mode detection, `_fmt_bytes`, ...
- `src/megaadb/ai/core.py` (AiCoreMixin) — AI_PROVIDERS, `_ai_call`,
  AI_TOOLS, agent loop, multi-provider routing.
- `src/megaadb/autofix.py` (AutofixMixin) — global try/except wrapper,
  fix recipes, log rotation, startup self-check, watchdog.
- `src/megaadb/ui/theme.py` (ThemeMixin) — THEMES, `_apply_theme`,
  alerts, animated header, device monitor.
- `src/megaadb/state.py` (StateMixin) — chat history, device nicknames,
  battery history, session log, last-tab restore.
- `src/megaadb/ui/tools.py` (UtilToolsMixin) — 13 wizards (backup
  encrypt/decrypt, fingerprint, command palette, migration wizard, ...).
- Main file: 4,828 → **1,353 lines** (−72% on top of 2B; **−95% from
  the original 28,164**).

### Phase 3 — Tests + CI ✅
- `tests/` with 8 files / 125 tests: parametrised smoke for every
  `megaadb.*` module, tab mixin existence + signatures, `_sq` shell
  escape, `_fmt_bytes`, USB_MODE_IDS sanity, main-script compile.
- `.github/workflows/ci.yml`: matrix py3.9/3.10/3.11/3.12 on Ubuntu +
  py3.12 on macOS / Windows. Ruff lint job (E9/F4/F6/F821/F901 fail;
  F841/F541 warning-only).

### Phase 4 — Distribution ✅
- `build_helper.py`: dynamic PyInstaller `.spec` generator that
  auto-discovers all `megaadb.*` submodules (109 of them) and bundles
  the Tcl/Tk runtime so the EXE works on machines without system Tcl.
- `MegaADB.spec`: hand-maintainable static spec using `collect_all` +
  `collect_submodules` as a portable fallback.
- `scripts/build_appimage.sh`: Linux AppImage builder using
  `appimagetool --appimage-extract-and-run` (FUSE-less, CI-friendly).
- `Makefile`: dev shortcuts — `run`, `test`, `lint`, `clean`, `wheel`,
  `exe`, `exe-dir`, `appimage`, `icons`, `dist-all`.
- `.github/workflows/release.yml`: tag-triggered (`v*.*.*`) matrix that
  publishes Windows .exe + Linux AppImage + macOS .app.zip + sdist/wheel
  to the GitHub Release via `softprops/action-gh-release@v2`.

### Phase 5 — Polish ✅
- `CONTRIBUTING.md`: dev workflow, what we won't accept (no stalkerware
  / tracking), codebase tour, PR checklist, "add a new tab mixin" recipe.
- `SECURITY.md`: private disclosure flow, in/out-of-scope examples,
  hardening guidance for orgs deploying prebuilt binaries.
- `CODE_OF_CONDUCT.md`: Contributor Covenant v2.1.
- `.github/ISSUE_TEMPLATE/`: structured bug + feature forms with
  `config.yml` routing security → Advisories and questions → Discussions.
- `.github/PULL_REQUEST_TEMPLATE.md`: summary + testing checklist +
  sensitive-paths flagging.
- `assets/logo.svg` + `scripts/build_icons.py`: cyberpunk SVG mark +
  Pillow-based renderer producing matching PNG/.ico/.icns.
- `docs/index.html` + `style.css` + `404.html`: GitHub Pages landing
  page with hero, downloads grid, feature highlights, install snippets.
- `.github/workflows/pages.yml`: auto-deploys `docs/` + logos to Pages
  on push to `main` (path-filtered).
- README header banner with logo, nav links, and landing page URL.

### Summary

The MegaADB codebase is now structured, tested, distributed, and
documented like a "real" open-source project. Subsequent feature work
lands as a new file under `src/megaadb/tabs/` with a 3-line wiring
diff in the main file — no more 28k-line monolith.

---

## [7.17.0] - 2026-05-24

### Added — Auto Setup
- 🚀 **Auto Setup tab** — dependency manager for 27 deps across Python / Platform-tools / System binaries
- One-click "AUTO-INSTALL ALL" — pip install Python deps + auto-download Google platform-tools
- Generates platform-specific install script (`install_deps.sh`/`.bat`) for system binaries
- Extended startup auto-install: cryptography + reportlab + pyttsx3 + qrcode[pil]

## [7.16.0] - 2026-05-24

### Added — Power user features
- 📦 **Split APK tab** — XAPK / APKS / APKM bundle installer; auto OBB push to `/sdcard/Android/obb/<pkg>/`; `install-multiple` wrapper; supports Pixel/Xiaomi fastboot ROM detection
- 🌐 **Network Monitor** — per-app live bandwidth from `/proc/net/xt_qtaguid/stats`; delta RX/TX per second; live graph; CSV export
- 🌡 **Thermal Monitor** — per-zone temperatures + per-CPU-core current MHz + governor; threshold-marked live graph (40/60/80°C); stress test
- 🎥 **Cam+Mic→PC** — use phone mic via `scrcpy --audio-source=mic`; DroidCam USB+WiFi integration; IP Webcam MJPEG inline viewer; virtual webcam setup guides (v4l2loopback/VB-Cable/BlackHole)

## [7.15.0] - 2026-05-24

### Added — Disk Usage Analyzer
- 💽 **Disk Analyzer** — WinDirStat-style: folder tree with size bars, treemap canvas visualization with squarified algorithm + click-to-drill, top 50 files, by-extension breakdown, cleanup suggestions (caches, thumbnails, WA DBs, old downloads, empty folders), CSV + HTML export

## [7.14.0] - 2026-05-24

### Added — Files Ultra
- 📂 **Files ULTRA** — browser-style multi-tabs, list/grid view toggle, image thumbnails in grid, inline text editor with save-back, image viewer with zoom/rotate/EXIF, smart folders (recent/large/duplicates/photos/videos/archives), folder sync wizard (one-way/two-way with rclone), EXIF view + strip, QR code share via local HTTP, AI rename, workspace save/restore

## [7.13.0] - 2026-05-24

### Added — Files Pro
- 📁 **Files Pro** — dual-pane (PC+Phone), bookmarks, back/forward history, hidden files toggle, filter by extension, sort columns, cut/copy/paste, bulk rename with regex patterns, zip/unzip, MD5/SHA hashing, chmod, search, folder size, share intent, file preview pane (text/image/APK/hex)

## [7.12.0] - 2026-05-24

### Added — Batch E (Phone servers + Mini tools + Notif + Webhooks)
- 🖧 **Phone Servers** — PC-hosted HTTP for pulled folder + Termux-based phone HTTP
- 🧩 **Mini Tools** — vibration patterns tester, NFC reader/writer, splash/icon ripper, captive portal helper
- 🔔 **Notif History** — pull notification log with dismissed, filter, export
- 🪝 **Webhooks** — device events (battery, charging, disconnect, new app) → POST to Slack/Discord/Zapier

## [7.11.0] - 2026-05-24

### Added — Batch D (TV/Watch/IoT + Camera + Tutorial + Multi Transfer)
- 📺 **TV/Watch/IoT** — Android TV virtual remote, Wear OS setup + monitoring, LAN mDNS discovery, LIFX bulb detect
- 📷 **Camera Pro** — manual control, torch strobe, HAL info, Camera2 char dump
- 📖 **Tutorial** — 7 cheat sheet sections + PDF export via reportlab + interactive walkthrough
- 📲 **Multi Transfer** — direct phone-to-phone (file, folder, APK, photos, WhatsApp media)

## [7.10.0] - 2026-05-24

### Added — Batch C (Game booster + Battery + Automation + Display)
- 🎮 **Game Booster** — kill bg apps + CPU governor → performance + FPS overlay + GPU info + storage benchmark
- 🔋 **Battery Lab** — cycle count, watts, temp graph, health %, per-app drain (24h)
- 🤖 **Automation** — Tasker-style rules (WHEN battery/temp/charging/cron → THEN adb/webhook/telegram)
- 🖥 **Display Lab** — DPI changer, refresh rate forcer, color/gamma, resolution

## [7.9.0] - 2026-05-24

### Added — Batch B (Backup Pro + PC-Phone Bridge + Stalkerware + Magisk Patch)
- 📥 **Backup Pro** — per-app encrypted (AES) backup via cryptography lib + rclone upload
- 🌉 **PC-Phone Bridge** — notification mirror + SMS from PC + clipboard sync (bidirectional) + folder sync
- 🕵 **Anti-Stalkerware** — 20+ known spyware fingerprints + accessibility + device admins + hidden process scan
- 🩹 **Magisk Patcher** — pre-flash boot.img patching via Magisk app or magiskboot

## [7.8.0] - 2026-05-24

### Added — Batch A (Scrcpy Pro + Profiler + APK Builder + APK RE)
- 🪞 **Scrcpy Pro** — full PC control + audio forwarding + recording + wireless mode toggle
- 📊 **Profiler** — per-app FPS (gfxinfo) + CPU + RAM + battery + network + disk I/O + wakelocks + live graph + systrace
- 🔨 **APK Builder** — sign with auto-generated keystore + zipalign + clone with new package name + extract icon
- 🔬 **APK RE** — manifest pretty-print + strings extraction + native libs + cert info + DEX → Smali

## [7.7.0] - 2026-05-24

### Added — Cell Radar
- 📡 **Cell Radar** — RF visualization with concentric signal rings + animated sweep + serving cell (green) + neighbor cells (teal) + WiFi APs (orange) + BT devices (blue); CSV + KML export with OpenCellID lookup

## [7.6.0] - 2026-05-24

### Added — Universal Firmware Flasher
- 🔥 **Flash Any FW** — auto-detects 11 firmware formats (Samsung TAR, MTK scatter, Qualcomm EDL, Pixel fastboot zip, Xiaomi MIUI, A/B OTA payload, Recovery OTA, Magisk module, individual partition imgs, OPPO OZIP, LG KDZ, Spreadtrum PAC); auto-picks flash method; safety checks (battery, backup, BL); dry run mode

## [7.5.0] - 2026-05-24

### Added — Hybrid Analysis sandbox
- 🔍 **Hybrid Analysis** (in PC AntiVirus tab) — CrowdStrike Falcon Sandbox; SHA256 hash search + file submit + sandbox report fetch; rate-limit friendly batch processing

## [7.4.0] - 2026-05-24

### Added — PC AntiVirus
- 🛡 **PC AntiVirus** — auto-detect installed AVs (Windows Defender, Avast, AVG, Kaspersky, BitDefender, ESET, Malwarebytes, McAfee, Norton, Trend Micro, Sophos, ClamAV, ESET Linux, F-Secure, Sophos Linux); scan single APK / all installed APKs / custom path; real-time monitor for download folder; EICAR test verification; quarantine + uninstall actions; custom AV CLI config

## [7.3.0] - 2026-05-24

### Added — v7.4 batch (Cloud + Device Farm + Power User + Storage+Privacy)
- ☁ **Cloud** — rclone (Drive/Dropbox/OneDrive) + Telegram bot remote with /devices /battery /shot /reboot /shell commands + Discord webhooks
- 🌐 **Device Farm** — grid view of all connected devices, per-device cards, broadcast shell, group screenshot/APK install/reboot
- ⚡ **Power User** — 6 theme presets + custom color picker, plugin system (`plugins/*.py`), language toggle (Eng/Hindi/Hinglish), per-device profiles
- 🔒 **Storage+Priv** — disk usage tree with bars, top 20 dirs, duplicate file finder, ADB wireless pair QR code generator, tracker scanner (15+ known SDKs), permission audit, mic/cam usage log

## [7.2.0] - 2026-05-24

### Added — v7.3 batch (Dev Tools + Mods + Network+ + AI Pro)
- 🧰 **Dev Tools** — Visual ADB command builder with live preview + snippet saver, Intent Launcher with templates (URL/Settings/Camera/Dialer/SMS/Share/App launch), ContentProvider browser, SQLite viewer (pull + run SQL), SharedPreferences XML editor
- 🎛 **Mods** — build.prop editor with rollback, hosts file + StevenBlack adblock preset, Private DNS (Cloudflare/Google/Quad9/AdGuard/NextDNS), MAC changer + random, font installer, boot animation swap, wallpaper, ringtone
- 📶 **Network+** — WiFi channel/signal graph, BT scan, port scan, LAN sweep for ADB devices, speed test
- 🧠 **AI Pro** — voice recording + Whisper transcription, AI logcat summarizer + error finder, AI symptom diagnose, AI APK explainer, AI package explainer, TTS reply

## [7.1.0] - 2026-05-23

### Added — v7.2 batch (Repair + HW Test + Forensics + Modules)
- 🛠 **Repair Shop** — FRP wipe (4 methods), Pattern/PIN reset (root), IMEI/MEID parser, Knox warranty status, brand bypass guides (Mi Account/Samsung MDM/Huawei ID/Vivo PD/OPPO), customer jobs database, invoice generator
- 🧪 **HW Test** — fullscreen color tests, RGB cycle, touch grid, getevent live, sensor list/accel/gyro/light/proximity/compass, mic record, speaker test, vibrator, camera, GPS, BT info, battery health, temperatures
- 🔬 **Forensics** — call log/SMS/contacts/browser history/clipboard/notifications extract, WiFi password dump (root), photo EXIF, app data tar dump, /data partition image, photorec guide, netstat/DNS/tcpdump
- 🪄 **Modules** — Magisk module list/install/enable/disable/remove, Zygisk toggle, DenyList management, hide Magisk app, LSPosed status/modules/logs

### Added — v7.1 (Flash mode support)
- 🔎 **Mode Detector** — live USB mode detection (Normal/Recovery/Fastboot/Samsung Download/Qualcomm 9008/MediaTek BROM/Sideload) via VID:PID database; Linux lsusb + Windows PnpDevice
- 📲 **Samsung DL** — Samsung Download Mode + Heimdall integration (open-source Odin)
- 🔴 **EDL 9008** — full Qualcomm EDL flasher with edl.py wrapper (printgpt, modemst1/2 backup, partition R/W, brand entry guides)
- 🟣 **MTK BROM** — MediaTek bootrom with mtkclient (seccfg unlock/lock, partition ops, FRP reset, custom DA support)

## [7.0.0] - Initial baseline

The original 14,565-line MegaADB V7 ULTRA PRO by UGGAMER, with these tabs:
File Explorer, WhatsApp transfer, Apps manager, Device info, Network, Display, Battery, SMS/Contacts, Logcat, Backup, Security, Performance, Terminal, Root Tools, Bootloader, ROM Flash, Drivers, Multi-Device, AI Assistant, Dashboard, Health Center, Screen Mirror, SMS Backup Pro, Photo Transfer, Auto Backup, Malware Scanner, App Locker, Command History, WiFi ADB, Web Remote, Settings, Auto-Fix, Device Cloner, APK Analyzer, Macro Recorder, Crash Analyzer, PDF Reports, EXE Builder, Permission Manager, Bulk APK, Live Monitor, Notes, Phone Repair, K3 AI.

---

**Session stats**: 14,565 → 28,060 lines (+13,495 lines = +93%), 0 → 47 new tabs added.
