# Changelog

All notable changes to MegaADB will be documented here.
Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versioning follows [SemVer](https://semver.org/).

## [Unreleased]

### Phase 2B in progress — tab extraction (14 of 83 done — 17%)
Extracted as mixin classes under `src/megaadb/tabs/`:
- ✅ `tabs/tutorial.py` (TutorialTabMixin) — 217 lines
- ✅ `tabs/display_lab.py` (DisplayLabTabMixin) — 92 lines
- ✅ `tabs/phone_servers.py` (PhoneServersTabMixin) — 172 lines
- ✅ `tabs/magisk_patcher.py` (MagiskPatcherTabMixin) — 157 lines
- ✅ `tabs/camera_pro.py` (CameraProTabMixin) — 95 lines
- ✅ `tabs/mini_tools.py` (MiniToolsTabMixin) — 165 lines
- ✅ `tabs/notif_history.py` (NotifHistoryTabMixin) — 78 lines
- ✅ `tabs/webhook.py` (WebhookTabMixin) — 164 lines
- ✅ `tabs/stalkerware.py` (StalkerwareTabMixin) — 168 lines
- ✅ `tabs/game_booster.py` (GameBoosterTabMixin) — 135 lines
- ✅ `tabs/battery_lab.py` (BatteryLabTabMixin) — 143 lines
- ✅ `tabs/thermal.py` (ThermalTabMixin) — 195 lines
- ✅ `tabs/split_apk.py` (SplitApkTabMixin) — 242 lines
- ✅ `tabs/multi_transfer.py` (MultiTransferTabMixin) — 202 lines
- ⏳ 69 more tabs to migrate

Total: 2225 lines of tab code now lives in `src/megaadb/tabs/`.
Main file shrunk from 28,164 → 26,531 (-1633 lines so far in Phase 2B).

### Planned (rest of Phase 2 + later)
- Continue tab-by-tab mixin extraction (Phase 2B chunks)
- Extract `_btn`/`_log_widget`/`_adb` helpers to `megaadb/ui/` (Phase 2C)
- Replace 101 broad `except Exception` with specific exceptions
- Unit tests under `tests/`
- GitHub Actions CI (lint + test + build)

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
