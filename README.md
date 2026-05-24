<p align="center">
  <img src="assets/logo_256.png" alt="MegaADB logo" width="200">
</p>

<h1 align="center">MegaADB Ultra Pro</h1>

<p align="center">
  <strong>Universal Android device management toolkit</strong><br>
  91 tabs · Windows · Linux · macOS · MIT licensed<br>
  <a href="https://uggamer.github.io/megaadb/">🌐 Landing page</a> ·
  <a href="https://github.com/uggamer/megaadb/releases/latest">⬇ Download</a> ·
  <a href="CHANGELOG.md">📜 Changelog</a> ·
  <a href="CONTRIBUTING.md">🤝 Contribute</a>
</p>

> **All-in-one Android device management toolkit** — 91 tabs covering everything from basic ADB to advanced forensics, firmware flashing, antivirus scanning, and AI-powered diagnostics.

[![CI](https://github.com/uggamer/megaadb/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/uggamer/megaadb/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)]()
[![Version](https://img.shields.io/badge/version-7.17-brightgreen)]()
[![Tabs](https://img.shields.io/badge/tabs-91-purple)]()

---

## ⚡ Quick install

### Option A — Pre-built binary (no Python needed)

Grab the latest release from **[Releases](https://github.com/uggamer/megaadb/releases)** and pick the file for your OS:

| Platform | File | How to run |
|---|---|---|
| Windows 10/11 | `MegaADB_V7_K3AI_UGGAMER.exe` | Double-click |
| Linux x86_64 | `MegaADB-x86_64.AppImage` | `chmod +x MegaADB-x86_64.AppImage && ./MegaADB-x86_64.AppImage` |
| macOS 10.13+ | `MegaADB-macos.zip` | Unzip, drag `MegaADB.app` to `/Applications` |

### Option B — From source (any platform)

```bash
git clone https://github.com/uggamer/megaadb
cd megaadb
pip install -r requirements.txt
python MegaADB_V7_ULTRA_PRO.py
```

### Option C — `pip install`

```bash
pip install megaadb
python -m megaadb
```

Open the `🚀 Auto Setup` tab inside the app to auto-download `adb`, `fastboot` and install missing Python packages.

---

## 🏗 Build your own binary

```bash
make exe        # PyInstaller onefile  (Windows .exe / Linux ELF / macOS bin)
make appimage   # Linux AppImage       (Linux only)
make wheel      # sdist + wheel        (any platform)
```

Or call the helper directly: `python build_helper.py MyName` — it generates a `.spec` with Tcl/Tk bundled and all `megaadb.*` submodules wired as hidden imports.

---

## 🌟 What's inside (47 tabs)

### 📁 File management
| Tab | Description |
|---|---|
| 📁 **Files** | Basic file explorer with sidebar shortcuts |
| 📁 **Files Pro** | Dual-pane, bookmarks, history, preview, bulk rename, hash, chmod |
| 📂 **Files ULTRA** | Multi-tabs, grid view + thumbnails, inline editor, image viewer with zoom, smart folders, folder sync, QR share, AI rename, EXIF tools |
| 💽 **Disk Analyzer** | WinDirStat-style — folder tree + treemap + by-extension + cleanup suggestions |

### 📦 App management
| Tab | Description |
|---|---|
| 📦 **Apps** | Install / uninstall / backup / launch / disable / clear data |
| 📦 **Split APK** | XAPK / APKS / APKM bundle installer with auto OBB push |
| 📦 **Bulk Install** | Mass APK installer |
| 🔨 **APK Builder** | Sign + zipalign + clone with new package name + extract icons |
| 🔬 **APK RE** | Reverse engineer — manifest pretty, strings, DEX → Smali, native libs, cert info |
| 🔬 **APK Analyzer** | Static analysis |

### 🔥 Flashing / Recovery
| Tab | Description |
|---|---|
| 🔑 **Bootloader** | Lock / unlock / status / brand-specific guides |
| 💿 **ROM Flash** | TWRP, boot/recovery flash via fastboot |
| 🔥 **Flash Any FW** | **Universal** — auto-detects Samsung/MTK/Qualcomm/Pixel/Magisk/OTA formats, picks right flash method |
| 📲 **Samsung DL** | Samsung Download Mode + Heimdall integration |
| 🔴 **EDL 9008** | Qualcomm EDL — auto-detect, edl.py wrapper, partition R/W |
| 🟣 **MTK BROM** | MediaTek bootrom — mtkclient integration |
| 🩹 **Magisk Patch** | Patch boot.img on PC for root |
| 🔧 **Phone Repair** | Repair toolkit |
| 🛠 **Repair Shop** | FRP bypass, pattern reset, IMEI, Knox, Mi/Samsung/Huawei/Vivo guides, customer jobs, invoice |

### 🛡 Security
| Tab | Description |
|---|---|
| 🛡 **PC AntiVirus** | Use your installed PC AV (Defender / Avast / Kaspersky / ClamAV) to scan APKs + Hybrid Analysis (CrowdStrike) cloud sandbox + Virus database hash lookup |
| 🔍 **Scanner** | Basic malware scan |
| 🕵 **Anti-Stalkerware** | 20+ known spyware fingerprints (mSpy/FlexiSpy/Pegasus/Cocospy/Cerberus) + accessibility + admins + hidden processes |
| 🔬 **Forensics** | Call log / SMS / browser history / WiFi passwords / clipboard / notification extract; deleted recovery scan; tcpdump |
| 🔐 **Security** | App permission audit |
| 🔐 **App Locker** | Per-app lock |
| 🔒 **Storage+Priv** | Disk treemap, duplicates, QR pair, tracker scanner (15+ SDKs), permission audit, mic/cam usage |

### 🧪 Diagnostics
| Tab | Description |
|---|---|
| 📊 **Device** | Device fingerprint, model, build info |
| 🔋 **Battery** | Basic battery info |
| 🔋 **Battery Lab** | Cycle count + charge speed (watts) + temp curve + per-app drain + governor |
| 🌡 **Thermal** | Per-zone temperatures + per-CPU-core throttling + stress test + live graph |
| ⚡ **Performance** | Performance overview |
| 📊 **Profiler** | Per-app FPS / CPU / RAM / network / disk / wakelocks + live graphs + systrace |
| 🧪 **HW Test** | Touch grid, dead pixel, sensors, mic, speaker, camera, GPS, vibrator, BT |
| 🏥 **Health Center** | System health |
| 📈 **Live Monitor** | Real-time stats |
| 🌐 **Net Monitor** | Live per-app bandwidth (upload/download per second) + graphs |

### 🎯 Pro / Dev tools
| Tab | Description |
|---|---|
| 🪞 **Scrcpy Pro** | Full PC control + audio forwarding + recording + wireless mode |
| 🧰 **Dev Tools** | Visual ADB builder + Intent launcher + ContentProvider browser + SQLite viewer + SharedPrefs editor |
| 🎛 **Mods** | build.prop / hosts file / Private DNS / MAC changer / fonts / boot animation / wallpaper / ringtone |
| 🪄 **Modules** | Magisk + LSPosed modules — install / enable / disable / Zygisk / DenyList |
| ⚡ **Macros** | Touch macro recorder / playback |
| 🤖 **Automation** | Tasker-style if-this-then-that rules + cron + webhooks |
| 🛠 **Terminal** | Interactive ADB shell |
| 📋 **History** | Command history |

### 🧠 AI / Intelligence
| Tab | Description |
|---|---|
| 🤖 **K3 AI** | Built-in Claude-powered chat |
| 🤖 **AI Assistant** | Original AI assistant |
| 🧠 **AI Pro** | Voice commands (Whisper) + AI logcat summary + AI symptom diagnose + AI APK explain + TTS |
| 📡 **Cell Radar** | Live RF radar — serving cell + neighbor cells + WiFi APs + BT devices on polar plot |

### 🌐 Network
| Tab | Description |
|---|---|
| 🌐 **Network** | WiFi / mobile data info |
| 📶 **Network+** | WiFi analyzer + Bluetooth scan + port scan + LAN ADB sweep + speed test |
| 📡 **WiFi ADB** | Wireless ADB setup |
| 🖥 **Web Remote** | Browser-based remote |
| 🖧 **Phone Servers** | HTTP / FTP / SMB / WebDAV server on phone |

### 💾 Backup / Cloud
| Tab | Description |
|---|---|
| 💾 **Backup** | Basic backup |
| 📥 **Backup Pro** | Per-app encrypted (AES) backup with cloud upload via rclone |
| 🔄 **Auto Backup** | Scheduled backup |
| 📲 **Cloner** | Device cloner |
| ☁ **Cloud** | rclone (Drive/Dropbox/OneDrive) + Telegram bot remote control + Discord webhooks |

### 📱 Communication
| Tab | Description |
|---|---|
| 💬 **WhatsApp** | WhatsApp & Business transfer |
| 📱 **SMS/Contacts** | SMS + contacts management |
| 📇 **SMS Backup Pro** | Advanced SMS export |
| 📸 **Photos** | Photo transfer |

### 🌐 Multi-device & remote
| Tab | Description |
|---|---|
| 📱 **Multi-Device** | Multiple ADB devices |
| 🌐 **Device Farm** | Grid view of all connected devices + broadcast commands + group operations |
| 📲 **Multi Transfer** | Direct phone-to-phone transfer (without PC storage) |
| 🌉 **PC-Phone Bridge** | Notification mirror + SMS from PC + clipboard sync + file sync |
| 🎥 **Cam+Mic→PC** | Use phone camera + mic as PC peripheral (wired + wireless via DroidCam / IP Webcam / scrcpy) |
| 📺 **TV/Watch/IoT** | Android TV remote + Wear OS + LAN smart device discovery (mDNS, LIFX) |

### 🎮 Misc
| Tab | Description |
|---|---|
| 🎮 **Game Booster** | Kill background + max CPU governor + FPS overlay + benchmark |
| 📷 **Camera Pro** | Manual camera control + HAL info + torch strobe |
| 🖥 **Display Lab** | DPI / refresh rate / color / resolution |
| 📜 **Logcat** | Live logs |
| 🐛 **Crash Analyzer** | App crash debugger |
| 📄 **PDF Reports** | Generate reports |
| 🔨 **Build EXE** | PyInstaller builder |
| 🔒 **Permissions** | Permission manager |
| 🔧 **Auto-Fix** | Auto-fix common issues |
| 🔎 **Mode Detector** | Universal USB mode detector (Normal/Recovery/Fastboot/Download/EDL/BROM/Sideload) |
| 🖥 **Drivers** | USB driver installer |
| 📝 **Notes** | In-app notes |
| 🧩 **Mini Tools** | Vibration tester + NFC + splash ripper + captive portal helper |
| 🔔 **Notif History** | Notification history viewer |
| 🪝 **Webhooks** | Device events → POST to Slack/Discord/Zapier |
| ⚡ **Power User** | Theme customizer + plugin system + language toggle + per-device profiles |
| 🚀 **Auto Setup** | Auto-install all dependencies (Python pkgs + adb/fastboot + system binaries) |
| 📖 **Tutorial** | Cheat sheet + PDF export |
| 📁 **Dashboard** | Overview screen |
| ⚙ **Settings** | App settings |

---

## 🛠 Requirements

### Mandatory
- **Python 3.8+** with Tkinter (included on most installs)
- **adb / fastboot** — auto-downloaded by Auto Setup tab

### Auto-installed by app
- requests, Pillow, psutil, qrcode, cryptography, reportlab, pyttsx3

### Optional (install via Auto Setup tab when needed)
- **scrcpy** — for screen mirror, mic forwarding (`sudo apt install scrcpy` / `brew install scrcpy` / `choco install scrcpy`)
- **heimdall** — Samsung Download Mode flash
- **mtkclient** — MediaTek BROM (`git clone github.com/bkerler/mtkclient`)
- **edlclient** — Qualcomm EDL (`pip install edlclient`)
- **rclone** — Cloud sync
- **DroidCam / IP Webcam** — Phone camera → PC webcam
- **whisper + pyaudio** — Voice commands
- **ClamAV / Windows Defender / Avast** — AntiVirus scanning
- **apktool / apksigner / zipalign / baksmali** — APK Builder + RE

---

## 🚀 Quick start

### Linux
```bash
git clone https://github.com/uggamer/megaadb
cd megaadb
pip install -r requirements.txt
python3 MegaADB_V7_ULTRA_PRO.py
```

### Windows
```cmd
git clone https://github.com/uggamer/megaadb
cd megaadb
pip install -r requirements.txt
python MegaADB_V7_ULTRA_PRO.py
```

Or simply double-click `Run_MegaADB_V7_ULTRA.bat`

### macOS
```bash
git clone https://github.com/uggamer/megaadb
cd megaadb
pip3 install -r requirements.txt
python3 MegaADB_V7_ULTRA_PRO.py
```

### First-run setup
1. Open the **🚀 Auto Setup** tab
2. Click **🔍 Scan all**
3. Click **⚡ AUTO-INSTALL ALL (safe)**
4. For system binaries (scrcpy, heimdall, rclone), click **📋 Copy install script** and run it once with sudo/admin

---

## ⚠ Important warnings

- **Flashing tools** (EDL, MTK, Samsung, Universal Flasher) can **permanently brick** your device if used with wrong firmware. Always backup partitions first.
- **Bootloader unlock** wipes all data.
- **Forensics features** are for devices you OWN or are explicitly authorized to service. Unauthorized use is illegal in most jurisdictions.
- **FRP bypass / Mi Account removal** should only be done with proof of ownership.
- **Stalkerware Detector** is defensive — use it to scan YOUR OWN phone.

---

## 🎯 Use cases

- **Repair shop**: Hardware test suite, FRP/Pattern bypass, IMEI check, full disk analyzer, invoice generator
- **Developer**: Logcat profiler, ADB command builder, Intent launcher, SQLite viewer, APK reverse engineering
- **Power user**: Scrcpy mirror, dual-pane file manager, file sync, automation rules, theme customizer
- **Security researcher**: Stalkerware detector, AV scanner, forensics, network monitor, EXIF stripper
- **Modder**: Universal firmware flasher, Magisk patcher, build.prop editor, custom ROM tools

---

## 📜 License

MIT — see [LICENSE](LICENSE). Third-party tools have their own licenses; see the file for details.

---

## 🤝 Contributing

Contributions welcome! Especially:
- Bug reports with reproducible steps
- New tab feature ideas
- Translation to other languages
- Testing on specific device brands

Open an issue or PR.

---

## ⭐ Credits

Built by **UGGAMER** with assistance from Claude (Anthropic).

Powered by these excellent open-source tools:
- [scrcpy](https://github.com/Genymobile/scrcpy) by Genymobile
- [Heimdall](https://gitlab.com/BenjaminDobell/Heimdall) by Glass Echidna
- [mtkclient](https://github.com/bkerler/mtkclient) by bkerler
- [edl](https://github.com/bkerler/edl) by bkerler
- [rclone](https://rclone.org/) by rclone team
- [Magisk](https://github.com/topjohnwu/Magisk) by John Wu
- [LSPosed](https://github.com/LSPosed/LSPosed)

---

## 📞 Support / contact

- GitHub Issues: https://github.com/uggamer/megaadb/issues
- Wiki: https://github.com/uggamer/megaadb/wiki
