#!/usr/bin/env bash
# ═══════════════════════════════════════════════════════════════════════
#  MegaADB V7 ULTRA PRO — K3 AI Edition
#  Cross-platform launcher: Linux / macOS / WSL2
#  UGGAMER — Cyberpunk UI · Phone Repair · K3 AI · Auto Bug Fix
# ═══════════════════════════════════════════════════════════════════════

# ── Colors ──────────────────────────────────────────────────────────────
if [ -t 1 ]; then
    C_GREEN="\033[92m"  C_CYAN="\033[96m"  C_YELLOW="\033[93m"
    C_RED="\033[91m"    C_DIM="\033[2m"    C_BOLD="\033[1m"
    C_PURPLE="\033[95m" C_RESET="\033[0m"
else
    C_GREEN="" C_CYAN="" C_YELLOW="" C_RED="" C_DIM="" C_BOLD="" C_PURPLE="" C_RESET=""
fi

ok()   { echo -e "  ${C_GREEN}[OK]${C_RESET} $*"; }
info() { echo -e "  ${C_CYAN}[i] ${C_RESET} $*"; }
warn() { echo -e "  ${C_YELLOW}[!] ${C_RESET} $*"; }
err()  { echo -e "  ${C_RED}[ERR]${C_RESET} $*"; }
hdr()  { echo -e "${C_PURPLE}$*${C_RESET}"; }
bold() { echo -e "${C_BOLD}$*${C_RESET}"; }

# ── Detect script directory ──────────────────────────────────────────────
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# ── Detect OS ───────────────────────────────────────────────────────────
OS="unknown"
case "$(uname -s)" in
    Linux*)  OS="linux"  ;;
    Darwin*) OS="macos"  ;;
    CYGWIN*|MINGW*|MSYS*) OS="wsl" ;;
esac

clear
echo
hdr "  ╔═══════════════════════════════════════════════════════════════════╗"
hdr "  ║  ⚡  MEGA ADB EXPLORER  V7.0  ULTRA PRO  —  K3 AI EDITION       ║"
hdr "  ║  UGGAMER  |  Cyberpunk UI  |  K3 AI  |  Phone Repair  |  Linux  ║"
hdr "  ╚═══════════════════════════════════════════════════════════════════╝"
echo
info "Platform : $OS ($(uname -m))"
info "Directory: $SCRIPT_DIR"
echo

# ── Python detection ────────────────────────────────────────────────────
PY=""
for cmd in python3 python python3.12 python3.11 python3.10 python3.9; do
    if command -v "$cmd" &>/dev/null; then
        VER=$("$cmd" --version 2>&1 | awk '{print $2}')
        MAJOR=$(echo "$VER" | cut -d. -f1)
        MINOR=$(echo "$VER" | cut -d. -f2)
        if [ "${MAJOR:-0}" -ge 3 ] && [ "${MINOR:-0}" -ge 9 ] 2>/dev/null; then
            PY="$cmd"
            ok "Python $VER ($cmd)"
            break
        fi
    fi
done

if [ -z "$PY" ]; then
    err "Python 3.9+ not found!"
    echo
    case "$OS" in
        linux)
            warn "Install with:"
            echo "    Ubuntu/Debian : sudo apt install python3 python3-tk"
            echo "    Fedora/RHEL   : sudo dnf install python3 python3-tkinter"
            echo "    Arch          : sudo pacman -S python tk"
            echo "    openSUSE      : sudo zypper install python3 python3-tk"
            ;;
        macos)
            warn "Install with:"
            echo "    brew install python-tk"
            echo "    OR download from: https://www.python.org/downloads/"
            ;;
    esac
    echo
    exit 1
fi

# ── tkinter check ───────────────────────────────────────────────────────
if ! "$PY" -c "import tkinter" 2>/dev/null; then
    err "tkinter not found!"
    echo
    case "$OS" in
        linux)
            warn "Install tkinter:"
            echo "    Ubuntu/Debian : sudo apt install python3-tk"
            echo "    Fedora        : sudo dnf install python3-tkinter"
            echo "    Arch          : sudo pacman -S tk"
            ;;
        macos)
            warn "Install: brew install python-tk"
            warn "Or reinstall Python from python.org (includes tk)"
            ;;
    esac
    echo
    read -rp "  Auto-install tkinter? (sudo required) [y/n]: " ans
    if [[ "${ans,,}" == "y" ]]; then
        if command -v apt-get &>/dev/null; then
            sudo apt-get install -y python3-tk
        elif command -v dnf &>/dev/null; then
            sudo dnf install -y python3-tkinter
        elif command -v pacman &>/dev/null; then
            sudo pacman -S --noconfirm tk
        elif command -v brew &>/dev/null; then
            brew install python-tk
        else
            err "Cannot auto-install. Please install python3-tk manually."
            exit 1
        fi
    else
        exit 1
    fi
fi
ok "tkinter available"

# ── Script detection ─────────────────────────────────────────────────────
MEGAPY=""
if [ -f "$SCRIPT_DIR/MegaADB_V7_ULTRA_PRO.py" ]; then
    MEGAPY="$SCRIPT_DIR/MegaADB_V7_ULTRA_PRO.py"
    ok "MegaADB_V7_ULTRA_PRO.py found"
elif [ -f "$SCRIPT_DIR/MegaADB_V6_UGGAMER.py" ]; then
    MEGAPY="$SCRIPT_DIR/MegaADB_V6_UGGAMER.py"
    warn "V7 not found — using MegaADB_V6_UGGAMER.py"
else
    err "No MegaADB script found in: $SCRIPT_DIR"
    exit 1
fi

# ── ADB detection ────────────────────────────────────────────────────────
ADB_LOC=""
for loc in \
    "$SCRIPT_DIR/platform-tools/adb" \
    "$SCRIPT_DIR/adb_tools/adb" \
    "$(command -v adb 2>/dev/null || true)"
do
    if [ -n "$loc" ] && [ -x "$loc" ]; then
        ADB_LOC="$loc"
        ok "ADB: $loc"
        break
    fi
done
[ -z "$ADB_LOC" ] && info "ADB not found — will auto-download on first run"

# ══════════════════════════════════════════════════════════════════════════
#  FUNCTIONS — defined before menu so they can be called
# ══════════════════════════════════════════════════════════════════════════

_do_run() {
    echo
    info "Starting MegaADB V7 ULTRA PRO [K3 AI Edition]..."
    info "AI keys    : .megaadb_key_* (encrypted)"
    info "K3 Backups : .k3_backups/ folder"
    info "Errors     : megaadb_errors.log"
    echo

    # Linux: ensure DISPLAY is set (needed for Tkinter)
    if [ "$OS" = "linux" ]; then
        if [ -z "${DISPLAY:-}" ] && [ -z "${WAYLAND_DISPLAY:-}" ]; then
            export DISPLAY=:0
            info "Set DISPLAY=:0 (change if needed for your setup)"
        fi
    fi

    # macOS: prefer pythonw for native windowing
    PY_RUN="$PY"
    if [ "$OS" = "macos" ] && command -v pythonw &>/dev/null; then
        PY_RUN="pythonw"
    fi

    "$PY_RUN" "$MEGAPY"
    EXIT_CODE=$?

    if [ $EXIT_CODE -ne 0 ]; then
        echo
        err "MegaADB exited with code $EXIT_CODE"
        echo
        warn "Quick fixes:"
        echo "    1. Ensure display server running (X11/Wayland/XQuartz)"
        echo "    2. Check megaadb_errors.log for details"
        echo "    3. Try: DISPLAY=:0 $PY $MEGAPY"
        echo "    4. Restore backup from .k3_backups/ folder"
        echo "    5. Reinstall python3-tk"
        if [ "$OS" = "linux" ]; then
            echo "    6. WSL2 users: install VcXsrv or use WSLg (Windows 11)"
        fi
        echo
        read -rp "  Retry now? [y/n]: " retry
        [[ "${retry,,}" == "y" ]] && "$PY_RUN" "$MEGAPY"
    fi
}

_do_build() {
    echo
    info "Building standalone binary with PyInstaller..."
    if ! command -v pyinstaller &>/dev/null; then
        warn "PyInstaller not found — installing..."
        "$PY" -m pip install pyinstaller --quiet --upgrade
    fi
    ok "PyInstaller ready"
    echo

    BUILD_NAME="MegaADB_V7_K3AI_UGGAMER"
    DIST_DIR="$SCRIPT_DIR/dist"
    BUILD_TEMP="$SCRIPT_DIR/build_temp"

    "$PY" -m PyInstaller \
        --onefile \
        --name "$BUILD_NAME" \
        --hidden-import tkinter \
        --hidden-import tkinter.ttk \
        --hidden-import tkinter.messagebox \
        --hidden-import tkinter.filedialog \
        --hidden-import tkinter.simpledialog \
        --hidden-import tkinter.scrolledtext \
        --hidden-import tkinter.font \
        --hidden-import tkinter.colorchooser \
        --hidden-import urllib.request \
        --hidden-import urllib.error \
        --hidden-import urllib.parse \
        --hidden-import http.server \
        --hidden-import importlib.util \
        --hidden-import difflib \
        --hidden-import shutil \
        --hidden-import json \
        --hidden-import threading \
        --hidden-import hashlib \
        --hidden-import zipfile \
        --hidden-import csv \
        --hidden-import socket \
        --hidden-import re \
        --collect-all tkinter \
        --distpath "$DIST_DIR" \
        --workpath "$BUILD_TEMP" \
        --specpath "$BUILD_TEMP" \
        --clean \
        --noconfirm \
        "$MEGAPY"

    if [ -f "$DIST_DIR/$BUILD_NAME" ]; then
        chmod +x "$DIST_DIR/$BUILD_NAME"
        ok "Built: dist/$BUILD_NAME"
        echo
        read -rp "  Launch now? [y/n]: " go
        [[ "${go,,}" == "y" ]] && "$DIST_DIR/$BUILD_NAME" &
    else
        err "Build failed — check $BUILD_TEMP for logs"
        echo
        info "Falling back to Python run..."
        _do_run
    fi
}

_do_deps() {
    echo
    bold "  Checking all dependencies..."
    echo
    bold "  --- Required (Python stdlib) ---"
    for mod in tkinter subprocess threading "urllib.request" "urllib.parse" \
               json zipfile webbrowser "http.server" csv socket importlib \
               difflib shutil hashlib pathlib os sys re time; do
        if "$PY" -c "import $mod" 2>/dev/null; then
            ok "$mod"
        else
            err "$mod  ← MISSING"
        fi
    done
    echo
    bold "  --- Optional ---"
    for mod in requests PIL psutil qrcode; do
        if "$PY" -c "import $mod" 2>/dev/null; then
            ok "$mod"
        else
            info "$mod  — not installed (auto-installs on first run)"
        fi
    done
    echo
    bold "  --- System Tools ---"
    for tool in adb fastboot; do
        if command -v "$tool" &>/dev/null; then
            ok "$tool — $(command -v $tool)"
        else
            info "$tool — not in PATH"
        fi
    done
    if command -v pyinstaller &>/dev/null; then
        ok "pyinstaller — build ready"
    else
        info "pyinstaller — not found (optional, install with: pip install pyinstaller)"
    fi
    echo
    bold "  --- K3 AI Backups ---"
    BDIR="$SCRIPT_DIR/.k3_backups"
    if [ -d "$BDIR" ]; then
        COUNT=$(ls "$BDIR"/*.py 2>/dev/null | wc -l | tr -d ' ')
        ok ".k3_backups/ — $COUNT backup(s) found"
    else
        info ".k3_backups/ — no backups yet (created automatically on first feature insert)"
    fi
    echo
    bold "  --- Display / GUI ---"
    if [ "$OS" = "linux" ]; then
        if [ -n "${DISPLAY:-}" ]; then
            ok "DISPLAY=$DISPLAY"
        else
            warn "DISPLAY not set — Tkinter may fail. Try: export DISPLAY=:0"
        fi
        [ -n "${WAYLAND_DISPLAY:-}" ] && ok "WAYLAND_DISPLAY=$WAYLAND_DISPLAY"
        command -v Xorg &>/dev/null && ok "Xorg found" || info "Xorg not detected (Wayland/WSLg?)"
    elif [ "$OS" = "macos" ]; then
        ok "macOS — Aqua display (built-in)"
        command -v pythonw &>/dev/null && ok "pythonw found (preferred for macOS)" || info "pythonw not found (will use $PY)"
    fi
    echo
}

_do_install_opt() {
    echo
    info "Installing optional packages..."
    echo
    "$PY" -m pip install requests    --quiet --upgrade && ok "requests"     || warn "requests failed"
    "$PY" -m pip install Pillow      --quiet --upgrade && ok "Pillow"       || warn "Pillow failed"
    "$PY" -m pip install psutil      --quiet --upgrade && ok "psutil"       || warn "psutil failed"
    "$PY" -m pip install qrcode      --quiet --upgrade && ok "qrcode"       || warn "qrcode failed"
    "$PY" -m pip install pyinstaller --quiet --upgrade && ok "pyinstaller"  || warn "pyinstaller failed"
    echo
    ok "Done! All optional packages installed."
    echo
}

_do_shortcut() {
    echo
    if [ "$OS" = "linux" ]; then
        DESKTOP_FILE="$HOME/.local/share/applications/megaadb.desktop"
        mkdir -p "$HOME/.local/share/applications"
        cat > "$DESKTOP_FILE" << DESKTOPEOF
[Desktop Entry]
Name=MegaADB V7 ULTRA PRO
Comment=K3 AI Edition — Android ADB Tool by UGGAMER
Exec=bash "$SCRIPT_DIR/run_megaadb.sh"
Icon=utilities-terminal
Terminal=false
Type=Application
Categories=Utility;System;
Keywords=adb;android;megaadb;repair;
DESKTOPEOF
        chmod +x "$DESKTOP_FILE"
        ok "App shortcut: $DESKTOP_FILE"
        if [ -d "$HOME/Desktop" ]; then
            cp "$DESKTOP_FILE" "$HOME/Desktop/megaadb.desktop" 2>/dev/null && ok "Desktop shortcut ready"
        fi
        # Also create a quick-launch shell alias suggestion
        info "Add alias to ~/.bashrc: alias megaadb='bash $SCRIPT_DIR/run_megaadb.sh'"

    elif [ "$OS" = "macos" ]; then
        APP_DIR="$HOME/Applications/MegaADB.app"
        mkdir -p "$APP_DIR/Contents/MacOS"
        cat > "$APP_DIR/Contents/MacOS/MegaADB" << MACEOF
#!/usr/bin/env bash
cd "$SCRIPT_DIR"
bash "$SCRIPT_DIR/run_megaadb.sh"
MACEOF
        chmod +x "$APP_DIR/Contents/MacOS/MegaADB"
        cat > "$APP_DIR/Contents/Info.plist" << PLISTEOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleName</key><string>MegaADB V7</string>
    <key>CFBundleExecutable</key><string>MegaADB</string>
    <key>CFBundleIdentifier</key><string>com.uggamer.megaadb</string>
    <key>CFBundleVersion</key><string>7.0</string>
    <key>CFBundlePackageType</key><string>APPL</string>
</dict>
</plist>
PLISTEOF
        ok "macOS App bundle created: $APP_DIR"
    else
        warn "Shortcut creation not supported for: $OS"
    fi
}

_do_open_folder() {
    case "$OS" in
        linux)
            if command -v xdg-open &>/dev/null; then
                xdg-open "$SCRIPT_DIR" 2>/dev/null &
            elif command -v nautilus &>/dev/null; then
                nautilus "$SCRIPT_DIR" 2>/dev/null &
            else
                info "Folder: $SCRIPT_DIR"
            fi
            ;;
        macos) open "$SCRIPT_DIR" ;;
        *)     info "Folder: $SCRIPT_DIR" ;;
    esac
}

# ══════════════════════════════════════════════════════════════════════════
#  MENU — functions already defined above
# ══════════════════════════════════════════════════════════════════════════
echo
bold "  ╔═══════════════════════════════════════════════════════════════════╗"
bold "  ║  [1] Run directly            (Recommended — Fast)                ║"
bold "  ║  [2] Build binary            (PyInstaller — creates executable)  ║"
bold "  ║  [3] Check / install deps                                        ║"
bold "  ║  [4] Install optional packages                                   ║"
bold "  ║  [5] Create desktop shortcut                                     ║"
bold "  ║  [6] Open file manager here                                      ║"
bold "  ║  [7] Exit                                                        ║"
bold "  ╚═══════════════════════════════════════════════════════════════════╝"
echo
read -rp "  Choice (1-7) [default=1]: " CHOICE
CHOICE="${CHOICE:-1}"

case "$CHOICE" in
    1) _do_run ;;
    2) _do_build ;;
    3) _do_deps ;;
    4) _do_install_opt ;;
    5) _do_shortcut ;;
    6) _do_open_folder ;;
    7) exit 0 ;;
    *) _do_run ;;
esac
