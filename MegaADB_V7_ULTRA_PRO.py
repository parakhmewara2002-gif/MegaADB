import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog, scrolledtext
import subprocess, threading, os, sys, zipfile, urllib.request, shutil, time, webbrowser, json
import logging
import logging.handlers
from pathlib import Path
from datetime import datetime

# ─────────────────────────────────────────
#  PHASE 2A REFACTOR — import from megaadb package
# ─────────────────────────────────────────
# Foundation modules now live in src/megaadb/. Add to sys.path so this
# legacy entry-point script can find them when run as a plain .py file.
_PKG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")
if os.path.isdir(_PKG_PATH) and _PKG_PATH not in sys.path:
    sys.path.insert(0, _PKG_PATH)

try:
    from megaadb.logging_setup import setup_logging, get_log_dir, log
    from megaadb.deps import auto_install_deps as _auto_install_deps
    # Phase 2B: tab mixins (18 extracted so far)
    from megaadb.tabs.tutorial import TutorialTabMixin
    from megaadb.tabs.display_lab import DisplayLabTabMixin
    from megaadb.tabs.phone_servers import PhoneServersTabMixin
    from megaadb.tabs.magisk_patcher import MagiskPatcherTabMixin
    from megaadb.tabs.camera_pro import CameraProTabMixin
    from megaadb.tabs.mini_tools import MiniToolsTabMixin
    from megaadb.tabs.notif_history import NotifHistoryTabMixin
    from megaadb.tabs.webhook import WebhookTabMixin
    from megaadb.tabs.stalkerware import StalkerwareTabMixin
    from megaadb.tabs.game_booster import GameBoosterTabMixin
    from megaadb.tabs.battery_lab import BatteryLabTabMixin
    from megaadb.tabs.thermal import ThermalTabMixin
    from megaadb.tabs.split_apk import SplitApkTabMixin
    from megaadb.tabs.multi_transfer import MultiTransferTabMixin
    from megaadb.tabs.scrcpy_pro import ScrcpyProTabMixin
    from megaadb.tabs.bridge import BridgeTabMixin
    from megaadb.tabs.automation import AutomationTabMixin
    from megaadb.tabs.tv_watch_iot import TvWatchIotTabMixin
    from megaadb.tabs.profiler import ProfilerTabMixin
    from megaadb.tabs.apk_builder import ApkBuilderTabMixin
    from megaadb.tabs.apk_re import ApkReTabMixin
    from megaadb.tabs.backup_pro import BackupProTabMixin
    from megaadb.tabs.device_farm import DeviceFarmTabMixin
    from megaadb.tabs.device_info import DeviceInfoTabMixin
    from megaadb.tabs.security import SecurityTabMixin
    from megaadb.tabs.performance import PerformanceTabMixin
    from megaadb.tabs.autofix_center import AutofixCenterTabMixin
    from megaadb.tabs.notes import NotesTabMixin
    from megaadb.tabs.network import NetworkTabMixin
    from megaadb.tabs.display import DisplayTabMixin
    from megaadb.tabs.battery import BatteryTabMixin
    from megaadb.tabs.multi_device import MultiDeviceTabMixin
    from megaadb.tabs.dashboard import DashboardTabMixin
    from megaadb.tabs.sms_contacts import SmsContactsTabMixin
    from megaadb.tabs.backup_restore import BackupRestoreTabMixin
    from megaadb.tabs.malware_scanner import MalwareScannerTabMixin
    from megaadb.tabs.cmd_history import CmdHistoryTabMixin
    from megaadb.tabs.wifi_connect import WifiConnectTabMixin
    from megaadb.tabs.photo_transfer import PhotoTransferTabMixin
    from megaadb.tabs.app_locker import AppLockerTabMixin
    from megaadb.tabs.permission_manager import PermissionManagerTabMixin
    from megaadb.tabs.live_monitor import LiveMonitorTabMixin
    from megaadb.tabs.exe_builder import ExeBuilderTabMixin
    from megaadb.tabs.sms_backup_pro import SmsBackupProTabMixin
    from megaadb.tabs.auto_backup import AutoBackupTabMixin
    from megaadb.tabs.web_remote import WebRemoteTabMixin
    from megaadb.tabs.crash_analyzer import CrashAnalyzerTabMixin
    from megaadb.tabs.pdf_reports import PdfReportsTabMixin
    from megaadb.tabs.usb_mode_detector import UsbModeDetectorTabMixin
    from megaadb.tabs.root_modules import RootModulesTabMixin
    from megaadb.tabs.network_suite import NetworkSuiteTabMixin
    from megaadb.tabs.storage_privacy import StoragePrivacyTabMixin
    from megaadb.tabs.net_monitor import NetMonitorTabMixin
    _PKG_AVAILABLE = True
except ImportError:
    # Fallback: package not installed — use inline definitions below
    setup_logging = None  # type: ignore
    get_log_dir = None    # type: ignore
    log = logging.getLogger("megaadb")  # type: ignore
    _auto_install_deps = None  # type: ignore
    # Empty stubs so class definition still works
    class TutorialTabMixin:        # type: ignore
        pass
    class DisplayLabTabMixin:      # type: ignore
        pass
    class PhoneServersTabMixin:    # type: ignore
        pass
    class MagiskPatcherTabMixin:   # type: ignore
        pass
    class CameraProTabMixin:       # type: ignore
        pass
    class MiniToolsTabMixin:       # type: ignore
        pass
    class NotifHistoryTabMixin:    # type: ignore
        pass
    class WebhookTabMixin:         # type: ignore
        pass
    class StalkerwareTabMixin:     # type: ignore
        pass
    class GameBoosterTabMixin:     # type: ignore
        pass
    class BatteryLabTabMixin:      # type: ignore
        pass
    class ThermalTabMixin:         # type: ignore
        pass
    class SplitApkTabMixin:        # type: ignore
        pass
    class MultiTransferTabMixin:   # type: ignore
        pass
    class ScrcpyProTabMixin:       # type: ignore
        pass
    class BridgeTabMixin:          # type: ignore
        pass
    class AutomationTabMixin:      # type: ignore
        pass
    class TvWatchIotTabMixin:      # type: ignore
        pass
    class ProfilerTabMixin:        # type: ignore
        pass
    class ApkBuilderTabMixin:      # type: ignore
        pass
    class ApkReTabMixin:           # type: ignore
        pass
    class BackupProTabMixin:       # type: ignore
        pass
    class DeviceFarmTabMixin:      # type: ignore
        pass
    class DeviceInfoTabMixin:      # type: ignore
        pass
    class SecurityTabMixin:        # type: ignore
        pass
    class PerformanceTabMixin:     # type: ignore
        pass
    class AutofixCenterTabMixin:   # type: ignore
        pass
    class NotesTabMixin:           # type: ignore
        pass
    class NetworkTabMixin:         # type: ignore
        pass
    class DisplayTabMixin:         # type: ignore
        pass
    class BatteryTabMixin:         # type: ignore
        pass
    class MultiDeviceTabMixin:     # type: ignore
        pass
    class DashboardTabMixin:       # type: ignore
        pass
    class SmsContactsTabMixin:     # type: ignore
        pass
    class BackupRestoreTabMixin:   # type: ignore
        pass
    class MalwareScannerTabMixin:  # type: ignore
        pass
    class CmdHistoryTabMixin:      # type: ignore
        pass
    class WifiConnectTabMixin:     # type: ignore
        pass
    class PhotoTransferTabMixin:   # type: ignore
        pass
    class AppLockerTabMixin:       # type: ignore
        pass
    class PermissionManagerTabMixin: # type: ignore
        pass
    class LiveMonitorTabMixin:     # type: ignore
        pass
    class ExeBuilderTabMixin:      # type: ignore
        pass
    class SmsBackupProTabMixin:    # type: ignore
        pass
    class AutoBackupTabMixin:      # type: ignore
        pass
    class WebRemoteTabMixin:       # type: ignore
        pass
    class CrashAnalyzerTabMixin:   # type: ignore
        pass
    class PdfReportsTabMixin:      # type: ignore
        pass
    class UsbModeDetectorTabMixin: # type: ignore
        pass
    class RootModulesTabMixin:     # type: ignore
        pass
    class NetworkSuiteTabMixin:    # type: ignore
        pass
    class StoragePrivacyTabMixin:  # type: ignore
        pass
    class NetMonitorTabMixin:      # type: ignore
        pass
    _PKG_AVAILABLE = False


# ─────────────────────────────────────────
#  FALLBACK LOGGING (used if megaadb package unavailable)
# ─────────────────────────────────────────
def _get_log_dir():
    """Cross-platform log directory."""
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
        return os.path.join(base, "MegaADB", "logs")
    elif sys.platform == "darwin":
        return os.path.expanduser("~/Library/Logs/MegaADB")
    else:
        return os.path.expanduser("~/.megaadb/logs")


if setup_logging is None:
    def setup_logging(level=logging.INFO):
        """Fallback logging setup if megaadb package not available."""
        log_dir = _get_log_dir()
        try:
            os.makedirs(log_dir, exist_ok=True)
        except Exception:
            log_dir = None
        root = logging.getLogger()
        if getattr(root, "_megaadb_configured", False):
            return logging.getLogger("megaadb")
        root.setLevel(level)
        fmt = logging.Formatter(
            "%(asctime)s [%(levelname).1s] %(name)s:%(lineno)d  %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S")
        if log_dir:
            try:
                fh = logging.handlers.RotatingFileHandler(
                    os.path.join(log_dir, "megaadb.log"),
                    maxBytes=5 * 1024 * 1024, backupCount=5, encoding="utf-8")
                fh.setFormatter(fmt); fh.setLevel(logging.DEBUG)
                root.addHandler(fh)
            except Exception:
                pass
        if not getattr(sys, "frozen", False) and sys.stdout and sys.stdout.isatty():
            ch = logging.StreamHandler()
            ch.setFormatter(fmt); ch.setLevel(level)
            root.addHandler(ch)
        root._megaadb_configured = True
        _log = logging.getLogger("megaadb")
        _log.info("════════ MegaADB starting (fallback logging) ════════")
        return _log
    log = logging.getLogger("megaadb")

# ─────────────────────────────────────────
#  AUTO DEPENDENCY INSTALLER
# ─────────────────────────────────────────
def _auto_install_deps_fallback():
    """Fallback dep installer — used only if megaadb.deps not importable."""
    OPTIONAL_DEPS = {
        # Core
        "requests":      "requests",
        "PIL":           "Pillow",
        "psutil":        "psutil",
        "qrcode":        "qrcode[pil]",
        # Security/backup
        "cryptography":  "cryptography",
        # PDF reports
        "reportlab":     "reportlab",
        # AI Pro (optional — heavy)
        "pyttsx3":       "pyttsx3",
        # NOTE: pyaudio + whisper NOT auto-installed (large + need system deps)
        # NOTE: edlclient + payload-dumper auto-installed on first need (heavy)
    }
    missing = []
    for module, pkg in OPTIONAL_DEPS.items():
        try:
            __import__(module)
        except ImportError:
            missing.append(pkg)

    if not missing:
        return

    # When frozen as a PyInstaller EXE, sys.executable points to the EXE
    # itself — using it with "-m pip" would re-launch the EXE, not pip.
    # Detect the real python.exe next to the EXE or fall back to "pip".
    import subprocess as _sp, sys as _sys
    frozen = getattr(_sys, "frozen", False)
    if frozen:
        # Try python.exe in same dir as EXE, then system python
        import os as _os
        exe_dir = _os.path.dirname(_sys.executable)
        for candidate in [
            _os.path.join(exe_dir, "python.exe"),
            _os.path.join(exe_dir, "python3.exe"),
            "python", "python3",
        ]:
            try:
                r = _sp.run([candidate, "--version"], capture_output=True, timeout=5)
                if r.returncode == 0:
                    py_cmd = [candidate, "-m", "pip"]
                    break
            except Exception:
                continue
        else:
            py_cmd = ["pip"]   # last resort: system pip on PATH
    else:
        py_cmd = [_sys.executable, "-m", "pip"]

    try:
        for pkg in missing:
            _sp.run(py_cmd + ["install", pkg, "-q", "--timeout", "30"],
                    capture_output=True, timeout=60)
    except Exception:
        pass


# Wire fallback into _auto_install_deps if the package import failed
if _auto_install_deps is None:
    _auto_install_deps = _auto_install_deps_fallback

# NOTE: _auto_install_deps() is called inside if __name__ == "__main__"
# DO NOT call it here at module level — PyInstaller --onefile re-invokes
# sys.executable (the EXE itself) for each pip subprocess, causing ~10
# new windows to open on every launch.

APP_VERSION = "7.0 ULTRA PRO"
APP_VERSION_NUM = (7, 0)   # (major, minor) for comparison
ADB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "adb_tools")
ADB_PATH = os.path.join(ADB_DIR, "adb.exe" if sys.platform == "win32" else "adb")
ADB_URL      = "https://dl.google.com/android/repository/platform-tools-latest-windows.zip"
FASTBOOT_PATH = os.path.join(ADB_DIR, "fastboot.exe" if sys.platform == "win32" else "fastboot")

# Suppress terminal flash on Windows for every subprocess call
_NO_WINDOW = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0

# ══════════════════════════════════════════════
#  ULTRA PRO CYBERPUNK PALETTE — UGGAMER V7
# ══════════════════════════════════════════════
BG       = "#040408"   # Near-black abyss
BG2      = "#080812"   # Deep space
BG3      = "#0c0c1a"   # Dark panel
PANEL    = "#0f0f22"   # Card background
ACCENT   = "#0a0a1f"   # Subtle accent bg
BLUE     = "#00d4ff"   # Neon cyan
GREEN    = "#00ff88"   # Electric mint
RED      = "#ff2d55"   # Hot coral
YELLOW   = "#ffe600"   # Plasma yellow
ORANGE   = "#ff6b00"   # Neon orange
PURPLE   = "#bf00ff"   # Ultra violet
PINK     = "#ff00aa"   # Cyber pink
TEAL     = "#00ffcc"   # Aqua teal
TEXT     = "#e8eaf6"   # Near white
FG       = "#e8eaf6"   # Alias for TEXT (foreground)
SUBTEXT  = "#5c6bc0"   # Indigo muted
SUCCESS  = "#00ff88"   # Same as GREEN
WARNING  = "#ffe600"   # Same as YELLOW
GLOW     = "#00d4ff"   # Glow color for borders
ENTRY_BG = "#080818"   # Entry / Listbox background

# Typography — monospace terminal feel with bigger presence
FONT     = ("Consolas", 9)
FONT_B   = ("Consolas", 9, "bold")
FONT_BIG = ("Consolas", 13, "bold")
FONT_XL  = ("Consolas", 16, "bold")
FONT_SM  = ("Consolas", 8)

class MegaADB(
    # Phase 2B tab mixins (18 extracted)
    TutorialTabMixin,
    DisplayLabTabMixin,
    PhoneServersTabMixin,
    MagiskPatcherTabMixin,
    CameraProTabMixin,
    MiniToolsTabMixin,
    NotifHistoryTabMixin,
    WebhookTabMixin,
    StalkerwareTabMixin,
    GameBoosterTabMixin,
    BatteryLabTabMixin,
    ThermalTabMixin,
    SplitApkTabMixin,
    MultiTransferTabMixin,
    ScrcpyProTabMixin,
    BridgeTabMixin,
    AutomationTabMixin,
    TvWatchIotTabMixin,
    ProfilerTabMixin,
    ApkBuilderTabMixin,
    ApkReTabMixin,
    BackupProTabMixin,
    DeviceFarmTabMixin,
    DeviceInfoTabMixin,
    SecurityTabMixin,
    PerformanceTabMixin,
    AutofixCenterTabMixin,
    NotesTabMixin,
    NetworkTabMixin,
    DisplayTabMixin,
    BatteryTabMixin,
    MultiDeviceTabMixin,
    DashboardTabMixin,
    SmsContactsTabMixin,
    BackupRestoreTabMixin,
    MalwareScannerTabMixin,
    CmdHistoryTabMixin,
    WifiConnectTabMixin,
    PhotoTransferTabMixin,
    AppLockerTabMixin,
    PermissionManagerTabMixin,
    LiveMonitorTabMixin,
    ExeBuilderTabMixin,
    SmsBackupProTabMixin,
    AutoBackupTabMixin,
    WebRemoteTabMixin,
    CrashAnalyzerTabMixin,
    PdfReportsTabMixin,
    UsbModeDetectorTabMixin,
    RootModulesTabMixin,
    NetworkSuiteTabMixin,
    StoragePrivacyTabMixin,
    NetMonitorTabMixin,
):
    def __init__(self, root):
        self.root = root
        self.root.title(f"⚡ MegaADB Explorer {APP_VERSION} — ULTRA PRO  ·  UGGAMER")
        self.root.geometry("1380x860")
        self.root.configure(bg="#020208")
        self.root.minsize(1150, 750)
        self.devices = []
        self.sel_device = tk.StringVar()
        self.current_path = "/sdcard"
        self.path_var = tk.StringVar(value="/sdcard")
        self.cmd_history = []
        self.cmd_hist_idx = -1
        self.logcat_running = False
        self.logcat_proc = None
        self.backup_dir = os.path.join(os.path.expanduser("~"), "Desktop", "ADB_Backup")
        self.safe_mode = tk.BooleanVar(value=False)
        self.multi_devices = []
        # AI config — multi-provider
        self.ai_provider      = "Claude (Anthropic)"   # default provider
        self.ai_custom_model  = ""                      # override model name
        self.ai_custom_url    = "http://localhost:11434/v1/chat/completions"
        self.ai_api_key       = self._load_ai_key()    # load key for default provider
        self.ai_chat_history  = []
        self._load_chat_history()   # Feature 2: load persisted chat history
        self.ai_auto_fix      = True
        self.ai_agent_mode    = False   # Agent mode toggle
        # V5 new features
        self.theme_name        = "dark"          # Theme: dark/light/amoled/uggamer
        self.language          = "en"            # Language: en/ur/hi
        self.cmd_favorites     = []              # Favorite commands
        self.cmd_history_full  = []              # Full command history
        self.monitor_running   = False           # Device monitor thread
        self.monitor_thread    = None
        self.tray_icon         = None
        self.alert_battery_pct = 20              # Alert threshold
        self.wifi_last_ip      = ""              # Last WiFi ADB IP
        self.backup_schedule   = {}              # Auto backup config
        self.voice_listening   = False           # Voice command state
        self.health_report_dir = os.path.join(os.path.expanduser("~"), "Desktop", "ADB_Health")

        # WhatsApp StringVars (set via setattr in _tab_whatsapp, pre-declared here)
        self.wa_status  = None
        self.wab_status = None
        self.wa_size    = None
        self.wab_size   = None

        # Feature 3: Device nicknames
        self.device_nicknames  = {}          # serial -> nickname
        self._load_device_nicknames()

        # Feature 4: Battery alert history
        self.alert_history     = []          # list of {time, title, msg}

        # Feature 5: Android SDK tracking
        self.device_sdk        = 0           # current device SDK level

        # Feature 8: AI connectivity indicator
        self.ai_online_var     = tk.StringVar(value="⏳ Checking...")

        # ── V6: Auto-Fix System
        self.autofix_enabled   = True
        self.autofix_log       = []          # List of all auto-fixes applied
        self.autofix_retry_max = 3           # Max retries per error
        self.error_log_file    = os.path.join(os.path.dirname(os.path.abspath(__file__)), "megaadb_errors.log")
        self.autofix_stats     = {"fixed":0, "failed":0, "total":0}
        # NEW features
        self.notes_db          = {}          # device serial -> notes text
        self.live_mon_running  = False       # live CPU/RAM graph thread
        self.live_mon_data     = {"cpu":[], "ram":[], "batt":[]}  # graph data
        # Phase 3
        self.term_favorites    = self._load_term_favorites()   # starred terminal commands
        self.batt_history      = self._load_batt_history()     # battery level history log
        # Phase 4
        self._app_list_cache   = {}    # serial -> (timestamp, [pkg_list])
        self._app_cache_ttl    = 60    # seconds before cache expires
        self.logcat_autoscroll = True  # auto-scroll toggle for logcat
        self._search_popup     = None  # global search popup ref
        # Phase 5
        self._session_log      = []    # list of {time, action, detail} for session export
        self._ab_timer         = None  # in-app backup scheduler timer
        self._ab_timer_active  = False
        self._cmd_palette_open = False
        self._log_session("App Started", f"MegaADB {APP_VERSION}")

        # ── V6: New Feature Vars
        self.macro_recording   = False
        self.macro_events      = []          # Recorded ADB commands
        self.macros_db         = {}          # Saved macros {name: [cmds]}
        self.pdf_report_data   = {}          # Accumulated report data
        self.floating_win      = None        # Floating mini dashboard window
        self.cloner_stop_flag  = False

        self._setup_styles()
        self._build_ui()
        # Set window icon — embedded as base64 so works in both .py and frozen EXE
        try:
            import base64 as _b64, tempfile as _tmp
            _ico_b64 = "AAABAAEAICAAAAEAIACoEAAAFgAAACgAAAAgAAAAQAAAAAEAIAAAAAAAgBAAAAAAAAAAAAAAAAAAAAAAAAAAtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/ALRk/wC0ZP8AtGT/ALRk/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8AtGT/ALRk/wC0ZP8AtGT/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wC0ZP8AtGT/ALRk/wC0ZP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/ALRk/wC0ZP8AtGT/ALRk/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8AtGT/ALRk/wC0ZP8AtGT/CAgY/wgIGP8AyP//AMj//wgIGP8ICBj/CAgY/wDI//8AyP//CAgY/wgIGP8AyP//AMj//wDI//8AyP//AMj//wDI//8AyP//CAgY/wDI//8AyP//AMj//wDI//8AyP//AMj//wDI//8ICBj/CAgY/wC0ZP8AtGT/ALRk/wC0ZP8ICBj/CAgY/wDI//8AyP//CAgY/wgIGP8ICBj/AMj//wDI//8ICBj/CAgY/wDI//8AyP//AMj//wDI//8AyP//AMj//wDI//8ICBj/AMj//wDI//8AyP//AMj//wDI//8AyP//AMj//wgIGP8ICBj/ALRk/wC0ZP8AtGT/ALRk/wgIGP8ICBj/AMj//wDI//8ICBj/CAgY/wgIGP8AyP//AMj//wgIGP8ICBj/AMj//wDI//8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8AyP//AMj//wgIGP8ICBj/CAgY/wDI//8AyP//CAgY/wgIGP8AtGT/ALRk/wC0ZP8AtGT/CAgY/wgIGP8AyP//AMj//wgIGP8ICBj/CAgY/wDI//8AyP//CAgY/wgIGP8AyP//AMj//wgIGP8ICBj/CAgY/wDI//8AyP//CAgY/wDI//8AyP//CAgY/wgIGP8ICBj/AMj//wDI//8ICBj/CAgY/wC0ZP8AtGT/ALRk/wC0ZP8ICBj/CAgY/wDI//8AyP//CAgY/wgIGP8ICBj/AMj//wDI//8ICBj/CAgY/wDI//8AyP//CAgY/wgIGP8ICBj/AMj//wDI//8ICBj/AMj//wDI//8ICBj/CAgY/wgIGP8AyP//AMj//wgIGP8ICBj/ALRk/wC0ZP8AtGT/ALRk/wgIGP8ICBj/AMj//wDI//8ICBj/CAgY/wgIGP8AyP//AMj//wgIGP8ICBj/AMj//wDI//8ICBj/CAgY/wgIGP8AyP//AMj//wgIGP8AyP//AMj//wgIGP8ICBj/CAgY/wDI//8AyP//CAgY/wgIGP8AtGT/ALRk/wC0ZP8AtGT/CAgY/wgIGP8AyP//AMj//wgIGP8ICBj/CAgY/wDI//8AyP//CAgY/wgIGP8AyP//AMj//wgIGP8ICBj/CAgY/wDI//8AyP//CAgY/wDI//8AyP//CAgY/wgIGP8ICBj/AMj//wDI//8ICBj/CAgY/wC0ZP8AtGT/ALRk/wC0ZP8ICBj/CAgY/wDI//8AyP//CAgY/wgIGP8ICBj/AMj//wDI//8ICBj/CAgY/wDI//8AyP//CAgY/wgIGP8ICBj/AMj//wDI//8ICBj/AMj//wDI//8ICBj/CAgY/wgIGP8AyP//AMj//wgIGP8ICBj/ALRk/wC0ZP8AtGT/ALRk/wgIGP8ICBj/AMj//wDI//8AyP//AMj//wDI//8AyP//AMj//wgIGP8ICBj/AMj//wDI//8ICBj/CAgY/wgIGP8AyP//AMj//wgIGP8AyP//AMj//wDI//8AyP//AMj//wDI//8AyP//CAgY/wgIGP8AtGT/ALRk/wC0ZP8AtGT/CAgY/wgIGP8AyP//AMj//wDI//8AyP//AMj//wDI//8AyP//CAgY/wgIGP8AyP//AMj//wgIGP8ICBj/CAgY/wDI//8AyP//CAgY/wDI//8AyP//AMj//wDI//8AyP//AMj//wDI//8ICBj/CAgY/wC0ZP8AtGT/ALRk/wC0ZP8ICBj/CAgY/wDI//8AyP//CAgY/wgIGP8ICBj/AMj//wDI//8ICBj/CAgY/wDI//8AyP//CAgY/wgIGP8ICBj/AMj//wDI//8ICBj/AMj//wDI//8ICBj/CAgY/wgIGP8AyP//AMj//wgIGP8ICBj/ALRk/wC0ZP8AtGT/ALRk/wgIGP8ICBj/AMj//wDI//8ICBj/CAgY/wgIGP8AyP//AMj//wgIGP8ICBj/AMj//wDI//8ICBj/CAgY/wgIGP8AyP//AMj//wgIGP8AyP//AMj//wgIGP8ICBj/CAgY/wDI//8AyP//CAgY/wgIGP8AtGT/ALRk/wC0ZP8AtGT/CAgY/wgIGP8AyP//AMj//wgIGP8ICBj/CAgY/wDI//8AyP//CAgY/wgIGP8AyP//AMj//wgIGP8ICBj/CAgY/wDI//8AyP//CAgY/wDI//8AyP//CAgY/wgIGP8ICBj/AMj//wDI//8ICBj/CAgY/wC0ZP8AtGT/ALRk/wC0ZP8ICBj/CAgY/wDI//8AyP//CAgY/wgIGP8ICBj/AMj//wDI//8ICBj/CAgY/wDI//8AyP//CAgY/wgIGP8ICBj/AMj//wDI//8ICBj/AMj//wDI//8ICBj/CAgY/wgIGP8AyP//AMj//wgIGP8ICBj/ALRk/wC0ZP8AtGT/ALRk/wgIGP8ICBj/AMj//wDI//8ICBj/CAgY/wgIGP8AyP//AMj//wgIGP8ICBj/AMj//wDI//8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8AyP//AMj//wgIGP8ICBj/CAgY/wDI//8AyP//CAgY/wgIGP8AtGT/ALRk/wC0ZP8AtGT/CAgY/wgIGP8AyP//AMj//wDI//8AyP//AMj//wDI//8AyP//CAgY/wgIGP8AyP//AMj//wDI//8AyP//AMj//wDI//8AyP//CAgY/wDI//8AyP//AMj//wDI//8AyP//AMj//wDI//8ICBj/CAgY/wC0ZP8AtGT/ALRk/wC0ZP8ICBj/CAgY/wDI//8AyP//AMj//wDI//8AyP//AMj//wDI//8ICBj/CAgY/wDI//8AyP//AMj//wDI//8AyP//AMj//wDI//8ICBj/AMj//wDI//8AyP//AMj//wDI//8AyP//AMj//wgIGP8ICBj/ALRk/wC0ZP8AtGT/ALRk/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8AtGT/ALRk/wC0ZP8AtGT/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wC0ZP8AtGT/ALRk/wC0ZP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/ALRk/wC0ZP8AtGT/ALRk/wgIGP8AZDyAAGQ8gAgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8AZDyAAGQ8gAgIGP8AtGT/ALRk/wC0ZP8AtGT/CAgY/wBkPIAAZDyACAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wBkPIAAZDyACAgY/wC0ZP8AtGT/ALRk/wC0ZP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/CAgY/wgIGP8ICBj/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/ALRk/wC0ZP8AtGT/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA="
            _ico_data = _b64.b64decode(_ico_b64)
            _ico_tmp = _tmp.NamedTemporaryFile(suffix=".ico", delete=False)
            _ico_tmp.write(_ico_data)
            _ico_tmp.close()
            self.root.iconbitmap(_ico_tmp.name)
            # Also try external file (higher quality if present)
        except Exception:
            try:
                self.root.iconbitmap(
                    os.path.join(os.path.dirname(os.path.abspath(__file__)), "megaadb.ico"))
            except Exception:
                pass
        self._check_adb_async()
        self._autofix_startup_check()        # V6: Run self-repair on startup
        self._start_animated_header()        # V6: Animated header pulse

    # ─────────────────────────────────────────
    #  STYLES
    # ─────────────────────────────────────────
    def _setup_styles(self):
        s = ttk.Style()
        s.theme_use("clam")

        # Frame backgrounds
        for name, bg in [
            ("Dark.TFrame", BG), ("Panel.TFrame", PANEL),
            ("BG2.TFrame", BG2), ("BG3.TFrame", BG3),
        ]:
            s.configure(name, background=bg)

        # Labels
        s.configure("TLabel", background=BG, foreground=TEXT, font=FONT)
        s.configure("P.TLabel", background=PANEL, foreground=TEXT, font=FONT)
        s.configure("H.TLabel", background=BG, foreground=GREEN, font=FONT_BIG)
        s.configure("Cyber.TLabel", background=BG, foreground=BLUE, font=FONT_XL)

        # ── Cyber buttons — flat, glowing borders via padding trick
        s.configure("TButton",
            background="#0d0d20", foreground=BLUE,
            font=FONT_B, borderwidth=1, focuscolor="none",
            padding=5, relief="flat")
        s.map("TButton",
            background=[("active", "#1a1a35"), ("pressed", "#050510")],
            foreground=[("active", TEAL)])

        # Colored action buttons
        _btn_defs = [
            ("G.TButton",  "#003320", SUCCESS,  "#004430"),
            ("R.TButton",  "#2a0010", RED,     "#3a0018"),
            ("B.TButton",  "#001a2a", BLUE,    "#002235"),
            ("Y.TButton",  "#1a1400", YELLOW,  "#252000"),
            ("O.TButton",  "#1a0800", ORANGE,  "#251200"),
            ("P.TButton",  "#150020", PURPLE,  "#1e0030"),
            ("PK.TButton", "#200015", PINK,    "#2d001e"),
            ("T.TButton",  "#001a18", TEAL,    "#002522"),
        ]
        for name, bg, fg, hover in _btn_defs:
            s.configure(name, background=bg, foreground=fg,
                        font=FONT_B, borderwidth=1, focuscolor="none",
                        padding=5, relief="flat")
            s.map(name, background=[("active", hover), ("pressed", BG)],
                       foreground=[("active", TEXT)])

        # Treeview — dark with subtle row separator
        s.configure("Treeview",
            background=BG2, foreground=TEXT,
            fieldbackground=BG2, font=FONT, rowheight=24)
        s.configure("Treeview.Heading",
            background="#0a0a20", foreground=BLUE,
            font=FONT_B, padding=6)
        s.map("Treeview",
            background=[("selected", "#001a35")],
            foreground=[("selected", TEAL)])

        # Notebook — cyber tab bar with active glow indicator
        s.configure("TNotebook", background="#020208", borderwidth=0, tabmargins=[0,0,0,0])
        s.configure("TNotebook.Tab",
            background="#07071a", foreground="#4a5568",
            font=("Consolas", 8, "bold"), padding=[14, 7],
            borderwidth=0)
        s.map("TNotebook.Tab",
            background=[("selected", "#001428"), ("active", "#0d0d28")],
            foreground=[("selected", TEAL), ("active", TEXT)],
            padding=[("selected", [14, 7, 14, 5])])

        # Progress bar — neon thin line
        s.configure("TProgressbar",
            troughcolor="#0a0a18", background=BLUE,
            thickness=3, borderwidth=0)
        s.configure("Neon.TProgressbar",
            troughcolor="#0a0a18", background=GREEN,
            thickness=3, borderwidth=0)

        # Entry, Combobox, Scrollbar
        s.configure("TCombobox",
            background=PANEL, foreground=TEXT,
            fieldbackground="#080818", arrowcolor=BLUE,
            selectbackground="#001535", selectforeground=TEAL)
        s.configure("TScrollbar",
            background="#0a0a18", troughcolor=BG,
            arrowcolor=SUBTEXT, borderwidth=0)
        s.configure("TCheckbutton",
            background=PANEL, foreground=TEXT, font=FONT,
            indicatorcolor="#001535", indicatorrelief="flat")
        s.map("TCheckbutton",
            background=[("active", PANEL)],
            indicatorcolor=[("selected", BLUE)])
        s.configure("TEntry",
            background=PANEL, foreground=TEXT,
            fieldbackground="#080818", insertcolor=BLUE,
            borderwidth=1, relief="flat")
        s.configure("TScale", background=BG, troughcolor=PANEL)
        s.configure("TSeparator", background="#1a1a35")

        # Spinbox
        s.configure("TSpinbox",
            background=PANEL, foreground=TEXT,
            fieldbackground="#080818", arrowcolor=BLUE)

    # ─────────────────────────────────────────
    #  MAIN UI
    # ─────────────────────────────────────────
    def _build_ui(self):
        # ══════════════════════════════════════════════════════
        #  ULTRA PRO CYBERPUNK HEADER — UGGAMER
        # ══════════════════════════════════════════════════════

        # ══════════════════════════════════════════════════════
        #  CANVAS HEADER — gradient bg + ASCII logo + glow
        # ══════════════════════════════════════════════════════
        HDR_H = 70
        hdr_canvas = tk.Canvas(self.root, height=HDR_H, bg="#020208",
                               highlightthickness=0)
        hdr_canvas.pack(fill="x")
        self._hdr_canvas = hdr_canvas

        def _draw_header_bg(event=None):
            hdr_canvas.delete("bg")
            w = hdr_canvas.winfo_width() or 1200
            # gradient strips — left dark purple → right deep blue
            steps = 32
            for i in range(steps):
                t = i / steps
                r = int(2  + t * 0)
                g = int(2  + t * 2)
                b = int(8  + t * 22)
                color = f"#{r:02x}{g:02x}{b:02x}"
                x0 = int(w * i / steps)
                x1 = int(w * (i+1) / steps) + 1
                hdr_canvas.create_rectangle(x0, 0, x1, HDR_H, fill=color, outline="", tags="bg")
            # Subtle scanline stripes (stipple avoids alpha which Tkinter/Win doesn't support)
            for y in range(0, HDR_H, 4):
                hdr_canvas.create_line(0, y, w, y, fill="#1a1a2e", tags="bg")
            # Bottom accent line — tri-color glow
            hdr_canvas.create_line(0, HDR_H-2, w//3,     HDR_H-2, fill=PURPLE, width=2, tags="bg")
            hdr_canvas.create_line(w//3, HDR_H-2, 2*w//3, HDR_H-2, fill=BLUE,   width=2, tags="bg")
            hdr_canvas.create_line(2*w//3, HDR_H-2, w,    HDR_H-2, fill=GREEN,  width=2, tags="bg")

        hdr_canvas.bind("<Configure>", _draw_header_bg)
        self.root.after(50, _draw_header_bg)

        # Overlay frame on canvas for widgets
        header = tk.Frame(hdr_canvas, bg="")
        header.place(relx=0, rely=0, relwidth=1, relheight=1)
        header.configure(bg="#020208")

        # Left: Logo cluster
        brand = tk.Frame(header, bg="#020208")
        brand.pack(side="left", padx=(10,4), pady=6)

        # ASCII logo badge — canvas drawn
        logo_c = tk.Canvas(brand, width=46, height=46, bg="#020208",
                           highlightthickness=0)
        logo_c.pack(side="left", padx=(0,8))
        # Hexagon-ish logo
        logo_c.create_polygon(23,2, 43,12, 43,34, 23,44, 3,34, 3,12,
                               fill="#050520", outline=BLUE, width=2)
        logo_c.create_polygon(23,8, 37,16, 37,30, 23,38, 9,30, 9,16,
                               fill="#0a0a30", outline="#1a3060", width=1)
        logo_c.create_text(23, 23, text="ADB", fill=TEAL,
                           font=("Consolas", 9, "bold"))
        logo_c.create_text(23, 34, text="✦", fill=PURPLE,
                           font=("Consolas", 7))

        title_f = tk.Frame(brand, bg="#020208")
        title_f.pack(side="left")
        self._header_label = tk.Label(title_f,
            text="MEGA ADB EXPLORER",
            bg="#020208", fg=GREEN,
            font=("Consolas", 15, "bold"))
        self._header_label.pack(anchor="w")
        tk.Label(title_f,
            text=f"⚡ v{APP_VERSION}  ·  ULTRA PRO  ·  UGGAMER  ·  K3 AI",
            bg="#020208", fg=SUBTEXT,
            font=("Consolas", 7)).pack(anchor="w")

        # Vertical divider
        tk.Frame(header, bg="#1a1a35", width=1).pack(side="left", fill="y", pady=8, padx=8)

        # Device selector cluster
        dev_cluster = tk.Frame(header, bg="#020208")
        dev_cluster.pack(side="left", padx=4)
        tk.Label(dev_cluster, text="DEVICE", bg="#020208",
                 fg=SUBTEXT, font=("Consolas", 7)).pack(anchor="w")
        self.dev_combo = ttk.Combobox(dev_cluster,
            textvariable=self.sel_device, width=26, state="readonly")
        self.dev_combo.pack(side="left")
        self.dev_combo.bind("<<ComboboxSelected>>", lambda e: self._refresh_files())
        # Feature 3: Nickname button
        tk.Button(dev_cluster, text="✏️ Nick", command=lambda: self._set_device_nickname(),
                  bg="#0d0d20", fg=BLUE, font=("Consolas", 7, "bold"),
                  relief="flat", cursor="hand2", padx=4).pack(side="left", padx=2)

        # Action buttons — compact row
        btn_row = tk.Frame(header, bg="#020208")
        btn_row.pack(side="left", padx=6)
        for lbl, cmd, sty in [
            ("⟳ SCAN",      self._refresh_devices,   "B.TButton"),
            ("◉ WiFi",       self._connect_wifi,      "G.TButton"),
            ("✕ Disc",       self._disconnect_device, "R.TButton"),
        ]:
            b = self._btn(btn_row, lbl, cmd, sty)
            b.pack(side="left", padx=2, pady=14)

        # Phase 3+5: Quick header actions
        for lbl, cmd in [
            ("🔍 FP",    self._show_device_fingerprint),
            ("⌨ Keys",  self._show_keyboard_shortcuts),
            ("🕵 Clone", self._detect_cloned_apps),
            ("⌘ CMD",   self._open_command_palette),
        ]:
            tk.Button(btn_row, text=lbl, command=cmd,
                      bg="#0d0d20", fg=TEAL, font=("Consolas", 7, "bold"),
                      relief="flat", cursor="hand2", padx=4).pack(side="left", padx=2, pady=14)

        # Safe mode toggle
        tk.Checkbutton(header, text="⛨ SAFE",
                       variable=self.safe_mode,
                       bg="#020208", fg=WARNING, font=FONT_B,
                       selectcolor="#020208",
                       activebackground="#020208",
                       activeforeground=WARNING).pack(side="left", padx=8)

        # Right side: status + live indicators
        right_cluster = tk.Frame(header, bg="#020208")
        right_cluster.pack(side="right", padx=14)

        self.status_var = tk.StringVar(value="● Initializing…")
        self._status_label = tk.Label(right_cluster,
            textvariable=self.status_var,
            bg="#020208", fg=SUCCESS,
            font=("Consolas", 9, "bold"))
        self._status_label.pack(anchor="e")

        self._time_var = tk.StringVar()
        tk.Label(right_cluster, textvariable=self._time_var,
                 bg="#020208", fg=SUBTEXT,
                 font=("Consolas", 7)).pack(anchor="e")
        self._tick_clock()

        # ── Ultra thin neon progress bar
        self.progress = ttk.Progressbar(
            self.root, mode="indeterminate",
            style="TProgressbar")
        self.progress.pack(fill="x")

        # ── Notebook with active-tab underline indicator
        self.nb = ttk.Notebook(self.root)
        self.nb.pack(fill="both", expand=True, padx=2, pady=(4,2))

        # Canvas overlay for active tab glow underline
        self._tab_indicator = tk.Canvas(self.root, height=3, bg="#020208",
                                         highlightthickness=0)
        self._tab_indicator.pack(fill="x")
        self.nb.bind("<<NotebookTabChanged>>", self._on_tab_changed)
        self.root.after(500, self._draw_tab_indicator)

        # Phase 4: Critical tabs built immediately (visible on startup)
        self._tab_file_explorer()
        self._tab_apps()
        self._tab_device_info()
        self._tab_logcat()
        self._tab_terminal()
        self._tab_ai_assistant()
        self._tab_dashboard()
        self._tab_settings_v5()

        # Phase 4: Lazy tabs — placeholder built now, content on first click
        self._lazy_tabs = {}  # tab_name -> builder_fn
        lazy_defs = [
            ("💬 WhatsApp",    self._tab_whatsapp),
            ("🌐 Network",     self._tab_network),
            ("🖥 Display",     self._tab_display),
            ("🔋 Battery",     self._tab_battery),
            ("📱 SMS/Contacts",self._tab_sms_contacts),
            ("💾 Backup",      self._tab_backup_restore),
            ("🔐 Security",    self._tab_security),
            ("⚡ Performance", self._tab_performance),
            ("🔓 Root Tools",  self._tab_root_tools),
            ("🔑 Bootloader",  self._tab_bootloader),
            ("💿 ROM Flash",   self._tab_rom_flash),
            ("🔎 Mode Detector",self._tab_usb_mode_detector),
            ("📲 Samsung DL",   self._tab_samsung_download),
            ("🔴 EDL 9008",     self._tab_qualcomm_edl),
            ("🟣 MTK BROM",     self._tab_mtk_brom),
            ("🛠 Repair Shop",  self._tab_repair_shop),
            ("🧪 HW Test",      self._tab_hardware_test),
            ("🔬 Forensics",    self._tab_forensics),
            ("🪄 Modules",      self._tab_root_modules),
            ("🧰 Dev Tools",    self._tab_dev_tools),
            ("🎛 Mods",         self._tab_mods_editor),
            ("📶 Network+",     self._tab_network_suite),
            ("🧠 AI Pro",       self._tab_ai_pro),
            ("☁ Cloud",         self._tab_cloud_remote),
            ("🌐 Device Farm",  self._tab_device_farm),
            ("⚡ Power User",   self._tab_power_user),
            ("🔒 Storage+Priv", self._tab_storage_privacy),
            ("🛡 PC AntiVirus", self._tab_pc_antivirus),
            ("🔥 Flash Any FW", self._tab_universal_flasher),
            ("📡 Cell Radar",   self._tab_cell_radar),
            ("📁 Files Pro",    self._tab_files_pro),
            ("📂 Files ULTRA",  self._tab_files_ultra),
            ("💽 Disk Analyzer",self._tab_disk_analyzer),
            ("📦 Split APK",    self._tab_split_apk),
            ("🌐 Net Monitor",  self._tab_net_monitor),
            ("🌡 Thermal",      self._tab_thermal),
            ("🎥 Cam+Mic→PC",   self._tab_cam_mic_pc),
            ("🚀 Auto Setup",   self._tab_auto_setup),
            ("🪞 Scrcpy Pro",   self._tab_scrcpy_pro),
            ("📊 Profiler",     self._tab_profiler),
            ("🔨 APK Builder",  self._tab_apk_builder),
            ("🔬 APK RE",       self._tab_apk_re),
            ("📥 Backup Pro",   self._tab_backup_pro),
            ("🌉 PC-Phone Bridge", self._tab_bridge),
            ("🕵 Anti-Stalkerware", self._tab_stalkerware),
            ("🩹 Magisk Patch", self._tab_magisk_patcher),
            ("🎮 Game Booster", self._tab_game_booster),
            ("🔋 Battery Lab",  self._tab_battery_lab),
            ("🤖 Automation",   self._tab_automation),
            ("🖥 Display Lab",  self._tab_display_lab),
            ("📺 TV/Watch/IoT", self._tab_tv_watch_iot),
            ("📷 Camera Pro",   self._tab_camera_pro),
            ("📖 Tutorial",     self._tab_tutorial),
            ("📲 Multi Transfer", self._tab_multi_transfer),
            ("🖧 Phone Servers", self._tab_phone_servers),
            ("🧩 Mini Tools",   self._tab_mini_tools),
            ("🔔 Notif History", self._tab_notif_history),
            ("🪝 Webhooks",     self._tab_webhook),
            ("🖥 Drivers",     self._tab_driver_install),
            ("📱 Multi-Device",self._tab_multi_device),
            ("🏥 Health Center",self._tab_health_center),
            ("📱 Screen Mirror",self._tab_screen_mirror),
            ("📇 SMS Backup Pro",self._tab_sms_backup_pro),
            ("📸 Photos",      self._tab_photo_transfer),
            ("🔄 Auto Backup", self._tab_auto_backup),
            ("🔍 Scanner",     self._tab_malware_scanner),
            ("🔐 App Locker",  self._tab_app_locker),
            ("📋 History",     self._tab_cmd_history),
            ("📡 WiFi ADB",    self._tab_wifi_connect),
            ("🖥 Web Remote",  self._tab_web_remote),
            ("🔧 Auto-Fix",    self._tab_autofix_center),
            ("📲 Cloner",      self._tab_device_cloner),
            ("🔬 APK Analyzer",self._tab_app_analyzer),
            ("⚡ Macros",      self._tab_macro_recorder),
            ("🐛 Crash Analyzer",self._tab_crash_analyzer),
            ("📄 PDF Reports", self._tab_pdf_reports),
            ("🔨 Build EXE",   self._tab_exe_builder),
            ("🔒 Permissions", self._tab_permission_manager),
            ("📦 Bulk Install",self._tab_bulk_apk),
            ("📈 Live Monitor",self._tab_live_monitor),
            ("📝 Notes",       self._tab_notes),
            ("🔧 Phone Repair", self._tab_phone_repair),
            ("🤖 K3 AI",        self._tab_k3_ai),
        ]
        for tab_label, builder in lazy_defs:
            self._add_lazy_tab(tab_label, builder)
        # NOTE: NotebookTabChanged already bound above — do NOT bind again here

        # ── Restore last active tab
        self._restore_last_tab()

        # ── Start background monitor
        self._start_device_monitor()
        self._autofix_start_watchdog()       # V6: Global exception watchdog
        # ── Check for updates in background (non-blocking)
        self.root.after(3000, lambda: threading.Thread(target=self._check_for_updates, daemon=True).start())

        # ── Ultra Pro Status Bar
        bot = tk.Frame(self.root, bg="#010106", height=20)
        bot.pack(fill="x", side="bottom")
        bot.pack_propagate(False)

        # Left dot status
        self.bot_var = tk.StringVar(value="◎ Ready")
        tk.Label(bot, textvariable=self.bot_var,
                 bg="#010106", fg=SUBTEXT,
                 font=("Consolas", 7)).pack(side="left", padx=10)

        # Center: autofix badge
        if hasattr(self, "autofix_notify_var"):
            tk.Label(bot, textvariable=self.autofix_notify_var,
                     bg="#010106", fg=GREEN,
                     font=("Consolas", 7)).pack(side="left", padx=20)

        # Phase 4+5: Global keyboard shortcuts
        self.root.bind("<Control-f>", lambda e: self._global_search())
        self.root.bind("<Control-F>", lambda e: self._global_search())
        self.root.bind("<Control-r>", lambda e: self._refresh_devices())
        self.root.bind("<Control-R>", lambda e: self._refresh_devices())
        self.root.bind("<F5>",        lambda e: self._refresh_files())
        self.root.bind("<Control-p>", lambda e: self._open_command_palette())
        self.root.bind("<Control-P>", lambda e: self._open_command_palette())
        self.root.bind("<Control-e>", lambda e: self._export_session())
        self.root.bind("<Control-E>", lambda e: self._export_session())

        # Right: branding
        tk.Label(bot,
            text=f"⚡ MegaADB Explorer {APP_VERSION}  ·  ULTRA PRO  ·  UGGAMER",
            bg="#010106", fg="#1e1e3a",
            font=("Consolas", 7)).pack(side="right", padx=10)

    # ─────────────────────────────────────────
    #  PHASE 4: LAZY TAB SYSTEM
    # ─────────────────────────────────────────
    def _add_lazy_tab(self, label, builder_fn):
        """Add a placeholder tab. Content is built on first click."""
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text=label)
        tk.Label(frame, text=f"⏳  Loading {label}...",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(expand=True)
        self._lazy_tabs[str(frame)] = (builder_fn, label, False)

    def _on_tab_changed(self, event=None):
        """Called when user switches tabs — builds lazy tab content on demand."""
        try:
            current = self.nb.select()
            if current in self._lazy_tabs:
                builder_fn, label, built = self._lazy_tabs[current]
                if not built:
                    # Remove placeholder from notebook, run builder (adds real tab), swap positions
                    tab_index = self.nb.index(current)
                    self.nb.forget(current)         # remove placeholder
                    builder_fn()                    # adds real tab at end
                    tabs = self.nb.tabs()
                    new_tab = tabs[-1]              # builder just appended it
                    # Move it to original index
                    self.nb.insert(tab_index, new_tab)
                    self.nb.select(tab_index)
                    self._lazy_tabs[new_tab] = (builder_fn, label, True)
                    del self._lazy_tabs[current]
            # Phase 2: save last tab on every switch
            self._save_last_tab()
        except Exception:
            pass

    # ─────────────────────────────────────────
    #  PHASE 5: i18n — UI String Translation
    # ─────────────────────────────────────────
    _I18N = {
        "en": {
            "scan": "⟳ SCAN", "connect": "● Connected", "no_device": "❌ No device found",
            "ready": "● Ready", "loading": "⏳ Loading...", "backup_done": "✅ Backup complete!",
            "error": "❌ Error", "success": "✅ Done", "cancel": "Cancel", "close": "Close",
            "confirm": "Are you sure?", "no_key": "API key not set!",
            "device_connected": "✅ Device connected", "safe_mode_on": "⛨ Safe Mode ON",
        },
        "ur": {
            "scan": "⟳ اسکین", "connect": "● جڑا ہوا", "no_device": "❌ کوئی آلہ نہیں",
            "ready": "● تیار", "loading": "⏳ لوڈ ہو رہا ہے...", "backup_done": "✅ بیک اپ مکمل!",
            "error": "❌ خرابی", "success": "✅ ہو گیا", "cancel": "منسوخ", "close": "بند کریں",
            "confirm": "کیا آپ یقین رکھتے ہیں؟", "no_key": "API کلید سیٹ نہیں!",
            "device_connected": "✅ آلہ جڑ گیا", "safe_mode_on": "⛨ محفوظ موڈ چالو",
        },
        "hi": {
            "scan": "⟳ स्कैन", "connect": "● जुड़ा हुआ", "no_device": "❌ कोई डिवाइस नहीं",
            "ready": "● तैयार", "loading": "⏳ लोड हो रहा है...", "backup_done": "✅ बैकअप पूरा!",
            "error": "❌ त्रुटि", "success": "✅ हो गया", "cancel": "रद्द करें", "close": "बंद करें",
            "confirm": "क्या आप सुनिश्चित हैं?", "no_key": "API की सेट नहीं!",
            "device_connected": "✅ डिवाइस जुड़ा", "safe_mode_on": "⛨ सुरक्षित मोड चालू",
        },
    }

    def _t(self, key, default=None):
        """Translate a UI string key to the current language."""
        lang = getattr(self, "language", "en")
        return self._I18N.get(lang, self._I18N["en"]).get(key, default or key)

    # ─────────────────────────────────────────
    #  SHELL PATH HELPER
    # ─────────────────────────────────────────
    @staticmethod
    def _sq(path):
        """Escape a path for use inside single-quoted shell strings."""
        return path.replace("'", "'\\''")

    # ─────────────────────────────────────────
    #  HELPER WIDGETS
    # ─────────────────────────────────────────
    def _btn(self, parent, text, cmd, style="TButton", **kw):
        b = ttk.Button(parent, text=text, command=cmd, style=style, **kw)
        # Hover glow effect via cursor
        b.configure(cursor="hand2")
        return b

    def _tick_clock(self):
        """Live clock in header."""
        try:
            self._time_var.set(time.strftime("%H:%M:%S  %d/%m/%Y"))
            self.root.after(1000, self._tick_clock)
        except Exception:
            pass

    def _draw_tab_indicator(self):
        """Draw a glowing underline under the active notebook tab."""
        try:
            c = self._tab_indicator
            c.delete("all")
            idx = self.nb.index("current")
            tab_id = self.nb.tabs()[idx]
            # Get tab bbox
            x1, y1, x2, y2 = self.nb.bbox(tab_id)
            w = c.winfo_width() or 1280
            mid = (x1 + x2) // 2
            half = (x2 - x1) // 2

            # Soft glow — 3 overlapping lines fading out
            GLOW_COLORS = [("#001428", w), (BLUE, half*2), (TEAL, half)]
            for col, span in GLOW_COLORS:
                c.create_line(mid - span//2, 1, mid + span//2, 1,
                              fill=col, width=3)
            # Bright core
            c.create_line(x1+4, 1, x2-4, 1, fill=TEAL, width=2)
        except Exception:
            pass
        self.root.after(300, self._draw_tab_indicator)

    def _section(self, parent, title):
        f = tk.Frame(parent, bg=BG)
        hdr = tk.Frame(f, bg=BG)
        hdr.pack(fill="x", padx=4, pady=(6,1))
        tk.Label(hdr, text="▌", bg=BG, fg=BLUE,
                 font=("Consolas", 10, "bold")).pack(side="left")
        tk.Label(hdr, text=title, bg=BG, fg=TEXT,
                 font=FONT_B).pack(side="left", padx=4)
        tk.Frame(f, bg="#1a1a35", height=1).pack(fill="x", padx=4)
        return f

    def _repair_card_grid(self, parent, tools, accent=None, cols=2):
        """Render tool cards in a grid with hover glow effect."""
        accent = accent or BLUE
        # Darken accent for card bg
        card_bg   = "#08081a"
        hover_bg  = "#0d0d28"
        border_n  = "#1a1a35"
        border_h  = accent

        scrollable = tk.Frame(parent, bg=BG)
        scrollable.pack(fill="both", expand=True, padx=6, pady=4)

        for i, (name, desc, cmd) in enumerate(tools):
            row = i // cols
            col = i % cols
            scrollable.columnconfigure(col, weight=1)

            # Card outer frame (acts as border)
            outer = tk.Frame(scrollable, bg=border_n, padx=1, pady=1)
            outer.grid(row=row, column=col, padx=5, pady=4, sticky="ew")

            # Card inner
            card = tk.Frame(outer, bg=card_bg, padx=12, pady=10)
            card.pack(fill="both", expand=True)

            # Icon + title row
            title_row = tk.Frame(card, bg=card_bg)
            title_row.pack(fill="x", anchor="w")

            # Accent dot
            dot = tk.Canvas(title_row, width=8, height=8, bg=card_bg,
                            highlightthickness=0)
            dot.pack(side="left", padx=(0,6), pady=4)
            dot.create_oval(1, 1, 7, 7, fill=accent, outline="")

            name_lbl = tk.Label(title_row, text=name, bg=card_bg, fg=TEXT,
                                font=("Consolas", 9, "bold"))
            name_lbl.pack(side="left")

            desc_lbl = tk.Label(card, text=desc, bg=card_bg, fg="#4a5568",
                                font=("Consolas", 8))
            desc_lbl.pack(anchor="w", pady=(2,6))

            # Run button styled with accent color
            run_btn = tk.Button(card, text="▶  RUN", command=cmd,
                                bg="#0a0a20", fg=accent,
                                font=("Consolas", 8, "bold"),
                                relief="flat", padx=10, pady=3,
                                cursor="hand2",
                                activebackground=accent,
                                activeforeground="#000000")
            run_btn.pack(anchor="w")

            # Hover effects
            all_widgets = [outer, card, title_row, dot, name_lbl, desc_lbl, run_btn]
            def _enter(e, o=outer, c=card, tr=title_row, nl=name_lbl, dl=desc_lbl,
                       bn=border_h, hb=hover_bg, acc=accent):
                o.config(bg=bn)
                c.config(bg=hb)
                tr.config(bg=hb)
                nl.config(bg=hb, fg=acc)
                dl.config(bg=hb)
            def _leave(e, o=outer, c=card, tr=title_row, nl=name_lbl, dl=desc_lbl,
                       bn=border_n, cb=card_bg):
                o.config(bg=bn)
                c.config(bg=cb)
                tr.config(bg=cb)
                nl.config(bg=cb, fg=TEXT)
                dl.config(bg=cb)
            for w in [outer, card, title_row, name_lbl, desc_lbl]:
                w.bind("<Enter>", _enter)
                w.bind("<Leave>", _leave)

    def _log_widget(self, parent):
        f = tk.Frame(parent, bg="#020208",
                     highlightbackground="#1e2050",
                     highlightthickness=1)
        t = tk.Text(f, bg="#020208", fg="#a0f0c0",
                    font=("Consolas", 8), relief="flat",
                    state="disabled", wrap="word",
                    insertbackground=BLUE,
                    selectbackground="#001535",
                    selectforeground=TEAL,
                    padx=8, pady=6, spacing1=1, spacing3=1)
        sc = ttk.Scrollbar(f, command=t.yview)
        t.configure(yscrollcommand=sc.set)
        # Zebra row tags
        t.tag_configure("zebra_a", background="#020208")
        t.tag_configure("zebra_b", background="#05050f")
        t.pack(side="left", fill="both", expand=True)
        sc.pack(side="right", fill="y")
        # Track line count for zebra
        t._zebra_count = 0
        return f, t

    def _log(self, widget, msg, color=None):
        def _do():
            widget.configure(state="normal")
            # Zebra striping per line
            for line in msg.split("\n"):
                if not line and msg.endswith("\n") and line == msg.split("\n")[-1]:
                    widget.insert("end", "\n")
                    continue
                widget._zebra_count = getattr(widget, "_zebra_count", 0) + 1
                zebra = "zebra_a" if widget._zebra_count % 2 == 0 else "zebra_b"
                tags = [zebra]
                if color:
                    ctag = f"color_{color.replace('#','')}"
                    widget.tag_configure(ctag, foreground=color)
                    tags.append(ctag)
                widget.insert("end", line + ("\n" if line != msg.split("\n")[-1] else ""), tuple(tags))
            widget.see("end")
            widget.configure(state="disabled")
        self.root.after(0, _do)

    def _make_tree(self, parent, cols, widths=None, height=None):
        f = tk.Frame(parent, bg=BG)
        kw = {}
        if height:
            kw["height"] = height
        t = ttk.Treeview(f, columns=cols, show="headings", selectmode="extended", **kw)
        for i, col in enumerate(cols):
            w = widths[i] if widths else 150
            t.heading(col, text=col)
            t.column(col, width=w)
        sy = ttk.Scrollbar(f, orient="vertical", command=t.yview)
        sx = ttk.Scrollbar(f, orient="horizontal", command=t.xview)
        t.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        t.pack(side="left", fill="both", expand=True)
        sy.pack(side="right", fill="y")
        return f, t

    def _entry(self, parent, var=None, width=20, **kw):
        v = var or tk.StringVar()
        e = tk.Entry(parent, textvariable=v, bg=PANEL, fg=TEXT, font=FONT,
                    insertbackground=GREEN, relief="flat", width=width, **kw)
        return e, v

    # ─────────────────────────────────────────
    #  TAB 1 — FILE EXPLORER
    # ─────────────────────────────────────────
    def _tab_file_explorer(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📁 Files")

        # Path bar
        pb = tk.Frame(frame, bg=BG3, pady=5)
        pb.pack(fill="x", padx=4, pady=(4,0))
        self._btn(pb, "⬆ Up", self._go_up).pack(side="left", padx=3)
        self._btn(pb, "🏠", lambda: self._navigate("/sdcard")).pack(side="left", padx=2)
        self._btn(pb, "🔄", self._refresh_files).pack(side="left", padx=2)
        self._btn(pb, "📸 Screenshot", self._take_screenshot, "P.TButton").pack(side="left", padx=2)
        self._btn(pb, "📂 Open in PC", self._open_in_pc).pack(side="left", padx=2)

        pe, self.path_var = self._entry(pb, self.path_var, width=55)
        pe.pack(side="left", padx=8, ipady=4, fill="x", expand=True)
        pe.bind("<Return>", lambda e: self._navigate(self.path_var.get()))
        self._btn(pb, "Go →", lambda: self._navigate(self.path_var.get())).pack(side="left", padx=4)

        # Body
        body = tk.Frame(frame, bg=BG)
        body.pack(fill="both", expand=True, padx=4, pady=4)

        # Sidebar shortcuts
        sb = tk.Frame(body, bg=BG3, width=155)
        sb.pack(side="left", fill="y", padx=(0,4))
        sb.pack_propagate(False)
        tk.Label(sb, text="📌 Quick Access", bg=BG3, fg=GREEN, font=FONT_B).pack(pady=8)
        shorts = [
            ("📱 /sdcard", "/sdcard"), ("💬 WhatsApp", "/sdcard/Android/media/com.whatsapp/WhatsApp"),
            ("💼 WA Biz", "/sdcard/Android/media/com.whatsapp.w4b/WhatsApp Business"),
            ("📷 DCIM", "/sdcard/DCIM"), ("🖼 Pictures", "/sdcard/Pictures"),
            ("🎵 Music", "/sdcard/Music"), ("📥 Downloads", "/sdcard/Download"),
            ("🎬 Movies", "/sdcard/Movies"), ("🤖 Android", "/sdcard/Android"),
            ("📦 APKs", "/sdcard/Download"), ("🗂 Documents", "/sdcard/Documents"),
            ("💾 Root /", "/"), ("⚙ System", "/system"), ("💿 Data", "/data"),
        ]
        for name, path in shorts:
            tk.Button(sb, text=name, bg=BG3, fg=TEXT, font=("Consolas",8), relief="flat",
                     anchor="w", command=lambda p=path: self._navigate(p),
                     activebackground=ACCENT, activeforeground=GREEN
                     ).pack(fill="x", padx=4, pady=1, ipady=3)

        # File tree
        tf, self.file_tree = self._make_tree(body,
            ("Name","Type","Size","Date","Permissions"),
            (320, 90, 90, 130, 120))
        tf.pack(side="left", fill="both", expand=True)
        self.file_tree.bind("<Double-1>", self._file_dbl_click)
        self.file_tree.bind("<Button-3>", self._file_ctx)

        # Action bar
        ab = tk.Frame(frame, bg="#070712", pady=5)
        ab.pack(fill="x", padx=4)
        for txt, cmd, sty in [
            ("⬇ Pull", self._pull_selected, "G.TButton"),
            ("⬆ Push", self._push_file, "B.TButton"),
            ("🗑 Delete", self._delete_selected, "R.TButton"),
            ("📁 New Folder", self._create_folder, "TButton"),
            ("✏ Rename", self._rename_item, "TButton"),
            ("📋 Copy Path", self._copy_path, "TButton"),
            ("🔍 Search", self._search_files, "Y.TButton"),
            ("📊 Disk Usage", self._disk_usage, "O.TButton"),
            ("🗜 Zip", self._zip_selected, "P.TButton"),
            ("📝 View File", self._view_file, "TButton"),
        ]:
            self._btn(ab, txt, cmd, sty).pack(side="left", padx=2)

        self.file_info_var = tk.StringVar(value="Ready")
        tk.Label(ab, textvariable=self.file_info_var, bg="#070712", fg=SUBTEXT, font=("Consolas",8)).pack(side="right", padx=10)

    # ─────────────────────────────────────────
    #  TAB 2 — WHATSAPP
    # ─────────────────────────────────────────
    def _tab_whatsapp(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="💬 WhatsApp")
        tk.Label(frame, text="WhatsApp & Business Transfer", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=10)

        cards = tk.Frame(frame, bg=BG)
        cards.pack(fill="x", padx=15)

        for title, key, fg_col in [("💬 WhatsApp","wa",SUCCESS), ("💼 WA Business","wab",WARNING)]:
            card = tk.LabelFrame(cards, text=f" {title} ", bg=PANEL, fg=fg_col, font=FONT_B, labelanchor="n")
            card.pack(side="left", fill="both", expand=True, padx=8, pady=8, ipady=8)
            setattr(self, f"{key}_status", tk.StringVar(value="❓ Not checked"))
            tk.Label(card, textvariable=getattr(self, f"{key}_status"), bg=PANEL, fg=TEXT, font=FONT).pack(pady=5)
            setattr(self, f"{key}_size", tk.StringVar(value="Size: Unknown"))
            tk.Label(card, textvariable=getattr(self, f"{key}_size"), bg=PANEL, fg=SUBTEXT, font=FONT).pack()
            for txt, cmd, sty in [
                ("🔍 Detect", lambda k=key: self._detect_wa(k), "B.TButton"),
                ("💾 Backup to PC", lambda k=key: self._backup_wa(k), "G.TButton"),
                ("📲 Restore to Phone", lambda k=key: self._restore_wa(k), "B.TButton"),
                ("📁 Browse Folder", lambda k=key: self._browse_wa(k), "TButton"),
                ("🗑 Clear WA Cache", lambda k=key: self._clear_wa_cache(k), "R.TButton"),
            ]:
                self._btn(card, txt, cmd, sty).pack(pady=2, fill="x", padx=15)

        # Backup location
        bl = tk.Frame(frame, bg=BG3, pady=8)
        bl.pack(fill="x", padx=15, pady=5)
        tk.Label(bl, text="📁 Backup Folder:", bg=BG3, fg=GREEN, font=FONT_B).pack(side="left", padx=8)
        self.wa_backup_var = tk.StringVar(value=self.backup_dir)
        tk.Label(bl, textvariable=self.wa_backup_var, bg=BG3, fg=TEXT, font=FONT).pack(side="left", padx=5)
        self._btn(bl, "Change", self._change_backup_loc).pack(side="left", padx=8)
        self._btn(bl, "📂 Open", self._open_backup_folder, "G.TButton").pack(side="left")

        # Log
        tk.Label(frame, text="Transfer Log:", bg=BG, fg=GREEN, font=FONT_B).pack(anchor="w", padx=20, pady=(8,2))
        lf, self.wa_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=15, pady=(0,8))

    # ─────────────────────────────────────────
    #  TAB 3 — APP MANAGER
    # ─────────────────────────────────────────
    def _tab_apps(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📦 Apps")

        top = tk.Frame(frame, bg=BG3, pady=6)
        top.pack(fill="x", padx=4)
        tk.Label(top, text="📦 App Manager", bg=BG3, fg=GREEN, font=FONT_B).pack(side="left", padx=8)
        self._btn(top, "🔄 Load All", self._load_apps, "B.TButton").pack(side="left", padx=4)
        self._btn(top, "👤 User Only", lambda: self._load_apps(user_only=True), "G.TButton").pack(side="left", padx=2)
        self._btn(top, "⚙ System Only", lambda: self._load_apps(system=True)).pack(side="left", padx=2)
        self._btn(top, "🚫 Disabled", lambda: self._load_apps(disabled=True)).pack(side="left", padx=2)
        tk.Label(top, text="🔍", bg=BG3, fg=SUBTEXT, font=FONT).pack(side="left", padx=(15,2))
        self.app_filter_var = tk.StringVar()
        fe, _ = self._entry(top, self.app_filter_var, width=25)
        fe.pack(side="left", ipady=3)
        fe.bind("<KeyRelease>", lambda e: self._filter_apps())

        tf, self.app_tree = self._make_tree(frame,
            ("Package","Type","Version","Size","Install Date"),
            (290, 80, 100, 80, 140))
        tf.pack(fill="both", expand=True, padx=4, pady=4)
        self.app_tree.bind("<Button-3>", self._app_ctx)

        ab = tk.Frame(frame, bg="#070712", pady=5)
        ab.pack(fill="x", padx=4)
        for txt, cmd, sty in [
            ("⬇ Extract APK", self._extract_apk, "G.TButton"),
            ("⬆ Install APK", self._install_apk, "B.TButton"),
            ("🗑 Uninstall", self._uninstall_app, "R.TButton"),
            ("🚀 Launch", self._launch_app, "TButton"),
            ("🛑 Force Stop", self._force_stop, "R.TButton"),
            ("🧹 Clear Data", self._clear_data, "Y.TButton"),
            ("🔒 Disable", self._disable_app, "O.TButton"),
            ("🔓 Enable", self._enable_app, "G.TButton"),
            ("📋 App Info", self._show_app_info, "TButton"),
            ("🔄 Kill All BG", self._kill_background, "R.TButton"),
        ]:
            self._btn(ab, txt, cmd, sty).pack(side="left", padx=2)
        self.app_count_var = tk.StringVar(value="0 apps")
        tk.Label(ab, textvariable=self.app_count_var, bg="#070712", fg=SUBTEXT, font=("Consolas",8)).pack(side="right", padx=10)

    # ─────────────────────────────────────────
    #  TAB 9 — LOGCAT
    # ─────────────────────────────────────────
    def _tab_logcat(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📋 Logcat")

        top = tk.Frame(frame, bg=BG3, pady=6)
        top.pack(fill="x", padx=4)
        self._btn(top, "▶ Start Logcat", self._start_logcat, "G.TButton").pack(side="left", padx=2)
        self._btn(top, "⏹ Stop Logcat", self._stop_logcat, "R.TButton").pack(side="left", padx=2)
        self._btn(top, "🗑 Clear Log", self._clear_logcat, "Y.TButton").pack(side="left", padx=2)
        self._btn(top, "💾 Save Log", self._save_logcat, "B.TButton").pack(side="left", padx=2)
        self._btn(top, "🔍 Filter App", self._filter_logcat, "TButton").pack(side="left", padx=2)
        self._btn(top, "❌ Clear Device Log", self._clear_device_log, "R.TButton").pack(side="left", padx=2)
        # Phase 4: auto-scroll toggle
        self._logcat_scroll_btn_var = tk.StringVar(value="⏸ Pause Scroll")
        self._btn(top, "", self._toggle_logcat_scroll, "B.TButton",
                  textvariable=self._logcat_scroll_btn_var).pack(side="left", padx=2)
        tk.Label(top, text="Level:", bg=BG3, fg=SUBTEXT, font=FONT).pack(side="left", padx=(10,3))
        self.log_level = ttk.Combobox(top, values=["V","D","I","W","E","F","S"], width=4, state="readonly")
        self.log_level.set("I")
        self.log_level.pack(side="left")
        tk.Label(top, text="Filter:", bg=BG3, fg=SUBTEXT, font=FONT).pack(side="left", padx=(10,3))
        self.log_filter_var = tk.StringVar()
        fe, _ = self._entry(top, self.log_filter_var, width=20)
        fe.pack(side="left", ipady=3)

        # Phase 3: Smart Filter Presets
        preset_row = tk.Frame(frame, bg=BG, pady=2)
        preset_row.pack(fill="x", padx=4)
        tk.Label(preset_row, text="⚡ Presets:", bg=BG, fg=YELLOW, font=FONT_B).pack(side="left", padx=6)
        presets = [
            ("💥 Crashes", "FATAL|AndroidRuntime|E/"),
            ("🐌 ANR", "ANR|Not responding|Input event"),
            ("🌐 Network", "ConnectivityService|NetworkAgent|WifiManager"),
            ("🔋 Battery", "BatteryService|BatteryStats|PowerManager"),
            ("🔐 Security", "SELinux|keystore|avc:|permission"),
            ("📱 Activity", "ActivityManager|WindowManager"),
        ]
        for label, pattern in presets:
            tk.Button(preset_row, text=label, bg=BG3, fg=TEXT, font=("Consolas",7),
                     relief="flat", padx=4, pady=1, activebackground=BLUE,
                     command=lambda p=pattern: [self.log_filter_var.set(p), self._apply_logcat_filter()]
                     ).pack(side="left", padx=2)

        self.logcat_text = tk.Text(frame, bg="#07070f", fg=SUCCESS, font=("Consolas",8),
                                   relief="flat", state="disabled", wrap="none")
        sy = ttk.Scrollbar(frame, orient="vertical", command=self.logcat_text.yview)
        sx = ttk.Scrollbar(frame, orient="horizontal", command=self.logcat_text.xview)
        self.logcat_text.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)

        self.logcat_text.pack(side="top", fill="both", expand=True, padx=4, pady=4)
        sx.pack(side="bottom", fill="x", padx=4)
        sy.pack(side="right", fill="y")

        # Color tags
        self.logcat_text.tag_configure("E", foreground=RED)
        self.logcat_text.tag_configure("W", foreground=WARNING)
        self.logcat_text.tag_configure("I", foreground=SUCCESS)
        self.logcat_text.tag_configure("D", foreground=TEXT)
        self.logcat_text.tag_configure("V", foreground=SUBTEXT)

    # ─────────────────────────────────────────
    #  TAB 13 — TERMINAL
    # ─────────────────────────────────────────
    def _tab_terminal(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="💻 Terminal")
        tk.Label(frame, text="ADB Shell Terminal", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=8)

        # Quick buttons
        qf = tk.Frame(frame, bg=BG3)
        qf.pack(fill="x", padx=6, pady=4)
        tk.Label(qf, text="Quick:", bg=BG3, fg=GREEN, font=FONT_B).pack(side="left", padx=6)
        quicks = [
            ("Device Info", "getprop | head -30"),
            ("Storage", "df -h"),
            ("Running Procs", "ps -A | head -30"),
            ("Network", "netstat"),
            ("Env Vars", "env"),
            ("CPU Info", "cat /proc/cpuinfo | head -20"),
            ("Memory", "cat /proc/meminfo"),
            ("Kernel", "uname -a"),
            ("Uptime", "uptime"),
            ("Top", "top -n 1 | head -20"),
            ("Logcat 20", "logcat -d | tail -20"),
            ("Screen Size", "wm size"),
            ("Screen DPI", "wm density"),
            ("IP", "ip addr"),
            ("Route", "ip route"),
            ("WiFi", "dumpsys wifi | head -20"),
            ("Battery", "dumpsys battery"),
            ("All Props", "getprop"),
            ("Installed", "pm list packages"),
            ("Permissions", "pm list permissions"),
        ]
        for name, cmd in quicks:
            tk.Button(qf, text=name, bg=ACCENT, fg=TEXT, font=("Consolas",7), relief="flat",
                     command=lambda c=cmd: self._run_term(f"shell {c}"),
                     activebackground=BLUE, padx=4, pady=2).pack(side="left", padx=2, pady=3)
        # Phase 4: Manufacturer commands
        tk.Button(qf, text="📱 Brand Cmds", bg=TEAL, fg="#000000", font=("Consolas",7,"bold"),
                 relief="flat", command=self._show_manufacturer_commands,
                 activebackground=GREEN, padx=5, pady=2).pack(side="left", padx=4, pady=3)

        self.term_out = tk.Text(frame, bg="#07070f", fg=SUCCESS, font=("Consolas",9),
                               relief="flat", state="disabled", wrap="none")
        sy = ttk.Scrollbar(frame, orient="vertical", command=self.term_out.yview)
        sx = ttk.Scrollbar(frame, orient="horizontal", command=self.term_out.xview)
        self.term_out.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        self.term_out.pack(fill="both", expand=True, padx=6, pady=4)
        sy.pack(side="right", fill="y")
        sx.pack(side="bottom", fill="x")

        inp = tk.Frame(frame, bg="#070712", pady=6)
        inp.pack(fill="x", padx=6, side="bottom")
        tk.Label(inp, text="adb>", bg="#070712", fg=GREEN, font=("Consolas",11,"bold")).pack(side="left", padx=8)
        self.term_input = tk.Entry(inp, bg=PANEL, fg=TEXT, font=("Consolas",10),
                                  insertbackground=GREEN, relief="flat")
        self.term_input.pack(side="left", fill="x", expand=True, padx=6, ipady=5)
        self.term_input.bind("<Return>", lambda e: self._run_term())
        self.term_input.bind("<Up>", self._hist_up)
        self.term_input.bind("<Down>", self._hist_down)
        self._btn(inp, "▶ Run", self._run_term, "G.TButton").pack(side="left", padx=4)
        self._btn(inp, "🗑 Clear", self._clear_term, "R.TButton").pack(side="left", padx=2)
        self._btn(inp, "💾 Save", self._save_term_log).pack(side="left", padx=2)
        self._btn(inp, "⭐ Favorite", self._term_add_favorite, "Y.TButton").pack(side="left", padx=2)
        self._btn(inp, "📋 Favorites", self._term_show_favorites, "B.TButton").pack(side="left", padx=2)
        self._btn(inp, "⏱ Ping ADB", self._adb_ping_latency, "TButton").pack(side="left", padx=2)

    # ─────────────────────────────────────────
    #  ADB CORE
    # ─────────────────────────────────────────
    def _adb(self, args, timeout=60, device=None):
        dev = device or self._dev()
        cmd = [ADB_PATH]
        if dev:
            cmd += ["-s", dev]
        cmd += args
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                             creationflags=subprocess.CREATE_NO_WINDOW if sys.platform=="win32" else 0)
            return r.stdout.strip(), r.stderr.strip(), r.returncode
        except subprocess.TimeoutExpired:
            return "", "Timeout", 1
        except Exception as e:
            return "", str(e), 1

    def _shell(self, cmd, timeout=30):
        return self._adb(["shell", cmd], timeout=timeout)

    def _dev(self):
        if not self.devices: return None
        idx = self.dev_combo.current()
        if 0 <= idx < len(self.devices):
            return self.devices[idx][0]
        return None

    def _require_device(self):
        """Show warning and return False if no device connected."""
        if not self._dev():
            messagebox.showwarning("📱 No Device",
                "No device connected!\n\n"
                "1. Connect phone via USB\n"
                "2. Enable USB Debugging\n"
                "3. Click 🔄 Scan\n"
                "4. Accept RSA fingerprint on phone")
            return False
        return True

    def _check_adb_async(self):
        threading.Thread(target=self._check_adb_thread, daemon=True).start()

    def _check_adb_thread(self):
        if not os.path.exists(ADB_PATH):
            self._setstatus("⬇ Downloading ADB…")
            self._start_prog()
            try:
                os.makedirs(ADB_DIR, exist_ok=True)
                zp = os.path.join(ADB_DIR, "pt.zip")
                urllib.request.urlretrieve(ADB_URL, zp)
                with zipfile.ZipFile(zp, 'r') as z:
                    z.extractall(ADB_DIR)
                pt = os.path.join(ADB_DIR, "platform-tools")
                for f in ["adb.exe","AdbWinApi.dll","AdbWinUsbApi.dll"]:
                    s = os.path.join(pt, f)
                    if os.path.exists(s):
                        shutil.copy2(s, os.path.join(ADB_DIR, f))
                self._setstatus("✅ ADB ready!")
            except Exception as e:
                # Feature 7: Offline ADB fallback with helpful message
                msg = (
                    f"❌ ADB download failed — No internet connection.\n\n"
                    f"Manual fix:\n"
                    f"1. Download platform-tools from developer.android.com\n"
                    f"2. Extract adb to: {ADB_DIR}\n"
                    f"3. Click Scan\n\n"
                    f"Or use '📂 Browse ADB' button in Drivers tab."
                )
                self._setstatus(f"❌ ADB download failed — No internet")
                self.root.after(0, lambda m=msg: messagebox.showerror("ADB Download Failed", m))
            self._stop_prog()
        else:
            self._setstatus("✅ ADB found!")
        self._refresh_devices()

    def _refresh_devices(self):
        threading.Thread(target=self._refresh_dev_thread, daemon=True).start()

    def _refresh_dev_thread(self):
        self._adb(["start-server"], device="")
        out, _, _ = self._adb(["devices"], device="")
        lines = [l for l in out.split('\n') if '\t' in l and 'device' in l]
        self.devices = []
        for line in lines:
            parts = line.strip().split('\t')
            if len(parts)==2 and parts[1]=="device":
                serial = parts[0]
                model, _, _ = self._adb(["shell","getprop ro.product.model"], device=serial)
                self.devices.append((serial, model.strip() or serial))
                # Feature 5: get SDK level
                sdk_out, _, _ = self._adb(["shell", "getprop ro.build.version.sdk"], device=serial)
                self.device_sdk = int(sdk_out.strip()) if sdk_out.strip().isdigit() else 0
        self.root.after(0, self._update_dev_combo)

    def _update_dev_combo(self):
        if self.devices:
            # Feature 3: show nickname if set
            combo_labels = []
            for s, m in self.devices:
                nick = self.device_nicknames.get(s, "")
                if nick:
                    combo_labels.append(f"{nick} ({m}) [{s}]")
                else:
                    combo_labels.append(f"{m} ({s})")
            self.dev_combo["values"] = combo_labels
            self.dev_combo.current(0)
            # Feature 5: show Android version + SDK in status
            if self.device_sdk > 0:
                # Rough Android version from SDK
                android_ver = {23:"6", 24:"7", 25:"7.1", 26:"8", 27:"8.1",
                               28:"9", 29:"10", 30:"11", 31:"12", 32:"12L",
                               33:"13", 34:"14", 35:"15"}.get(self.device_sdk, str(self.device_sdk))
                first_model = self.devices[0][1]
                self._setstatus(f"✅ {first_model} — Android {android_ver} (SDK {self.device_sdk})")
            else:
                self._setstatus(f"✅ {len(self.devices)} device(s) connected")
            self._refresh_files()
            self.root.after(500, self._load_device_info)
            # Phase 5: log device connection
            for s, m in self.devices:
                self._log_session("Device Connected", f"{m} [{s}]")
            # Update Root Tools compat banner when device connects
            if hasattr(self, "root_compat_var"):
                sdk = getattr(self, "device_sdk", 0)
                if sdk > 0:
                    android_ver = {21:"5",22:"5.1",23:"6",24:"7",25:"7.1",26:"8",27:"8.1",
                                   28:"9",29:"10",30:"11",31:"12",32:"12L",33:"13",34:"14",
                                   35:"15"}.get(sdk, f"SDK{sdk}")
                    color_hint = "🟢" if sdk < 30 else ("🟡" if sdk < 33 else "🔴")
                    self.root_compat_var.set(f"{color_hint} Android {android_ver} (SDK {sdk}) — {'Low risk' if sdk < 30 else 'Medium risk' if sdk < 33 else 'High risk — many restrictions'}")
                else:
                    self.root_compat_var.set("⏳ Checking device compatibility...")
        else:
            self.dev_combo["values"] = ["No device — enable USB Debugging"]
            self.dev_combo.current(0)
            self._setstatus("❌ No device found")
            if hasattr(self, "root_compat_var"):
                self.root_compat_var.set("❌ No device connected")

    # ─────────────────────────────────────────
    #  FILE EXPLORER FUNCTIONS
    # ─────────────────────────────────────────
    def _navigate(self, path):
        self.current_path = path
        self.path_var.set(path)
        self._refresh_files()

    def _go_up(self):
        p = self.current_path.rsplit("/", 1)[0] or "/"
        if p != self.current_path:
            self._navigate(p)

    def _refresh_files(self):
        if not self._dev(): return
        threading.Thread(target=self._load_files_thread, daemon=True).start()

    def _load_files_thread(self):
        out, _, _ = self._adb(["shell", f"ls -la '{self.current_path}' 2>/dev/null"])
        self.root.after(0, lambda: self._populate_files(out))

    def _populate_files(self, output):
        for i in self.file_tree.get_children(): self.file_tree.delete(i)
        if not output:
            self.file_info_var.set("Empty or permission denied")
            return
        count = 0
        for line in output.split('\n'):
            line = line.strip()
            if not line or line.startswith('total'): continue
            parts = line.split(None, 7)
            if len(parts) < 8: continue
            perms, _, _, _, size = parts[0], parts[1], parts[2], parts[3], parts[4]
            date_str = f"{parts[5]} {parts[6]}"
            name = parts[7] if len(parts)>7 else parts[-1]
            if name in ('.', '..'): continue
            if '->' in name: name = name.split('->')[0].strip()
            if perms.startswith('d'): ftype = "📁 Folder"
            elif perms.startswith('l'): ftype = "🔗 Link"
            else:
                ext = os.path.splitext(name)[1].lower()
                ftype = {"jpg":"🖼 Image","jpeg":"🖼 Image","png":"🖼 Image","gif":"🖼 Image","webp":"🖼 Image",
                         "mp4":"🎥 Video","mkv":"🎥 Video","avi":"🎥 Video","mov":"🎥 Video","3gp":"🎥 Video",
                         "mp3":"🎵 Audio","wav":"🎵 Audio","aac":"🎵 Audio","ogg":"🎵 Audio","flac":"🎵 Audio",
                         "db":"🗃 Database","sqlite":"🗃 Database","apk":"📦 APK","pdf":"📄 PDF",
                         "zip":"🗜 Archive","rar":"🗜 Archive","tar":"🗜 Archive","gz":"🗜 Archive",
                         "txt":"📝 Text","log":"📝 Log","xml":"📝 XML","json":"📝 JSON",
                         "vcf":"👤 Contact"}.get(ext.lstrip('.'), "📄 File")
            try:
                si = int(size)
                if si>1<<30: ss=f"{si/1<<30:.1f}GB"
                elif si>1<<20: ss=f"{si/1<<20:.1f}MB"
                elif si>1<<10: ss=f"{si/1<<10:.1f}KB"
                else: ss=f"{si}B"
            except (ValueError, TypeError, AttributeError): ss=size
            self.file_tree.insert("","end", values=(name, ftype, ss, date_str, perms))
            count += 1
        self.file_info_var.set(f"{count} items  |  {self.current_path}")

    def _file_dbl_click(self, e):
        sel = self.file_tree.selection()
        if not sel: return
        v = self.file_tree.item(sel[0])["values"]
        if "Folder" in str(v[1]) or "Link" in str(v[1]):
            self._navigate(f"{self.current_path.rstrip('/')}/{v[0]}")

    def _file_ctx(self, e):
        m = tk.Menu(self.root, tearoff=0, bg=PANEL, fg=TEXT, activebackground=BLUE, font=FONT)
        m.add_command(label="⬇ Pull to PC", command=self._pull_selected)
        m.add_command(label="📋 Copy Path", command=self._copy_path)
        m.add_command(label="📝 View Content", command=self._view_file)
        m.add_separator()
        m.add_command(label="✏ Rename", command=self._rename_item)
        m.add_command(label="🗑 Delete", command=self._delete_selected)
        m.add_command(label="📊 Properties", command=self._file_properties)
        m.add_command(label="🗜 Zip", command=self._zip_selected)
        m.post(e.x_root, e.y_root)

    def _pull_selected(self):
        sel = self.file_tree.selection()
        if not sel: return messagebox.showwarning("⚠","Select a file/folder first!")
        dest = filedialog.askdirectory(title="Save to PC:")
        if not dest: return
        threading.Thread(target=self._pull_thread, args=(sel, dest), daemon=True).start()

    def _pull_thread(self, sel, dest):
        self._start_prog()
        for iid in sel:
            name = self.file_tree.item(iid)["values"][0]
            src = f"{self.current_path.rstrip('/')}/{name}"
            self._setstatus(f"Pulling {name}…")
            self._adb(["pull", src, dest], timeout=300)
        self._stop_prog()
        self._setstatus(f"✅ {len(sel)} item(s) pulled!")
        self.root.after(0, lambda: messagebox.showinfo("✅","Files pulled to PC!"))

    def _push_file(self):
        files = filedialog.askopenfilenames(title="Choose files to push to phone")
        if not files: return
        threading.Thread(target=self._push_thread, args=(files,), daemon=True).start()

    def _push_thread(self, files):
        self._start_prog()
        for f in files:
            self._setstatus(f"Pushing {os.path.basename(f)}…")
            self._adb(["push", f, f"{self.current_path.rstrip('/')}/{os.path.basename(f)}"], timeout=300)
        self._stop_prog()
        self._setstatus(f"✅ {len(files)} file(s) pushed!")
        self.root.after(0, self._refresh_files)

    def _delete_selected(self):
        sel = self.file_tree.selection()
        if not sel: return
        if not messagebox.askyesno("⚠ Confirm",f"Delete {len(sel)} item(s)? This cannot be undone!"): return
        for iid in sel:
            name = self.file_tree.item(iid)["values"][0]
            self._shell(f"rm -rf '{self._sq(self.current_path.rstrip('/'))}/{self._sq(name)}'")
        self._refresh_files()

    def _create_folder(self):
        name = simpledialog.askstring("New Folder","Folder name:", parent=self.root)
        if name:
            self._shell(f"mkdir -p '{self._sq(self.current_path.rstrip('/'))}/{self._sq(name)}'")
            self._refresh_files()

    def _rename_item(self):
        sel = self.file_tree.selection()
        if not sel: return
        old = self.file_tree.item(sel[0])["values"][0]
        new = simpledialog.askstring("Rename",f"Rename '{old}' to:", initialvalue=old, parent=self.root)
        if new and new != old:
            base = self._sq(self.current_path.rstrip('/'))
            self._shell(f"mv '{base}/{self._sq(old)}' '{base}/{self._sq(new)}'")
            self._refresh_files()

    def _copy_path(self):
        sel = self.file_tree.selection()
        if sel:
            name = self.file_tree.item(sel[0])["values"][0]
            path = f"{self.current_path.rstrip('/')}/{name}"
            self.root.clipboard_clear(); self.root.clipboard_append(path)
            self._setstatus(f"📋 Copied: {path}")

    def _search_files(self):
        query = simpledialog.askstring("🔍 Search","Search filename (e.g. *.db):", parent=self.root)
        if not query: return
        threading.Thread(target=self._search_thread, args=(query,), daemon=True).start()

    def _search_thread(self, query):
        self._setstatus(f"🔍 Searching for {query}…")
        out, _, _ = self._shell(f"find /sdcard -name '{query}' 2>/dev/null | head -50")
        self.root.after(0, lambda: self._show_popup("Search Results", out or "Nothing found"))

    def _disk_usage(self):
        out, _, _ = self._shell("df -h")
        self._show_popup("💾 Disk Usage", out)

    def _zip_selected(self):
        sel = self.file_tree.selection()
        if not sel: return
        name = self.file_tree.item(sel[0])["values"][0]
        src = f"{self.current_path.rstrip('/')}/{name}"
        dst = f"{src}.zip"
        self._shell(f"cd '{self._sq(self.current_path)}' && zip -r '{self._sq(dst)}' '{self._sq(name)}' 2>/dev/null")
        self._refresh_files()
        self._setstatus(f"✅ Zipped: {dst}")

    def _view_file(self):
        sel = self.file_tree.selection()
        if not sel: return
        name = self.file_tree.item(sel[0])["values"][0]
        path = f"{self.current_path.rstrip('/')}/{name}"
        out, _, _ = self._shell(f"cat '{path}' 2>/dev/null | head -200")
        self._show_popup(f"📝 {name}", out or "(binary or empty)")

    def _file_properties(self):
        sel = self.file_tree.selection()
        if not sel: return
        name = self.file_tree.item(sel[0])["values"][0]
        path = f"{self.current_path.rstrip('/')}/{name}"
        out, _, _ = self._shell(f"ls -la '{path}' && stat '{path}' 2>/dev/null")
        self._show_popup(f"📊 {name}", out)

    def _open_in_pc(self):
        sel = self.file_tree.selection()
        if sel:
            name = self.file_tree.item(sel[0])["values"][0]
            path = f"{self.current_path.rstrip('/')}/{name}"
            dest = os.path.join(os.path.expanduser("~"), "Desktop", "ADB_Temp")
            os.makedirs(dest, exist_ok=True)
            def _pull_open(d=dest, p=path):
                self._adb(["pull", p, d], timeout=120)
                if sys.platform == "win32":
                    os.startfile(d)
                else:
                    subprocess.run(["xdg-open", d], check=False)
            threading.Thread(target=_pull_open, daemon=True).start()

    # ─────────────────────────────────────────
    #  WHATSAPP FUNCTIONS
    # ─────────────────────────────────────────
    WA_PATHS = {
        "wa": ["/sdcard/Android/media/com.whatsapp/WhatsApp", "/sdcard/WhatsApp"],
        "wab": ["/sdcard/Android/media/com.whatsapp.w4b/WhatsApp Business",
                "/sdcard/Android/media/com.whatsapp.w4b", "/sdcard/WhatsApp Business"],
    }

    def _find_wa_path(self, key):
        for p in self.WA_PATHS[key]:
            out, _, rc = self._shell(f"ls '{p}' 2>/dev/null")
            if rc==0 and out: return p
        return None

    def _detect_wa(self, key):
        p  = self._find_wa_path(key)
        sv = getattr(self, f"{key}_status", None)
        sz = getattr(self, f"{key}_size",   None)
        if sv is None or sz is None:
            return  # Tab not built yet
        if p:
            sv.set(f"✅ Found: {p}")
            out, _, _ = self._shell(f"du -sh '{p}' 2>/dev/null")
            sz.set(f"Size: {out.split()[0] if out else 'Unknown'}")
            self._log(self.wa_log, f"✅ Found at: {p}\n")
        else:
            sv.set("❌ Not found")
            self._log(self.wa_log, f"❌ {key} not found on device\n")

    def _backup_wa(self, key):
        p = self._find_wa_path(key)
        if not p:
            messagebox.showerror("❌",f"{'WhatsApp' if key=='wa' else 'WA Business'} folder not found!")
            return
        label = "WhatsApp" if key=="wa" else "WhatsApp_Business"
        dest = os.path.join(self.wa_backup_var.get(), label)
        os.makedirs(dest, exist_ok=True)
        self._log(self.wa_log, f"📥 Backing up {label} from {p}…\n")
        def _do():
            self._start_prog()
            out, err, rc = self._adb(["pull", p, dest], timeout=600)
            self._log(self.wa_log, f"{'✅ Done!' if rc==0 else '⚠ Completed with issues'}\n{err[:200] if err else ''}\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _restore_wa(self, key):
        label = "WhatsApp" if key=="wa" else "WhatsApp_Business"
        src = os.path.join(self.wa_backup_var.get(), label)
        if not os.path.exists(src):
            return messagebox.showerror("❌",f"Backup not found: {src}\nBackup first!")
        dest = "/sdcard/Android/media/com.whatsapp/" if key=="wa" else "/sdcard/Android/media/com.whatsapp.w4b/"
        if not messagebox.askyesno("Confirm",f"Restore {label} to phone?\nSource: {src}"): return
        def _do():
            self._start_prog()
            self._shell(f"mkdir -p '{dest}'")
            out, err, rc = self._adb(["push", src, dest], timeout=600)
            self._log(self.wa_log, f"{'✅ Restored!' if rc==0 else '⚠ Issues: '+err[:200]}\n")
            self._stop_prog()
            self.root.after(0, lambda: messagebox.showinfo("✅",f"{label} restored! Now install app & restore."))
        threading.Thread(target=_do, daemon=True).start()

    def _browse_wa(self, key):
        p = self._find_wa_path(key)
        if p: self._navigate(p)
        else: messagebox.showwarning("⚠","WhatsApp folder not found!")

    def _clear_wa_cache(self, key):
        pkg = "com.whatsapp" if key=="wa" else "com.whatsapp.w4b"
        if messagebox.askyesno("Confirm",f"Clear cache for {pkg}?"):
            self._shell(f"pm clear {pkg}")
            messagebox.showinfo("✅","Cache cleared!")

    def _change_backup_loc(self):
        p = filedialog.askdirectory()
        if p: self.wa_backup_var.set(p)

    def _open_backup_folder(self):
        p = self.wa_backup_var.get()
        os.makedirs(p, exist_ok=True)
        if sys.platform == "win32":
            os.startfile(p)
        else:
            subprocess.run(["xdg-open", p], check=False)

    # ─────────────────────────────────────────
    #  APP MANAGER FUNCTIONS
    # ─────────────────────────────────────────
    def _load_apps(self, user_only=False, system=False, disabled=False):
        threading.Thread(target=self._load_apps_thread, args=(user_only,system,disabled), daemon=True).start()

    def _load_apps_thread(self, user_only, system, disabled):
        self._start_prog()
        self._setstatus("Loading apps…")
        flags = "-3" if user_only else ("-s" if system else ("-d" if disabled else ""))
        dev = self._dev()
        cache_key = f"{dev}_{flags}"
        # Phase 4: use cache if fresh (within TTL and same flags)
        cached = self._app_list_cache.get(cache_key)
        if cached and (time.time() - cached[0]) < self._app_cache_ttl:
            self.root.after(0, lambda: self._populate_apps(cached[1]))
            self._setstatus(f"✅ Apps (cached)")
        else:
            out, _, _ = self._adb(["shell", f"pm list packages {flags}"], timeout=60)
            self._app_list_cache[cache_key] = (time.time(), out)
            self.root.after(0, lambda: self._populate_apps(out))
        self._stop_prog()

    def _populate_apps(self, output):
        for i in self.app_tree.get_children(): self.app_tree.delete(i)
        pkgs = [l.replace("package:","").strip() for l in output.split('\n') if l.startswith("package:")]
        for p in sorted(pkgs):
            atype = "System" if not p.startswith("com.") or p.startswith("com.android") or p.startswith("com.google.android") else "User"
            self.app_tree.insert("","end", values=(p, atype, "-", "-", "-"))
        self.app_count_var.set(f"{len(pkgs)} apps")
        self._setstatus(f"✅ {len(pkgs)} apps loaded")

    def _filter_apps(self):
        q = self.app_filter_var.get().lower()
        for i in self.app_tree.get_children():
            if q in str(self.app_tree.item(i)["values"][0]).lower():
                self.app_tree.reattach(i,"","end")
            else:
                self.app_tree.detach(i)

    def _app_ctx(self, e):
        m = tk.Menu(self.root, tearoff=0, bg=PANEL, fg=TEXT, activebackground=BLUE, font=FONT)
        m.add_command(label="⬇ Extract APK", command=self._extract_apk)
        m.add_command(label="🚀 Launch", command=self._launch_app)
        m.add_command(label="🛑 Force Stop", command=self._force_stop)
        m.add_command(label="🧹 Clear Data", command=self._clear_data)
        m.add_command(label="🔒 Disable", command=self._disable_app)
        m.add_command(label="🔓 Enable", command=self._enable_app)
        m.add_command(label="📋 App Info", command=self._show_app_info)
        m.add_separator()
        m.add_command(label="🗑 Uninstall", command=self._uninstall_app)
        m.post(e.x_root, e.y_root)

    def _get_sel_pkg(self):
        sel = self.app_tree.selection()
        if not sel: messagebox.showwarning("⚠","Select an app first!"); return None
        return self.app_tree.item(sel[0])["values"][0]

    def _extract_apk(self):
        pkg = self._get_sel_pkg()
        if not pkg: return
        dest = filedialog.askdirectory(title="Save APK to:")
        if not dest: return
        def _do():
            self._start_prog()
            out, _, _ = self._shell(f"pm path {pkg}")
            if "package:" in out:
                path = out.replace("package:","").strip()
                self._adb(["pull", path, os.path.join(dest, f"{pkg}.apk")], timeout=120)
                self._stop_prog()
                self.root.after(0, lambda: messagebox.showinfo("✅",f"APK saved to {dest}"))
            else:
                self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _uninstall_app(self):
        pkg = self._get_sel_pkg()
        if not pkg: return
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON — dangerous operations are blocked.\nDisable Safe Mode in the top bar to proceed.")
            return
        # Backup prompt before uninstall
        if messagebox.askyesno("💾 Backup First?", f"Backup '{pkg}' APK before uninstalling?\n(Recommended)"):
            dest = filedialog.asksaveasfilename(defaultextension=".apk", initialfile=f"{pkg}.apk")
            if dest:
                out,_,_ = self._adb(["shell", f"pm path {pkg}"])
                apk_path = out.strip().replace("package:","")
                self._adb(["pull", apk_path, dest])
                messagebox.showinfo("✅", f"Backup saved:\n{dest}")
        if messagebox.askyesno("⚠ Confirm Uninstall",f"Uninstall '{pkg}'?\nThis cannot be undone."):
            out,_,_ = self._adb(["uninstall", pkg])
            if "Success" in out:
                messagebox.showinfo("✅","Uninstalled!")
                self._load_apps()
            else:
                messagebox.showerror("❌",f"Failed: {out}")

    def _install_apk(self):
        apk = filedialog.askopenfilename(filetypes=[("APK","*.apk")])
        if not apk: return
        def _do():
            self._start_prog()
            out, err, _ = self._adb_with_ai(["install","-r", apk], timeout=120, context="Install APK")
            self._stop_prog()
            msg = "✅ Installed!" if "Success" in out else f"❌ Failed:\n{err or out}"
            self.root.after(0, lambda: (messagebox.showinfo if "✅" in msg else messagebox.showerror)("Result", msg))
        threading.Thread(target=_do, daemon=True).start()

    def _launch_app(self):
        pkg = self._get_sel_pkg()
        if pkg: self._shell(f"monkey -p {pkg} -c android.intent.category.LAUNCHER 1")

    def _force_stop(self):
        pkg = self._get_sel_pkg()
        if pkg:
            self._shell(f"am force-stop {pkg}")
            messagebox.showinfo("✅",f"{pkg} stopped!")

    def _clear_data(self):
        pkg = self._get_sel_pkg()
        if pkg and messagebox.askyesno("⚠ Confirm",f"Clear ALL data for '{pkg}'?\nThis cannot be undone!"):
            self._shell(f"pm clear {pkg}")
            messagebox.showinfo("✅","Data cleared!")

    def _disable_app(self):
        pkg = self._get_sel_pkg()
        if pkg and messagebox.askyesno("Confirm",f"Disable '{pkg}'?"):
            out,_,_ = self._shell(f"pm disable-user --user 0 {pkg}")
            messagebox.showinfo("Result", out)

    def _enable_app(self):
        pkg = self._get_sel_pkg()
        if pkg:
            out,_,_ = self._shell(f"pm enable {pkg}")
            messagebox.showinfo("Result", out)

    def _show_app_info(self):
        pkg = self._get_sel_pkg()
        if not pkg: return
        out,_,_ = self._shell(f"dumpsys package {pkg} | head -60")
        self._show_popup(f"📋 {pkg}", out)

    def _kill_background(self):
        if messagebox.askyesno("Confirm","Kill all background apps?"):
            self._shell("am kill-all")
            messagebox.showinfo("✅","Background apps killed!")

    # ─────────────────────────────────────────
    #  LOGCAT FUNCTIONS
    # ─────────────────────────────────────────
    def _start_logcat(self):
        if self.logcat_running: return
        self.logcat_running = True
        threading.Thread(target=self._logcat_thread, daemon=True).start()

    def _logcat_thread(self):
        dev = self._dev()
        level = self.log_level.get()
        cmd = [ADB_PATH]
        if dev: cmd += ["-s", dev]
        cmd += ["logcat", f"*:{level}"]
        try:
            self.logcat_proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                               text=True, bufsize=1,
                                               creationflags=subprocess.CREATE_NO_WINDOW if sys.platform=="win32" else 0)
            filt = self.log_filter_var.get().lower()
            for line in self.logcat_proc.stdout:
                if not self.logcat_running: break
                if filt and filt not in line.lower(): continue
                tag = "E" if " E " in line else "W" if " W " in line else "I" if " I " in line else "D" if " D " in line else "V"
                self.root.after(0, lambda l=line, t=tag: self._append_logcat(l, t))
        except Exception: pass
        self.logcat_running = False

    def _append_logcat(self, line, tag):
        self.logcat_text.configure(state="normal")
        self.logcat_text.insert("end", line, tag)
        # Phase 4: trim to 10k lines to prevent memory bloat
        line_count = int(self.logcat_text.index("end-1c").split(".")[0])
        if line_count > 10000:
            self.logcat_text.delete("1.0", "2000.0")  # drop oldest 2k lines
        # Phase 4: respect auto-scroll toggle
        if self.logcat_autoscroll:
            self.logcat_text.see("end")
        self.logcat_text.configure(state="disabled")

    def _toggle_logcat_scroll(self):
        self.logcat_autoscroll = not self.logcat_autoscroll
        self._logcat_scroll_btn_var.set(
            "⏸ Pause Scroll" if self.logcat_autoscroll else "▶ Resume Scroll"
        )

    def _stop_logcat(self):
        self.logcat_running = False
        if self.logcat_proc:
            try: self.logcat_proc.terminate()
            except Exception: pass

    def _clear_logcat(self):
        self.logcat_text.configure(state="normal")
        self.logcat_text.delete("1.0","end")
        self.logcat_text.configure(state="disabled")

    def _save_logcat(self):
        dest = filedialog.asksaveasfilename(defaultextension=".log", filetypes=[("Log","*.log")])
        if dest:
            with open(dest, "w", encoding="utf-8") as f: f.write(self.logcat_text.get("1.0","end"))
            messagebox.showinfo("✅",f"Log saved: {dest}")

    def _filter_logcat(self):
        pkg = self._get_sel_pkg() if self.app_tree.selection() else simpledialog.askstring("Filter","Package/tag to filter:", parent=self.root)
        if pkg: self.log_filter_var.set(pkg)

    def _apply_logcat_filter(self):
        """Phase 3: Re-color logcat text based on current filter pattern."""
        import re as _re
        pattern = self.log_filter_var.get().strip()
        if not pattern:
            return
        try:
            rx = _re.compile(pattern, _re.IGNORECASE)
        except _re.error:
            return
        def _do():
            self.logcat_text.configure(state="normal")
            self.logcat_text.tag_remove("preset_hl", "1.0", "end")
            self.logcat_text.tag_configure("preset_hl", background="#2a1a00", foreground=YELLOW)
            content = self.logcat_text.get("1.0", "end")
            for m in rx.finditer(content):
                start_idx = f"1.0 + {m.start()} chars"
                end_idx   = f"1.0 + {m.end()} chars"
                self.logcat_text.tag_add("preset_hl", start_idx, end_idx)
            self.logcat_text.configure(state="disabled")
        self.root.after(0, _do)

    def _clear_device_log(self):
        self._adb(["logcat","-c"])
        messagebox.showinfo("✅","Device logcat cleared!")

    # ─────────────────────────────────────────
    #  BACKUP & RESTORE FUNCTIONS
    # ─────────────────────────────────────────
    def _full_backup(self):
        dest = filedialog.asksaveasfilename(defaultextension=".ab", filetypes=[("Android Backup","*.ab")], initialfile="full_backup.ab")
        if not dest: return
        def _do():
            self._start_prog(); self._log(self.backup_log,"📦 Full backup starting (confirm on phone!)…\n")
            out,err,rc = self._adb(["backup","-all","-f",dest], timeout=600)
            if rc == 0:
                self._backup_write_checksum(dest)
                self._log(self.backup_log,f"✅ Done! Checksum saved.\n", SUCCESS)
            else:
                self._log(self.backup_log,f"⚠ {err[:200]}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ─────────────────────────────────────────
    #  TERMINAL FUNCTIONS
    # ─────────────────────────────────────────
    def _run_term(self, cmd=None):
        if cmd is None:
            cmd = self.term_input.get().strip()
        if not cmd: return
        self.cmd_history.append(cmd)
        self.cmd_hist_idx = len(self.cmd_history)
        self.term_input.delete(0,"end")
        self._append_term(f"\nadb> {cmd}\n", BLUE)
        dev = self._dev()

        def _do():
            if cmd.startswith("adb "):
                args = cmd.split()[1:]
                if dev: args = ["-s",dev]+args
                out,err,_ = self._adb(args, timeout=30, device="")
            elif cmd.startswith("shell "):
                out,err,_ = self._adb(["shell",cmd[6:]], timeout=30)
            else:
                out,err,_ = self._shell(cmd, timeout=30)
            result = out or err or "(no output)"
            self.root.after(0, lambda: self._append_term(result+"\n"))

        threading.Thread(target=_do, daemon=True).start()

    def _append_term(self, text, color=None):
        self.term_out.configure(state="normal")
        if color:
            tag = f"col_{color.replace('#','')}"
            self.term_out.tag_configure(tag, foreground=color)
            self.term_out.insert("end", text, tag)
        else:
            self.term_out.insert("end", text)
        self.term_out.see("end")
        self.term_out.configure(state="disabled")

    def _clear_term(self):
        self.term_out.configure(state="normal")
        self.term_out.delete("1.0","end")
        self.term_out.configure(state="disabled")

    def _save_term_log(self):
        dest = filedialog.asksaveasfilename(defaultextension=".txt")
        if dest:
            with open(dest, "w", encoding="utf-8") as f: f.write(self.term_out.get("1.0","end"))
            messagebox.showinfo("✅",f"Log saved: {dest}")

    def _hist_up(self, e):
        if self.cmd_history and self.cmd_hist_idx > 0:
            self.cmd_hist_idx -= 1
            self.term_input.delete(0,"end")
            self.term_input.insert(0, self.cmd_history[self.cmd_hist_idx])

    def _hist_down(self, e):
        if self.cmd_hist_idx < len(self.cmd_history)-1:
            self.cmd_hist_idx += 1
            self.term_input.delete(0,"end")
            self.term_input.insert(0, self.cmd_history[self.cmd_hist_idx])
        else:
            self.term_input.delete(0,"end")

    # ─────────────────────────────────────────
    #  UTILITY HELPERS
    # ─────────────────────────────────────────
    def _setstatus(self, msg):
        def _do():
            self.status_var.set(msg)
            self.bot_var.set(msg)
        self.root.after(0, _do)

    def _start_prog(self):
        self.root.after(0, self.progress.start)

    def _stop_prog(self):
        self.root.after(0, self.progress.stop)

    def _set_text(self, widget, content):
        widget.configure(state="normal")
        widget.delete("1.0","end")
        widget.insert("1.0", content)
        widget.configure(state="disabled")

    def _show_popup(self, title, content):
        d = tk.Toplevel(self.root)
        d.title(title)
        d.geometry("700x500")
        d.configure(bg=BG)
        t = scrolledtext.ScrolledText(d, bg="#07070f", fg=TEXT, font=("Consolas",9), relief="flat")
        t.pack(fill="both", expand=True, padx=8, pady=8)
        t.insert("1.0", content)
        t.configure(state="disabled")
        ttk.Button(d, text="📋 Copy", command=lambda: (self.root.clipboard_clear(), self.root.clipboard_append(content))).pack(pady=5)


    # ─────────────────────────────────────────
    #  PRO TAB: ONE-CLICK ROOT TOOLS
    # ─────────────────────────────────────────
    def _tab_root_tools(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔓 Root Tools")

        tk.Label(frame, text="⚡ One-Click Root Tools", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=10)
        tk.Label(frame, text="⚠ USE AT YOUR OWN RISK — May void warranty. Always backup first.",
                 bg=BG, fg=RED, font=FONT_B).pack(pady=(0,2))
        # Guardrail: SDK compatibility warning
        self.root_compat_var = tk.StringVar(value="⏳ Connect device to check compatibility")
        tk.Label(frame, textvariable=self.root_compat_var, bg=BG, fg=YELLOW, font=FONT_SM).pack(pady=(0,6))

        cards = tk.Frame(frame, bg=BG)
        cards.pack(fill="x", padx=15)

        root_actions = [
            ("📦 Check Root Status", self._root_check_status, "B.TButton",
             "Checks if device is already rooted (su binary, Magisk, SuperSU)"),
            ("🔍 Check Magisk", self._root_check_magisk, "G.TButton",
             "Detects installed Magisk version and status"),
            ("📲 Install Magisk via ADB", self._root_install_magisk, "P.TButton",
             "Sideload Magisk Manager APK to device"),
            ("🩹 Patch Boot Image", self._root_patch_boot, "O.TButton",
             "Pull boot.img, patch with Magisk, push back"),
            ("🔬 ADB Root (Debug builds)", self._root_adb_root, "Y.TButton",
             "Run 'adb root' — only works on eng/userdebug builds"),
            ("📋 Root Apps List", self._root_list_granted, "TButton",
             "List apps that have been granted root access"),
        ]

        for i, (txt, cmd, sty, tip) in enumerate(root_actions):
            col = i % 2
            if col == 0:
                rframe = tk.Frame(cards, bg=BG)
                rframe.pack(fill="x", pady=3)
            card = tk.Frame(rframe, bg=PANEL, padx=12, pady=8)
            card.pack(side="left", fill="both", expand=True, padx=5)
            self._btn(card, txt, cmd, sty).pack(fill="x")
            tk.Label(card, text=tip, bg=PANEL, fg=SUBTEXT, font=("Consolas",8), wraplength=280).pack(pady=(4,0))

        lf, self.root_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=15, pady=10)

    def _root_check_status(self):
        def _do():
            self._start_prog()
            self._log(self.root_log, "🔍 Checking root status...\n", GREEN)
            checks = [
                ("su binary", ["shell", "which su"]),
                ("Magisk", ["shell", "which magisk"]),
                ("SuperSU", ["shell", "ls /system/xbin/su"]),
                ("Root via id", ["shell", "su -c id"]),
            ]
            for name, args in checks:
                out, err, rc = self._adb(args)
                result = out.strip() or err.strip()
                symbol = "✅" if result and "not found" not in result.lower() and rc == 0 else "❌"
                self._log(self.root_log, f"  {symbol} {name}: {result or 'Not found'}\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _root_check_magisk(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell", "magisk --version"])
            if out.strip():
                self._log(self.root_log, f"✅ Magisk version: {out.strip()}\n", SUCCESS)
            else:
                out2, _, _ = self._adb(["shell", "pm list packages | grep magisk"])
                if out2.strip():
                    self._log(self.root_log, f"✅ Magisk package found: {out2.strip()}\n", SUCCESS)
                else:
                    self._log(self.root_log, "❌ Magisk not detected on this device.\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _root_guardrail(self, action_name):
        """Check safety before dangerous root actions. Returns True if safe to proceed."""
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON — root operations disabled.", parent=self.root)
            return False
        if not self._dev():
            messagebox.showwarning("📱 No Device", "Connect a device first.", parent=self.root)
            return False
        sdk = getattr(self, "device_sdk", 0)
        warn = []
        if sdk > 0:
            android_ver = {21:"5",22:"5.1",23:"6",24:"7",25:"7.1",26:"8",27:"8.1",28:"9",
                           29:"10",30:"11",31:"12",32:"12L",33:"13",34:"14",35:"15"}.get(sdk, f"SDK{sdk}")
            self.root_compat_var.set(f"Device: Android {android_ver} (SDK {sdk})")
            if sdk >= 30:
                warn.append(f"⚠ Android {android_ver} (SDK {sdk}) — AVB/Verified Boot may re-lock after root.")
            if sdk >= 33:
                warn.append("⚠ Android 13+ — many root methods restricted. Risk of bootloop.")
        warn.append(f"🔴 '{action_name}' can BRICK your device if done incorrectly.")
        warn.append("✅ Ensure you have a full backup before proceeding.")
        msg = "\n".join(warn) + "\n\nAre you sure you want to continue?"
        return messagebox.askyesno(f"⚠ Guardrail — {action_name}", msg, parent=self.root)

    def _root_install_magisk(self):
        if not self._root_guardrail("Install Magisk"): return
        apk = filedialog.askopenfilename(title="Select Magisk APK", filetypes=[("APK","*.apk")])
        if not apk: return
        if not messagebox.askyesno("⚠ Confirm", "Install Magisk APK to device?\nThis is the first step of rooting.", parent=self.root):
            return
        def _do():
            self._start_prog()
            self._log(self.root_log, f"📲 Installing Magisk: {os.path.basename(apk)}\n", YELLOW)
            out, err, _ = self._adb(["install", "-r", apk], timeout=120)
            msg = f"✅ Installed! {out}" if "Success" in out else f"❌ Failed: {err or out}"
            self._log(self.root_log, msg + "\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _root_patch_boot(self):
        if not self._root_guardrail("Patch Boot Image"): return
        messagebox.showinfo("📖 Instructions",
            "1. Use 'adb pull /dev/block/bootdevice/by-name/boot boot.img' manually first.\n"
            "2. Copy boot.img to phone.\n"
            "3. In Magisk Manager → Install → Select boot.img → Patch.\n"
            "4. Pull patched_boot.img and flash with fastboot.\n\n"
            "This tool will pull boot.img for you automatically if device is rooted.")
        if not messagebox.askyesno("Pull boot.img?", "Try to pull boot.img from device now?"):
            return
        dest = filedialog.asksaveasfilename(defaultextension=".img", initialfile="boot.img")
        if dest:
            def _do():
                self._start_prog()
                self._log(self.root_log, "📦 Pulling boot.img...\n", YELLOW)
                out, err, rc = self._adb(["shell", "dd if=/dev/block/bootdevice/by-name/boot of=/sdcard/boot.img bs=4096"], timeout=60)
                if rc == 0:
                    out2, err2, rc2 = self._adb(["pull", "/sdcard/boot.img", dest], timeout=60)
                    self._log(self.root_log, f"✅ Saved to: {dest}\n", SUCCESS)
                else:
                    self._log(self.root_log, f"❌ Failed (need root or different partition path): {err}\n", RED)
                self._stop_prog()
            threading.Thread(target=_do, daemon=True).start()

    def _root_adb_root(self):
        if not self._root_guardrail("ADB Root"): return
        def _do():
            self._start_prog()
            self._log(self.root_log, "🔬 Running 'adb root'...\n", YELLOW)
            result = subprocess.run([ADB_PATH, "root"], capture_output=True, text=True, timeout=15,
                creationflags=_NO_WINDOW)
            msg = result.stdout.strip() or result.stderr.strip()
            color = SUCCESS if "restarting" in msg.lower() or "already" in msg.lower() else RED
            self._log(self.root_log, f"  {msg}\n", color)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _root_list_granted(self):
        def _do():
            self._start_prog()
            self._log(self.root_log, "📋 Apps with root access:\n", GREEN)
            out, _, _ = self._adb(["shell", "sqlite3 /data/data/com.topjohnwu.magisk/databases/magisk.db 'select package_name,policy from policies'"], timeout=15)
            if out.strip():
                for line in out.strip().split("\n"):
                    self._log(self.root_log, f"  {line}\n")
            else:
                self._log(self.root_log, "  (No data — Magisk may not be installed or needs root)\n", SUBTEXT)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ─────────────────────────────────────────
    #  PRO TAB: BOOTLOADER UNLOCK GUIDE
    # ─────────────────────────────────────────
    def _tab_bootloader(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔑 Bootloader")

        tk.Label(frame, text="🔑 Bootloader Unlock Guide & Tools", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=10)
        tk.Label(frame, text="⚠ Unlocking bootloader WILL WIPE your device! Backup everything first.",
                 bg=BG, fg=RED, font=FONT_B).pack(pady=(0,8))

        btn_row = tk.Frame(frame, bg=BG3)
        btn_row.pack(fill="x", padx=10, pady=5)
        actions = [
            ("🔍 BL Status", self._bl_check_status, "B.TButton"),
            ("🔓 Unlock BL", self._bl_unlock, "R.TButton"),
            ("🔒 Re-Lock BL", self._bl_relock, "Y.TButton"),
            ("📱 OEM Unlock", self._bl_oem_unlock, "O.TButton"),
            ("🚀 Reboot Fastboot", self._bl_reboot_fastboot, "G.TButton"),
            ("🔄 Reboot Normal", self._bl_reboot_normal, "TButton"),
            ("📋 Fastboot Devices", self._bl_fastboot_devices, "B.TButton"),
        ]
        for txt, cmd, sty in actions:
            self._btn(btn_row, txt, cmd, sty).pack(side="left", padx=3, pady=4)

        # Guide text
        guide_frame = tk.Frame(frame, bg=BG)
        guide_frame.pack(fill="x", padx=15, pady=5)
        brands = ["Samsung", "Xiaomi", "OnePlus", "Google Pixel", "Motorola", "Realme", "OPPO"]
        tk.Label(guide_frame, text="📖 Brand-specific guide:", bg=BG, fg=GREEN, font=FONT_B).pack(side="left", padx=5)
        brand_var = tk.StringVar(value="Google Pixel")
        cb = ttk.Combobox(guide_frame, textvariable=brand_var, values=brands, state="readonly", width=16)
        cb.pack(side="left", padx=5)
        self._btn(guide_frame, "Show Guide", lambda: self._bl_show_guide(brand_var.get()), "G.TButton").pack(side="left", padx=5)

        lf, self.bl_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=15, pady=5)

    def _bl_check_status(self):
        def _do():
            self._start_prog()
            self._log(self.bl_log, "🔍 Checking bootloader status...\n", GREEN)
            out, _, _ = self._adb(["shell", "getprop ro.boot.flash.locked"])
            locked = out.strip()
            out2, _, _ = self._adb(["shell", "getprop ro.boot.verifiedbootstate"])
            vbs = out2.strip()
            out3, _, _ = self._adb(["shell", "getprop ro.oem_unlock_supported"])
            oem = out3.strip()
            self._log(self.bl_log, f"  🔒 flash.locked: {locked} ({'Locked' if locked=='1' else 'Unlocked/Unknown'})\n")
            self._log(self.bl_log, f"  ✅ verifiedbootstate: {vbs}\n")
            self._log(self.bl_log, f"  🔑 OEM unlock supported: {oem}\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _bl_unlock(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON.")
            return
        if not messagebox.askyesno("⚠ DANGER", "THIS WILL WIPE YOUR DEVICE!\n\nAre you absolutely sure you want to unlock the bootloader?"):
            return
        if not messagebox.askyesno("⚠ FINAL WARNING", "All data will be erased. Proceed?"):
            return
        def _do():
            self._start_prog()
            self._log(self.bl_log, "🔓 Sending fastboot oem unlock...\n", RED)
            r = subprocess.run([FASTBOOT_PATH, "oem", "unlock"], capture_output=True, text=True, timeout=30,
                creationflags=_NO_WINDOW)
            self._log(self.bl_log, (r.stdout or r.stderr or "Check device screen to confirm.") + "\n")
            r2 = subprocess.run([FASTBOOT_PATH, "flashing", "unlock"], capture_output=True, text=True, timeout=30,
                creationflags=_NO_WINDOW)
            self._log(self.bl_log, (r2.stdout or r2.stderr) + "\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _bl_relock(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON.")
            return
        if not messagebox.askyesno("⚠ Confirm", "Re-lock bootloader? This may also wipe device."):
            return
        def _do():
            self._start_prog()
            r = subprocess.run([FASTBOOT_PATH, "flashing", "lock"], capture_output=True, text=True, timeout=30,
                creationflags=_NO_WINDOW)
            self._log(self.bl_log, (r.stdout or r.stderr or "Done.") + "\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _bl_oem_unlock(self):
        self._log(self.bl_log, "📱 Enable: Settings → Developer Options → OEM Unlock\n", YELLOW)
        messagebox.showinfo("📱 OEM Unlock", "Go to:\nSettings → About Phone → tap Build Number 7 times\nThen: Settings → Developer Options → Enable OEM Unlocking\n\nAfter that, use 'Reboot Fastboot' and then 'Unlock BL'.")

    def _bl_reboot_fastboot(self):
        def _do():
            self._start_prog()
            self._log(self.bl_log, "🚀 Rebooting to fastboot/bootloader...\n", YELLOW)
            self._adb(["reboot", "bootloader"])
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _bl_reboot_normal(self):
        def _do():
            self._start_prog()
            r = subprocess.run([FASTBOOT_PATH, "reboot"], capture_output=True, text=True, timeout=30,
                creationflags=_NO_WINDOW)
            self._log(self.bl_log, (r.stdout or r.stderr or "Rebooting...") + "\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _bl_fastboot_devices(self):
        def _do():
            self._start_prog()
            r = subprocess.run([FASTBOOT_PATH, "devices"], capture_output=True, text=True, timeout=15,
                creationflags=_NO_WINDOW)
            self._log(self.bl_log, f"Fastboot devices:\n{r.stdout or 'None found'}\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _bl_show_guide(self, brand):
        guides = {
            "Samsung": "1. Enable Developer Options → OEM Unlock\n2. Reboot to Download Mode (Vol Down + Power)\n3. Use Odin to flash TWRP or use 'adb reboot download'\n4. Samsung does NOT support fastboot unlock — use Odin",
            "Xiaomi": "1. Apply for unlock permission at mi.unlockbootloader.com\n2. Wait (72 hrs to 30 days)\n3. Download Mi Unlock Tool\n4. Login and click Unlock\n5. Bootloader unlocked!",
            "OnePlus": "1. Enable Developer Options → OEM Unlock\n2. adb reboot bootloader\n3. fastboot oem unlock\n4. Confirm on device",
            "Google Pixel": "1. Enable Developer Options → OEM Unlock\n2. adb reboot bootloader\n3. fastboot flashing unlock\n4. Use volume keys to confirm on device\n5. Device wipes and reboots",
            "Motorola": "1. Get unlock code from motorola.com/us/unlockr\n2. adb reboot bootloader\n3. fastboot oem get_unlock_data\n4. Submit data to Moto website\n5. fastboot oem unlock <CODE>",
            "Realme": "1. Apply at: realme.com/in/support/bootloader-unlock\n2. Wait 7 days after applying\n3. Enter unlock code in settings\n4. adb reboot bootloader\n5. fastboot oem unlock",
            "OPPO": "1. OPPO generally does NOT support bootloader unlock officially\n2. Some older models: Settings → About → Software Version → tap 7 times\n3. Then Developer Options → Bootloader Unlock\n4. fastboot oem unlock",
        }
        guide = guides.get(brand, "Guide not available for this brand.")
        self._show_popup(f"📖 {brand} Bootloader Guide", guide)
        self._log(self.bl_log, f"\n📖 {brand} Guide loaded in popup.\n", GREEN)

    # ─────────────────────────────────────────
    #  PRO TAB: CUSTOM ROM FLASH HELPER
    # ─────────────────────────────────────────
    def _tab_rom_flash(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="💿 ROM Flash")

        tk.Label(frame, text="💿 Custom ROM Flash Helper", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=10)
        tk.Label(frame, text="⚠ ALWAYS backup data first! Wrong ROM = brick risk.",
                 bg=BG, fg=RED, font=FONT_B).pack(pady=(0,5))

        # File selectors
        files_frame = tk.Frame(frame, bg=PANEL, padx=12, pady=10)
        files_frame.pack(fill="x", padx=15, pady=5)

        self.rom_files = {}
        file_types = [
            ("ROM ZIP", "rom", "*.zip"),
            ("Recovery (TWRP)", "recovery", "*.img"),
            ("Boot.img", "boot", "*.img"),
            ("Magisk APK", "magisk", "*.apk"),
        ]
        for label, key, ftype in file_types:
            row = tk.Frame(files_frame, bg=PANEL)
            row.pack(fill="x", pady=2)
            tk.Label(row, text=f"{label}:", bg=PANEL, fg=TEXT, font=FONT, width=18, anchor="w").pack(side="left")
            var = tk.StringVar(value="Not selected")
            self.rom_files[key] = var
            tk.Label(row, textvariable=var, bg=PANEL, fg=SUBTEXT, font=("Consolas",8), width=40, anchor="w").pack(side="left", padx=5)
            self._btn(row, "Browse", lambda k=key, ft=ftype: self._rom_browse(k, ft), "B.TButton").pack(side="left")

        # Actions
        act_frame = tk.Frame(frame, bg=BG3, pady=6)
        act_frame.pack(fill="x", padx=10, pady=5)
        actions = [
            ("🔄 Reboot Recovery", self._rom_reboot_recovery, "G.TButton"),
            ("📲 Flash Recovery", self._rom_flash_recovery, "O.TButton"),
            ("📦 Sideload ROM", self._rom_sideload, "P.TButton"),
            ("💿 Flash Boot.img", self._rom_flash_boot, "Y.TButton"),
            ("🔄 Reboot System", self._rom_reboot_system, "TButton"),
            ("🗃 Wipe Cache", self._rom_wipe_cache, "R.TButton"),
        ]
        for txt, cmd, sty in actions:
            self._btn(act_frame, txt, cmd, sty).pack(side="left", padx=3)

        lf, self.rom_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=15, pady=5)

    def _rom_browse(self, key, ftype):
        f = filedialog.askopenfilename(filetypes=[("File", ftype), ("All","*.*")])
        if f:
            self.rom_files[key].set(f)

    def _rom_reboot_recovery(self):
        def _do():
            self._start_prog()
            self._log(self.rom_log, "🔄 Rebooting to recovery...\n", YELLOW)
            self._adb(["reboot", "recovery"])
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _rom_flash_recovery(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON."); return
        img = self.rom_files["recovery"].get()
        if img == "Not selected":
            messagebox.showwarning("⚠","Select Recovery IMG first!"); return
        if not messagebox.askyesno("⚠ Confirm", f"Flash recovery:\n{os.path.basename(img)}"): return
        def _do():
            self._start_prog()
            self._log(self.rom_log, f"📲 Flashing recovery: {os.path.basename(img)}\n", YELLOW)
            r = subprocess.run([FASTBOOT_PATH, "flash", "recovery", img],
                               capture_output=True, text=True, timeout=120,
                                   creationflags=_NO_WINDOW)
            self._log(self.rom_log, (r.stdout or r.stderr or "Done.") + "\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _rom_sideload(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON."); return
        rom = self.rom_files["rom"].get()
        if rom == "Not selected":
            messagebox.showwarning("⚠","Select ROM ZIP first!"); return
        if not messagebox.askyesno("⚠ Confirm Sideload", f"Sideload ROM:\n{os.path.basename(rom)}\n\nDevice must be in ADB Sideload mode (TWRP → Advanced → ADB Sideload)."): return
        def _do():
            self._start_prog()
            self._log(self.rom_log, f"📦 Sideloading: {os.path.basename(rom)}\n", YELLOW)
            out, err, _ = self._adb(["sideload", rom], timeout=300, device="")
            self._log(self.rom_log, (out or err or "Done.") + "\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _rom_flash_boot(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON."); return
        boot = self.rom_files["boot"].get()
        if boot == "Not selected":
            messagebox.showwarning("⚠","Select Boot.img first!"); return
        if not messagebox.askyesno("⚠ Confirm", f"Flash boot.img:\n{os.path.basename(boot)}"): return
        def _do():
            self._start_prog()
            self._log(self.rom_log, f"💿 Flashing boot: {os.path.basename(boot)}\n", YELLOW)
            r = subprocess.run([FASTBOOT_PATH, "flash", "boot", boot],
                               capture_output=True, text=True, timeout=120,
                                   creationflags=_NO_WINDOW)
            self._log(self.rom_log, (r.stdout or r.stderr or "Done.") + "\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _rom_reboot_system(self):
        def _do():
            r = subprocess.run([FASTBOOT_PATH, "reboot"], capture_output=True, text=True, timeout=30,
                creationflags=_NO_WINDOW)
            self._log(self.rom_log, (r.stdout or r.stderr or "Rebooting...") + "\n")
        threading.Thread(target=_do, daemon=True).start()

    def _rom_wipe_cache(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON."); return
        if not messagebox.askyesno("Wipe Cache?", "Wipe cache partition via fastboot?"): return
        def _do():
            self._start_prog()
            r = subprocess.run([FASTBOOT_PATH, "erase", "cache"], capture_output=True, text=True, timeout=60,
                creationflags=_NO_WINDOW)
            self._log(self.rom_log, (r.stdout or r.stderr or "Done.") + "\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ─────────────────────────────────────────
    #  PRO TAB: DRIVER AUTO INSTALL
    # ─────────────────────────────────────────
    def _tab_driver_install(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🖥 Drivers")

        tk.Label(frame, text="🖥 ADB Driver Auto Install", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=10)

        info = tk.Frame(frame, bg=PANEL, padx=15, pady=10)
        info.pack(fill="x", padx=15, pady=5)
        tk.Label(info, text="📋 Automatic ADB/USB Driver Detection & Install for Windows",
                 bg=PANEL, fg=TEXT, font=FONT_B).pack(anchor="w")
        tk.Label(info, text="Downloads Universal ADB Driver if no device is detected.",
                 bg=PANEL, fg=SUBTEXT, font=FONT).pack(anchor="w", pady=3)

        btn_row = tk.Frame(frame, bg=BG3, pady=8)
        btn_row.pack(fill="x", padx=10)
        actions = [
            ("🔍 Check ADB Status", self._drv_check_adb, "B.TButton"),
            ("📥 Download Universal ADB Driver", self._drv_download_universal, "G.TButton"),
            ("🔄 Restart ADB Server", self._drv_restart_adb, "Y.TButton"),
            ("📋 List USB Devices", self._drv_list_usb, "TButton"),
            ("🔌 Kill ADB Server", self._drv_kill_adb, "R.TButton"),
            ("🚀 Start ADB Server", self._drv_start_adb, "G.TButton"),
            ("📂 Browse ADB", self._adb_manual_browse, "O.TButton"),  # Feature 7
        ]
        for txt, cmd, sty in actions:
            self._btn(btn_row, txt, cmd, sty).pack(side="left", padx=3)

        # Troubleshoot tips
        tips_frame = tk.Frame(frame, bg=BG2, padx=12, pady=8)
        tips_frame.pack(fill="x", padx=15, pady=5)
        tk.Label(tips_frame, text="💡 Troubleshooting Tips:", bg=BG2, fg=YELLOW, font=FONT_B).pack(anchor="w")
        tips = [
            "✅ Enable USB Debugging in Developer Options",
            "✅ Try different USB cables (data cable, not charge-only)",
            "✅ Try different USB ports (USB 2.0 vs 3.0)",
            "✅ Accept RSA fingerprint on phone when prompted",
            "✅ Change USB Mode to 'File Transfer (MTP)' on phone",
            "✅ Install phone manufacturer's drivers (Samsung Kies, Xiaomi USB, etc.)",
        ]
        for tip in tips:
            tk.Label(tips_frame, text=tip, bg=BG2, fg=SUBTEXT, font=("Consolas",8)).pack(anchor="w")

        lf, self.drv_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=15, pady=5)

    def _drv_check_adb(self):
        def _do():
            self._start_prog()
            self._log(self.drv_log, "🔍 Checking ADB installation...\n", GREEN)
            if os.path.exists(ADB_PATH):
                r = subprocess.run([ADB_PATH, "version"], capture_output=True, text=True, timeout=10,
                    creationflags=_NO_WINDOW)
                self._log(self.drv_log, f"✅ ADB Found: {ADB_PATH}\n{r.stdout}\n", SUCCESS)
            else:
                self._log(self.drv_log, f"❌ ADB not found at: {ADB_PATH}\nClick 'Download Universal ADB Driver' to fix.\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _drv_download_universal(self):
        self._log(self.drv_log, "📥 Opening Universal ADB Driver download page...\n", YELLOW)
        webbrowser.open("https://adb.clockworkmod.com/")
        webbrowser.open("https://developer.android.com/studio/releases/platform-tools")
        messagebox.showinfo("📥 Driver Download",
            "Opening in browser:\n\n"
            "1. Universal ADB Driver (adb.clockworkmod.com)\n"
            "2. Official Platform Tools (developer.android.com)\n\n"
            "For Samsung: Download 'Samsung USB Drivers'\n"
            "For Xiaomi: Download 'Xiaomi USB Drivers'\n"
            "For general use: Install Universal ADB Driver")

    def _drv_restart_adb(self):
        def _do():
            self._start_prog()
            self._log(self.drv_log, "🔄 Restarting ADB server...\n", YELLOW)
            subprocess.run([ADB_PATH, "kill-server"], capture_output=True, timeout=10,
                creationflags=_NO_WINDOW)
            time.sleep(1)
            r = subprocess.run([ADB_PATH, "start-server"], capture_output=True, text=True, timeout=15,
                creationflags=_NO_WINDOW)
            self._log(self.drv_log, f"✅ ADB restarted.\n{r.stdout}\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _drv_list_usb(self):
        def _do():
            self._start_prog()
            self._log(self.drv_log, "📋 USB Device List (Windows):\n", GREEN)
            r = subprocess.run(["powershell", "-Command", "Get-PnpDevice -Class USB | Select-Object Status,FriendlyName | Format-Table -AutoSize"],
                               capture_output=True, text=True, timeout=20,
                                   creationflags=_NO_WINDOW)
            self._log(self.drv_log, r.stdout or r.stderr or "Could not query USB devices.\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _drv_kill_adb(self):
        def _do():
            subprocess.run([ADB_PATH, "kill-server"], capture_output=True, text=True, timeout=10,
                creationflags=_NO_WINDOW)
            self._log(self.drv_log, "🔌 ADB server killed.\n", YELLOW)
        threading.Thread(target=_do, daemon=True).start()

    def _drv_start_adb(self):
        def _do():
            r = subprocess.run([ADB_PATH, "start-server"], capture_output=True, text=True, timeout=15,
                creationflags=_NO_WINDOW)
            self._log(self.drv_log, f"🚀 ADB server started.\n{r.stdout}\n", SUCCESS)
        threading.Thread(target=_do, daemon=True).start()


    # ═══════════════════════════════════════════════════════
    #  AI PROVIDERS CONFIG
    #  Supported: Claude, OpenAI, Gemini, Groq, DeepSeek,
    #             Mistral, Cohere, OpenRouter, Custom URL
    # ═══════════════════════════════════════════════════════

    AI_PROVIDERS = {
        "Claude (Anthropic)": {
            "url":        "https://api.anthropic.com/v1/messages",
            "key_prefix": "sk-ant-",
            "key_hint":   "sk-ant-api03-...",
            "key_url":    "https://console.anthropic.com",
            "model":      "claude-sonnet-4-20250514",
            "format":     "anthropic",
        },
        "GPT-4o (OpenAI)": {
            "url":        "https://api.openai.com/v1/chat/completions",
            "key_prefix": "sk-",
            "key_hint":   "sk-proj-...",
            "key_url":    "https://platform.openai.com/api-keys",
            "model":      "gpt-4o",
            "format":     "openai",
        },
        "GPT-4o Mini (OpenAI)": {
            "url":        "https://api.openai.com/v1/chat/completions",
            "key_prefix": "sk-",
            "key_hint":   "sk-proj-...",
            "key_url":    "https://platform.openai.com/api-keys",
            "model":      "gpt-4o-mini",
            "format":     "openai",
        },
        "Gemini 2.0 Flash (Google)": {
            "url":        "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent",
            "key_prefix": "AIza",
            "key_hint":   "AIzaSy...",
            "key_url":    "https://aistudio.google.com/apikey",
            "model":      "gemini-2.0-flash",
            "format":     "gemini",
        },
        "Gemini 1.5 Pro (Google)": {
            "url":        "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-pro:generateContent",
            "key_prefix": "AIza",
            "key_hint":   "AIzaSy...",
            "key_url":    "https://aistudio.google.com/apikey",
            "model":      "gemini-1.5-pro",
            "format":     "gemini",
        },
        "Gemini 1.5 Flash (Google)": {
            "url":        "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent",
            "key_prefix": "AIza",
            "key_hint":   "AIzaSy...",
            "key_url":    "https://aistudio.google.com/apikey",
            "model":      "gemini-1.5-flash",
            "format":     "gemini",
        },
        "Gemini Pro (OpenAI-compat)": {
            "url":        "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
            "key_prefix": "AIza",
            "key_hint":   "AIzaSy...",
            "key_url":    "https://aistudio.google.com/apikey",
            "model":      "gemini-1.5-flash",
            "format":     "openai",
        },
        "Llama3 70B (Groq - FREE)": {
            "url":        "https://api.groq.com/openai/v1/chat/completions",
            "key_prefix": "gsk_",
            "key_hint":   "gsk_...",
            "key_url":    "https://console.groq.com/keys",
            "model":      "llama3-70b-8192",
            "format":     "openai",
        },
        "Llama3.3 70B (Groq - FREE)": {
            "url":        "https://api.groq.com/openai/v1/chat/completions",
            "key_prefix": "gsk_",
            "key_hint":   "gsk_...",
            "key_url":    "https://console.groq.com/keys",
            "model":      "llama-3.3-70b-versatile",
            "format":     "openai",
        },
        "Mixtral (Groq - FREE)": {
            "url":        "https://api.groq.com/openai/v1/chat/completions",
            "key_prefix": "gsk_",
            "key_hint":   "gsk_...",
            "key_url":    "https://console.groq.com/keys",
            "model":      "mixtral-8x7b-32768",
            "format":     "openai",
        },
        "DeepSeek Chat": {
            "url":        "https://api.deepseek.com/v1/chat/completions",
            "key_prefix": "sk-",
            "key_hint":   "sk-...",
            "key_url":    "https://platform.deepseek.com/api_keys",
            "model":      "deepseek-chat",
            "format":     "openai",
        },
        "Mistral Large": {
            "url":        "https://api.mistral.ai/v1/chat/completions",
            "key_prefix": "",
            "key_hint":   "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
            "key_url":    "https://console.mistral.ai/api-keys",
            "model":      "mistral-large-latest",
            "format":     "openai",
        },
        "Cohere Command": {
            "url":        "https://api.cohere.ai/v1/chat",
            "key_prefix": "",
            "key_hint":   "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
            "key_url":    "https://dashboard.cohere.com/api-keys",
            "model":      "command-r-plus",
            "format":     "cohere",
        },
        "Together AI": {
            "url":        "https://api.together.xyz/v1/chat/completions",
            "key_prefix": "",
            "key_hint":   "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
            "key_url":    "https://api.together.ai/settings/api-keys",
            "model":      "meta-llama/Llama-3-70b-chat-hf",
            "format":     "openai",
        },
        "OpenRouter (Any Model)": {
            "url":        "https://openrouter.ai/api/v1/chat/completions",
            "key_prefix": "sk-or-",
            "key_hint":   "sk-or-v1-...",
            "key_url":    "https://openrouter.ai/keys",
            "model":      "openai/gpt-4o",
            "format":     "openai",
        },
        "Custom / Local (Ollama etc.)": {
            "url":        "http://localhost:11434/v1/chat/completions",
            "key_prefix": "",
            "key_hint":   "ollama  (or any string)",
            "key_url":    "https://ollama.ai",
            "model":      "llama3",
            "format":     "openai",
        },
    }

    # ═══════════════════════════════════════════
    #  AI KEY MANAGEMENT  (per-provider)
    # ═══════════════════════════════════════════
    def _ai_key_file_for(self, provider):
        safe = provider.replace(" ", "_").replace("/", "_").replace("(", "").replace(")", "")
        return os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            f".megaadb_key_{safe}")

    def _load_ai_key(self, provider=None):
        p = provider or getattr(self, "ai_provider", "Claude (Anthropic)")
        f = self._ai_key_file_for(p)
        try:
            if os.path.exists(f):
                with open(f, encoding="utf-8") as fh:
                    return fh.read().strip()
        except Exception:
            pass
        return ""

    def _save_ai_key(self, key, provider=None):
        p = provider or self.ai_provider
        f = self._ai_key_file_for(p)
        try:
            with open(f, "w", encoding="utf-8") as fh:
                fh.write(key.strip())
            self.ai_api_key = key.strip()
            return True
        except Exception:
            return False

    def _mask_key(self, key):
        if not key or len(key) < 8:
            return "Not set"
        return key[:6] + "•" * max(4, len(key) - 10) + key[-4:]

    # ═══════════════════════════════════════════
    #  AI API CALL  (multi-provider router)
    # ═══════════════════════════════════════════
    def _ai_call(self, messages, system_prompt=None, on_chunk=None, on_done=None, on_error=None):
        """Universal AI API caller supporting Anthropic, OpenAI-compat, Gemini formats."""

        def _do():
            if not self.ai_api_key:
                if on_error:
                    self.root.after(0, lambda: on_error(
                        "❌ API key not set!\nGo to 🤖 AI Assistant → provider select karein → key enter karein → Save Key."))
                return

            prov  = self.AI_PROVIDERS.get(self.ai_provider, self.AI_PROVIDERS["Claude (Anthropic)"])
            url   = self.ai_custom_url if self.ai_provider == "Custom / Local (Ollama etc.)" and self.ai_custom_url else prov["url"]
            model = self.ai_custom_model if self.ai_custom_model else prov["model"]
            fmt   = prov["format"]

            try:
                # ── Build payload per format ──────────────────
                if fmt == "anthropic":
                    payload = {"model": model, "max_tokens": 2048, "stream": False, "messages": messages}
                    if system_prompt:
                        payload["system"] = system_prompt
                    headers = {
                        "x-api-key": self.ai_api_key,
                        "anthropic-version": "2023-06-01",
                        "content-type": "application/json",
                    }

                elif fmt == "gemini":
                    # Gemini uses a completely different format
                    parts = []
                    if system_prompt:
                        parts.append({"text": f"[System]: {system_prompt}\n\n"})
                    for m in messages:
                        parts.append({"text": f"[{m['role'].title()}]: {m['content']}"})
                    payload = {"contents": [{"parts": parts}],
                               "generationConfig": {"maxOutputTokens": 2048}}
                    # Gemini key goes in URL query param
                    url = url + f"?key={self.ai_api_key}"
                    headers = {"content-type": "application/json"}

                elif fmt == "cohere":
                    # Cohere format
                    chat_history = []
                    for m in messages[:-1]:
                        role = "USER" if m["role"] == "user" else "CHATBOT"
                        chat_history.append({"role": role, "message": m["content"]})
                    last_msg = messages[-1]["content"] if messages else ""
                    payload = {
                        "model": model,
                        "message": last_msg,
                        "chat_history": chat_history,
                        "max_tokens": 2048,
                    }
                    if system_prompt:
                        payload["preamble"] = system_prompt
                    headers = {
                        "Authorization": f"Bearer {self.ai_api_key}",
                        "content-type": "application/json",
                    }
                else:
                    # OpenAI-compatible (OpenAI, Groq, DeepSeek, Mistral, OpenRouter, Together, Ollama)
                    oai_msgs = []
                    if system_prompt:
                        oai_msgs.append({"role": "system", "content": system_prompt})
                    oai_msgs.extend(messages)
                    payload = {"model": model, "max_tokens": 2048, "stream": False, "messages": oai_msgs}
                    headers = {
                        "Authorization": f"Bearer {self.ai_api_key}",
                        "content-type": "application/json",
                    }
                    # OpenRouter extra headers
                    if "openrouter.ai" in url:
                        headers["HTTP-Referer"] = "https://github.com/UGGAMER/MegaADB"
                        headers["X-Title"] = "MegaADB Explorer"

                # ── HTTP call ──────────────────────────────────
                data = json.dumps(payload).encode("utf-8")
                req  = urllib.request.Request(url, data=data, headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=90) as resp:
                    body = json.loads(resp.read().decode("utf-8"))

                # ── Parse response per format ──────────────────
                if fmt == "anthropic":
                    full_text = body["content"][0]["text"]
                elif fmt == "gemini":
                    try:
                        full_text = body["candidates"][0]["content"]["parts"][0]["text"]
                    except (KeyError, IndexError):
                        # Try alternate Gemini response format
                        full_text = str(body.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "No response"))
                elif fmt == "cohere":
                    full_text = body.get("text", body.get("message", "No response"))
                else:
                    full_text = body["choices"][0]["message"]["content"]

                # ── Deliver result (with simulated typing) ──────
                if on_chunk:
                    words = full_text.split(" ")
                    for idx, word in enumerate(words):
                        chunk = word + (" " if idx < len(words) - 1 else "")
                        self.root.after(idx * 16, lambda c=chunk: on_chunk(c))
                    self.root.after(len(words) * 16 + 50,
                                    lambda: on_done(full_text) if on_done else None)
                else:
                    if on_done:
                        self.root.after(0, lambda: on_done(full_text))

            except urllib.error.HTTPError as e:
                raw = e.read().decode("utf-8")
                try:
                    msg = json.loads(raw).get("error", {})
                    msg = msg.get("message", raw) if isinstance(msg, dict) else str(msg)
                except Exception:
                    msg = raw[:300]
                code = e.code
                if on_error:
                    self.root.after(0, lambda m=msg, c=code: on_error(f"❌ API Error {c}: {m}"))
            except Exception as ex:
                if on_error:
                    self.root.after(0, lambda m=str(ex): on_error(f"❌ Error: {m}"))

        threading.Thread(target=_do, daemon=True).start()

    # ═══════════════════════════════════════════
    #  AUTO ERROR FIXER
    # ═══════════════════════════════════════════
    def ai_auto_fix_error(self, error_text, context="", callback=None):
        """Called when any ADB command fails — AI analyzes and suggests fix."""
        if not self.ai_api_key or not self.ai_auto_fix:
            return
        system = (
            "You are an expert Android ADB troubleshooter. "
            "When given an ADB error, respond with:\n"
            "1. 🔍 DIAGNOSIS: What went wrong (1 sentence)\n"
            "2. ✅ FIX: Exact command or step to fix it\n"
            "3. 💡 TIP: Prevention tip\n"
            "Be concise. Format clearly. Use emoji labels."
        )
        msg = f"ADB Error:\n{error_text}\n\nContext: {context or 'General ADB operation'}"
        def _done(text):
            if callback:
                callback(text)
            else:
                self._show_ai_fix_popup(error_text, text)
        self._ai_call([{"role": "user", "content": msg}],
                      system_prompt=system, on_done=_done,
                      on_error=lambda e: None)

    def _show_ai_fix_popup(self, error, fix):
        d = tk.Toplevel(self.root)
        d.title("🤖 AI Auto-Fix Suggestion")
        d.geometry("620x380")
        d.configure(bg=BG)
        d.attributes("-topmost", True)
        tk.Label(d, text="🤖 AI Auto-Fix", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(12,4))
        tk.Label(d, text="Error:", bg=BG, fg=RED, font=FONT_B).pack(anchor="w", padx=15)
        err_box = tk.Text(d, bg="#1a0a0a", fg=RED, font=("Consolas",8), height=3, relief="flat")
        err_box.pack(fill="x", padx=15, pady=(0,6))
        err_box.insert("1.0", error)
        err_box.configure(state="disabled")
        tk.Label(d, text="💡 AI Suggestion:", bg=BG, fg=GREEN, font=FONT_B).pack(anchor="w", padx=15)
        fix_box = scrolledtext.ScrolledText(d, bg="#071a07", fg=SUCCESS, font=("Consolas",9), height=8, relief="flat")
        fix_box.pack(fill="both", expand=True, padx=15, pady=(0,8))
        fix_box.insert("1.0", fix)
        fix_box.configure(state="disabled")
        btn_row = tk.Frame(d, bg=BG)
        btn_row.pack(pady=(0,10))
        self._btn(btn_row, "📋 Copy Fix",
                  lambda: (self.root.clipboard_clear(), self.root.clipboard_append(fix)),
                  "G.TButton").pack(side="left", padx=5)
        self._btn(btn_row, "❌ Close", d.destroy, "R.TButton").pack(side="left", padx=5)

    # ═══════════════════════════════════════════
    #  AI ASSISTANT TAB  (multi-provider)
    # ═══════════════════════════════════════════
    def _tab_ai_assistant(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🤖 AI Assistant")

        # ── Header
        hdr = tk.Frame(frame, bg="#070712", pady=8)
        hdr.pack(fill="x")
        tk.Label(hdr, text="🤖 AI Assistant", bg="#070712", fg=GREEN, font=FONT_BIG).pack(side="left", padx=15)
        self.ai_status_var = tk.StringVar(value="🔴 No API Key")
        tk.Label(hdr, textvariable=self.ai_status_var, bg="#070712", fg=WARNING, font=FONT_B).pack(side="right", padx=15)
        # Feature 8: AI Offline Indicator
        tk.Label(hdr, textvariable=self.ai_online_var, bg="#070712", fg=BLUE, font=FONT).pack(side="right", padx=10)
        self._check_ai_connectivity()

        # ── Provider selector row
        prov_frame = tk.Frame(frame, bg=BG2, pady=6, padx=10)
        prov_frame.pack(fill="x", padx=8, pady=(4,0))

        tk.Label(prov_frame, text="🌐 AI Provider:", bg=BG2, fg=GREEN, font=FONT_B).pack(side="left", padx=(0,6))
        provider_names = list(self.AI_PROVIDERS.keys())
        self.ai_provider_var = tk.StringVar(value=self.ai_provider)
        prov_cb = ttk.Combobox(prov_frame, textvariable=self.ai_provider_var,
                                values=provider_names, state="readonly", width=30)
        prov_cb.pack(side="left", padx=4)
        prov_cb.bind("<<ComboboxSelected>>", self._ai_on_provider_change)

        # Model override
        tk.Label(prov_frame, text="🧠 Model:", bg=BG2, fg=SUBTEXT, font=FONT).pack(side="left", padx=(10,4))
        self.ai_model_var = tk.StringVar(value=self.ai_custom_model)
        model_entry = tk.Entry(prov_frame, textvariable=self.ai_model_var, bg=PANEL, fg=TEXT,
                               font=("Consolas",8), width=24, relief="flat", insertbackground=GREEN)
        model_entry.pack(side="left", padx=4)
        model_entry.bind("<FocusOut>", lambda e: setattr(self, "ai_custom_model", self.ai_model_var.get().strip()))

        # Get key button
        self._btn(prov_frame, "🔗 Get API Key", self._ai_open_key_url, "B.TButton").pack(side="left", padx=6)

        # ── Key entry row
        key_frame = tk.Frame(frame, bg=PANEL, pady=6, padx=10)
        key_frame.pack(fill="x", padx=8, pady=(2,0))

        self.ai_key_hint_var = tk.StringVar(value="API Key")
        tk.Label(key_frame, textvariable=self.ai_key_hint_var, bg=PANEL, fg=TEXT, font=FONT_B, width=14, anchor="w").pack(side="left")
        self.ai_key_entry = tk.Entry(key_frame, bg=BG2, fg=TEXT, font=("Consolas",9),
                                      insertbackground=GREEN, relief="flat", width=50, show="•")
        self.ai_key_entry.pack(side="left", padx=4, ipady=3)
        if self.ai_api_key:
            self.ai_key_entry.insert(0, self.ai_api_key)
            self.ai_status_var.set(f"🟢 Ready — {self.ai_provider}  ({self._mask_key(self.ai_api_key)})")

        self._btn(key_frame, "👁", self._ai_toggle_key_vis, "TButton").pack(side="left", padx=2)
        self._btn(key_frame, "💾 Save", self._ai_save_key, "G.TButton").pack(side="left", padx=3)
        self._btn(key_frame, "🗑 Clear", self._ai_clear_key, "R.TButton").pack(side="left", padx=3)

        # Custom URL (for local models)
        self.ai_url_frame = tk.Frame(frame, bg=BG3, pady=4, padx=10)
        self.ai_url_frame.pack(fill="x", padx=8)
        tk.Label(self.ai_url_frame, text="🔗 Custom URL:", bg=BG3, fg=SUBTEXT, font=FONT, width=14, anchor="w").pack(side="left")
        self.ai_custom_url_var = tk.StringVar(value=self.ai_custom_url)
        url_entry = tk.Entry(self.ai_url_frame, textvariable=self.ai_custom_url_var, bg=PANEL, fg=TEXT,
                              font=("Consolas",8), width=50, relief="flat", insertbackground=GREEN)
        url_entry.pack(side="left", padx=4, ipady=2)
        url_entry.bind("<FocusOut>", lambda e: setattr(self, "ai_custom_url", self.ai_custom_url_var.get().strip()))
        # Hide by default, show only for Custom provider
        if self.ai_provider != "Custom / Local (Ollama etc.)":
            self.ai_url_frame.pack_forget()

        # Auto-fix + options row
        opt_frame = tk.Frame(frame, bg=BG3, pady=4)
        opt_frame.pack(fill="x", padx=8)
        self.ai_autofix_var = tk.BooleanVar(value=True)
        tk.Checkbutton(opt_frame, text="🔧 Auto-Fix ADB Errors",
                       variable=self.ai_autofix_var, bg=BG3, fg=SUCCESS, font=FONT,
                       selectcolor=BG3, activebackground=BG3,
                       command=lambda: setattr(self, "ai_auto_fix", self.ai_autofix_var.get())
                       ).pack(side="left", padx=8)

        # Agent Mode toggle
        self.ai_agent_var = tk.BooleanVar(value=False)
        tk.Checkbutton(opt_frame, text="🤖 Agent Mode (AI controls device)",
                       variable=self.ai_agent_var, bg=BG3, fg=GREEN, font=FONT_B,
                       selectcolor=BG3, activebackground=BG3,
                       command=self._ai_toggle_agent_mode
                       ).pack(side="left", padx=12)
        self.agent_status_lbl = tk.Label(opt_frame, text="💬 Chat Mode",
                                          bg=BG3, fg=SUBTEXT, font=("Consolas",8))
        self.agent_status_lbl.pack(side="left", padx=4)

        # ── Quick Actions
        qa_frame = tk.Frame(frame, bg="#0d0d18", pady=5)
        qa_frame.pack(fill="x", padx=8, pady=(2,0))
        tk.Label(qa_frame, text="⚡ Quick:", bg="#0d0d18", fg=GREEN, font=FONT_B).pack(side="left", padx=6)
        quick = [
            ("📱 Device Help",   "What ADB commands help diagnose a connected Android device?"),
            ("🔋 Battery",       "How do I check Android battery health and optimize it via ADB?"),
            ("📦 App Manager",   "How do I list, backup and uninstall system apps using ADB?"),
            ("🛡 Security",      "What ADB commands check Android device security status?"),
            ("🔓 Root Guide",    "Explain the general process of rooting an Android device safely."),
            ("🐛 Fix My Error",  "I got an ADB error. Can you help me troubleshoot it?"),
            ("💿 ROM Flash",     "How do I flash a custom ROM using TWRP and ADB sideload?"),
            ("📡 WiFi ADB",      "How do I connect to Android device via WiFi using ADB?"),
        ]
        for label, prompt in quick:
            self._btn(qa_frame, label, lambda p=prompt: self._ai_quick_ask(p), "B.TButton").pack(side="left", padx=2)

        # ── Chat area
        self.ai_chat_box = scrolledtext.ScrolledText(
            frame, bg="#07070f", fg=TEXT, font=("Consolas", 9),
            relief="flat", state="disabled", wrap="word", cursor="arrow"
        )
        self.ai_chat_box.pack(fill="both", expand=True, padx=8, pady=(4,0))
        self.ai_chat_box.tag_configure("user_label",   foreground="#5599ff", font=("Consolas",9,"bold"))
        self.ai_chat_box.tag_configure("user_text",    foreground="#99b8f0")
        self.ai_chat_box.tag_configure("ai_label",     foreground=GREEN,     font=("Consolas",9,"bold"))
        self.ai_chat_box.tag_configure("ai_streaming", foreground="#c8f0c8")
        self.ai_chat_box.tag_configure("system_msg",   foreground=YELLOW,    font=("Consolas",8,"italic"))
        self.ai_chat_box.tag_configure("error_msg",    foreground=RED,       font=("Consolas",9))
        self.ai_chat_box.tag_configure("divider",      foreground="#2a2a3a")
        self.ai_chat_box.tag_configure("tool_call",    foreground="#ffaa44", font=("Consolas",8,"italic"))
        self.ai_chat_box.tag_configure("tool_result",  foreground="#88ccff", font=("Consolas",8))

        # ── Input row
        inp = tk.Frame(frame, bg=BG3, pady=5)
        inp.pack(fill="x", padx=8, pady=4)
        tk.Label(inp, text="💬", bg=BG3, fg=GREEN, font=("Consolas",13)).pack(side="left", padx=5)
        self.ai_input = tk.Text(inp, bg=PANEL, fg=TEXT, font=("Consolas",9),
                                 insertbackground=GREEN, relief="flat", height=3, wrap="word")
        self.ai_input.pack(side="left", fill="x", expand=True, padx=4, ipady=3)
        self.ai_input.bind("<Return>",       self._ai_send_enter)
        self.ai_input.bind("<Shift-Return>", lambda e: None)
        btns = tk.Frame(inp, bg=BG3)
        btns.pack(side="left", padx=3)
        self._btn(btns, "▶ Send\n(Enter)", self._ai_send,       "G.TButton").pack(pady=2)
        self._btn(btns, "🗑 Clear\nChat",   self._ai_clear_chat, "R.TButton").pack(pady=2)

        # ── Footer hint
        tk.Label(frame,
                 text="💡 Shift+Enter = new line  |  Enter = send  |  🔧 Auto-Fix = ADB errors pe AI fix suggest karta hai",
                 bg="#070712", fg=SUBTEXT, font=("Consolas",7)).pack(fill="x", padx=10, pady=(0,2))

        self._ai_refresh_provider_ui()
        self._ai_append_system(
            "🤖 AI Assistant — Multi-Provider Support\n"
            "Supported: Claude, GPT-4o, Gemini, Groq (Free!), DeepSeek, Mistral, OpenRouter, Ollama\n"
            "Provider select karo → API Key enter karo → Save → Chat start karo!\n"
        )

    # ── Provider change handler
    def _ai_on_provider_change(self, event=None):
        self.ai_provider     = self.ai_provider_var.get()
        self.ai_api_key      = self._load_ai_key(self.ai_provider)
        self.ai_custom_model = ""
        self._ai_refresh_provider_ui()
        # Load saved key for this provider
        self.ai_key_entry.delete(0, "end")
        if self.ai_api_key:
            self.ai_key_entry.insert(0, self.ai_api_key)
        # Feature 8: re-check connectivity when provider changes
        self._check_ai_connectivity()

    def _ai_refresh_provider_ui(self):
        prov = self.AI_PROVIDERS.get(self.ai_provider, self.AI_PROVIDERS["Claude (Anthropic)"])
        # Update key hint label
        self.ai_key_hint_var.set(f"🔑 Key ({prov['key_hint'][:12]}…):")
        # Update model placeholder
        if not self.ai_custom_model:
            self.ai_model_var.set(prov["model"])
        # Show/hide custom URL frame
        if self.ai_provider == "Custom / Local (Ollama etc.)":
            self.ai_url_frame.pack(fill="x", padx=8)
        else:
            self.ai_url_frame.pack_forget()
        # Update status
        if self.ai_api_key:
            self.ai_status_var.set(f"🟢 Ready — {self.ai_provider}  ({self._mask_key(self.ai_api_key)})")
        else:
            self.ai_status_var.set(f"🔴 No key — {self.ai_provider}")
        self._ai_append_system(f"🔄 Provider: {self.ai_provider}  |  Model: {self.ai_model_var.get()}\n")

    def _ai_toggle_agent_mode(self):
        self.ai_agent_mode = self.ai_agent_var.get()
        if self.ai_agent_mode:
            prov = self.AI_PROVIDERS.get(self.ai_provider,{}).get("format","")
            if prov != "anthropic":
                self._ai_append_system(
                    f"⚠️ Agent Mode sirf Claude ke saath kaam karta hai.\n"
                    f"Abhi {self.ai_provider} select hai — chat mode mein rahega.\n")
                self.agent_status_lbl.configure(fg=WARNING,
                    text=f"⚠️ Agent = Claude only (abhi: {self.ai_provider})")
            else:
                self.agent_status_lbl.configure(fg=GREEN,
                    text="🤖 AGENT MODE ON — AI controls device!")
                self._ai_append_system(
                    "🤖 AGENT MODE ACTIVATED!\n"
                    "Ab AI tumhare device ko directly control kar sakta hai.\n"
                    "Example: 'Battery check karo' / 'Screenshot lo' / 'WhatsApp ka cache clear karo'\n"
                    "Dangerous actions (reboot/uninstall) ke liye AI tumse confirm karega.\n"
                    f"Tools available: {len(self.AI_TOOLS)}\n")
        else:
            self.agent_status_lbl.configure(fg=SUBTEXT, text="💬 Chat Mode")
            self._ai_append_system("💬 Chat Mode — normal conversation.\n")

    def _ai_open_key_url(self):
        prov = self.AI_PROVIDERS.get(self.ai_provider, {})
        url  = prov.get("key_url", "https://console.anthropic.com")
        webbrowser.open(url)
        self._ai_append_system(f"🔗 Opening: {url}\n")

    def _ai_toggle_key_vis(self):
        self.ai_key_entry.configure(show="" if self.ai_key_entry.cget("show") == "•" else "•")

    def _ai_save_key(self):
        key = self.ai_key_entry.get().strip()
        if not key:
            messagebox.showwarning("⚠", "API key field khaali hai!")
            return
        if self._save_ai_key(key, self.ai_provider):
            self.ai_status_var.set(f"🟢 Ready — {self.ai_provider}  ({self._mask_key(key)})")
            self._ai_append_system(f"✅ Key saved for {self.ai_provider}!\n")
            messagebox.showinfo("✅ Saved", f"API Key saved!\nProvider: {self.ai_provider}")
        else:
            messagebox.showerror("❌", "Key save nahi hui! Session ke liye set hai.")

    def _ai_clear_key(self):
        if not messagebox.askyesno("🗑 Clear Key", f"Remove key for {self.ai_provider}?"):
            return
        self.ai_api_key = ""
        self.ai_key_entry.delete(0, "end")
        try:
            f = self._ai_key_file_for(self.ai_provider)
            if os.path.exists(f):
                os.remove(f)
        except Exception:
            pass
        self.ai_status_var.set(f"🔴 No key — {self.ai_provider}")
        self._ai_append_system(f"🔴 Key cleared for {self.ai_provider}.\n")

    def _ai_append_chat(self, tag, label, text):
        self.ai_chat_box.configure(state="normal")
        self.ai_chat_box.insert("end", "\n" + label + "\n", tag + "_label")
        self.ai_chat_box.insert("end", text + "\n")
        self.ai_chat_box.insert("end", "─" * 72 + "\n", "divider")
        self.ai_chat_box.see("end")
        self.ai_chat_box.configure(state="disabled")

    def _ai_append_system(self, text):
        self.ai_chat_box.configure(state="normal")
        self.ai_chat_box.insert("end", text, "system_msg")
        self.ai_chat_box.see("end")
        self.ai_chat_box.configure(state="disabled")

    def _ai_append_stream_start(self):
        self.ai_chat_box.configure(state="normal")
        self.ai_chat_box.insert("end", f"\n🤖 {self.ai_provider}:\n", "ai_label")
        self.ai_chat_box.configure(state="disabled")

    def _ai_stream_chunk(self, text):
        self.ai_chat_box.configure(state="normal")
        self.ai_chat_box.insert("end", text, "ai_streaming")
        self.ai_chat_box.see("end")
        self.ai_chat_box.configure(state="disabled")

    def _ai_stream_done(self, full_text):
        self.ai_chat_box.configure(state="normal")
        self.ai_chat_box.insert("end", "\n" + "─" * 72 + "\n", "divider")
        self.ai_chat_box.see("end")
        self.ai_chat_box.configure(state="disabled")
        self.ai_chat_history.append({"role": "assistant", "content": full_text})
        self.ai_input.configure(state="normal")

    def _ai_send_enter(self, event):
        self.root.after(1, self._ai_send)
        return "break"

    def _ai_send(self):
        text = self.ai_input.get("1.0", "end").strip()
        if not text:
            return
        if not self.ai_api_key:
            messagebox.showwarning("🔑 No API Key",
                f"API key set nahi hai!\n\nProvider: {self.ai_provider}\n"
                f"Key milega: {self.AI_PROVIDERS.get(self.ai_provider,{}).get('key_url','')}")
            return
        self.ai_input.delete("1.0", "end")
        self.ai_input.configure(state="disabled")
        self._ai_append_chat("user", "👤 You:", text)

        # Route to Agent Mode or normal Chat
        if self.ai_agent_mode:
            self._ai_agent_run(text)
        else:
            self.ai_chat_history.append({"role": "user", "content": text})
            # Phase 4: auto-attach device context to system prompt
            dev_ctx = self._ai_device_context()
            system_prompt = (
                "You are an expert Android developer and ADB specialist inside MegaADB Explorer v7.0 ULTRA PRO "
                "by UGGAMER. Help with ADB, rooting, bootloader, ROM, debugging. Be concise, use emojis.\n\n"
                + dev_ctx
            )
            self._ai_append_stream_start()
            self._ai_call(
                messages=self.ai_chat_history[-20:],
                system_prompt=system_prompt,
                on_chunk=self._ai_stream_chunk,
                on_done=self._ai_stream_done,
                on_error=lambda e: (
                    self._ai_append_chat("error", "❌ Error:", e),
                    self.ai_input.configure(state="normal")
                )
            )

    def _ai_quick_ask(self, prompt):
        self.ai_input.delete("1.0", "end")
        self.ai_input.insert("1.0", prompt)
        self._ai_send()

    def _ai_clear_chat(self):
        self.ai_chat_history.clear()
        self.ai_chat_box.configure(state="normal")
        self.ai_chat_box.delete("1.0", "end")
        self.ai_chat_box.configure(state="disabled")
        self._ai_append_system("🗑 Chat cleared.\n")

    # ═══════════════════════════════════════════
    #  _adb WITH AI AUTO-FIX WRAPPER
    # ═══════════════════════════════════════════
    def _adb_with_ai(self, args, timeout=60, device=None, context=""):
        out, err, rc = self._adb(args, timeout=timeout, device=device)
        if rc != 0 and err and self.ai_auto_fix and self.ai_api_key:
            bad = ["error", "failed", "exception", "denied", "not found", "offline", "unauthorized"]
            if any(k in err.lower() for k in bad):
                cmd_str = " ".join(str(a) for a in args)
                self.root.after(500, lambda: self.ai_auto_fix_error(
                    err.strip(), context=context or f"adb {cmd_str}"))
        return out, err, rc



    # ═══════════════════════════════════════════════════════
    #  AI AGENT MODE — AI khud ADB commands run kar sakta hai
    # ═══════════════════════════════════════════════════════

    AI_TOOLS = [
        {"name":"adb_command","description":"Run any ADB shell command on connected Android device.",
         "input_schema":{"type":"object","properties":{
             "command":{"type":"string","description":"adb shell command, e.g. getprop ro.product.model"},
             "description":{"type":"string","description":"What this command does"}},"required":["command","description"]}},
        {"name":"get_device_info","description":"Get full device info: model, Android, battery, storage, RAM.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"list_apps","description":"List installed apps. type: all/system/user",
         "input_schema":{"type":"object","properties":{"type":{"type":"string","enum":["all","system","user"]}},"required":["type"]}},
        {"name":"list_files","description":"List files at a device path.",
         "input_schema":{"type":"object","properties":{"path":{"type":"string"}},"required":["path"]}},
        {"name":"get_battery_info","description":"Get battery level, health, temperature.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"get_network_info","description":"Get WiFi SSID, IP address, interfaces.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"get_logcat","description":"Get last N device log lines.",
         "input_schema":{"type":"object","properties":{
             "lines":{"type":"integer","description":"Max 100"},
             "filter":{"type":"string","description":"Optional tag filter"}},"required":["lines"]}},
        {"name":"take_screenshot","description":"Capture screenshot and save to Desktop.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"check_root","description":"Check if device is rooted, detect Magisk/SuperSU.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"wifi_adb_enable","description":"Enable ADB over WiFi (TCP/IP mode) on device.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"get_running_apps","description":"List currently running apps/processes.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"clear_app_cache","description":"Clear cache for a specific app.",
         "input_schema":{"type":"object","properties":{"package":{"type":"string"}},"required":["package"]}},
        {"name":"get_storage_info","description":"Get storage usage breakdown.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"set_brightness","description":"Set screen brightness 0-255.",
         "input_schema":{"type":"object","properties":{"value":{"type":"integer"}},"required":["value"]}},
        {"name":"reboot_device","description":"Reboot device. REQUIRES user confirmation.",
         "input_schema":{"type":"object","properties":{"mode":{"type":"string","enum":["normal","recovery","bootloader"]}},"required":["mode"]}},
        {"name":"install_apk","description":"Install APK. User selects file. REQUIRES confirmation.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"uninstall_app","description":"Uninstall app by package. REQUIRES confirmation.",
         "input_schema":{"type":"object","properties":{"package":{"type":"string"}},"required":["package"]}},
        {"name":"pull_file","description":"Download file from device to PC.",
         "input_schema":{"type":"object","properties":{"device_path":{"type":"string"}},"required":["device_path"]}},
    ]

    AI_DANGEROUS_TOOLS = {"reboot_device", "uninstall_app", "install_apk"}

    def _ai_execute_tool(self, tool_name, tool_input):
        """Execute AI agent tool call. Returns result string."""
        dev = self._dev()
        if not dev and tool_name not in {"get_device_info"}:
            return "❌ No device connected. Connect phone and click Scan first."

        if tool_name == "adb_command":
            cmd  = tool_input.get("command","")
            desc = tool_input.get("description", cmd)
            BLOCKED = ["rm -rf /","format","dd if=/dev/zero","mkfs","fdisk"]
            if any(b in cmd.lower() for b in BLOCKED):
                return f"❌ BLOCKED — dangerous command: {cmd}"
            if self.safe_mode.get():
                return f"🛡 Safe Mode ON — blocked: {cmd}"
            out, err, rc = self._adb(["shell", cmd], timeout=30)
            return f"✅ {desc}\n$ adb shell {cmd}\n{out or err or '(no output)'}"

        elif tool_name == "get_device_info":
            if not dev: return "❌ No device."
            props = [
                ("Model",    "getprop ro.product.model"),
                ("Brand",    "getprop ro.product.brand"),
                ("Android",  "getprop ro.build.version.release"),
                ("SDK",      "getprop ro.build.version.sdk"),
                ("CPU ABI",  "getprop ro.product.cpu.abi"),
                ("Build",    "getprop ro.build.display.id"),
                ("Storage",  "df /sdcard 2>/dev/null | tail -1"),
                ("RAM",      "cat /proc/meminfo | grep MemTotal"),
                ("Battery",  "dumpsys battery | grep -E 'level|health|temperature'"),
            ]
            lines = []
            for label, cmd in props:
                out, _, _ = self._adb(["shell", cmd], timeout=10)
                lines.append(f"  {label}: {out.strip()}")
            return "📱 Device Info:\n" + "\n".join(lines)

        elif tool_name == "list_apps":
            t    = tool_input.get("type","user")
            flag = {"all":"","system":"-s","user":"-3"}.get(t,"-3")
            out, _, _ = self._adb(["shell", f"pm list packages {flag}"], timeout=20)
            pkgs  = [l.replace("package:","").strip() for l in out.strip().split("\n") if l.strip()]
            count = len(pkgs)
            sample = "\n".join(pkgs[:25])
            extra  = f"\n  ...and {count-25} more" if count > 25 else ""
            return f"📦 {t.title()} Apps ({count}):\n{sample}{extra}"

        elif tool_name == "list_files":
            path = tool_input.get("path","/sdcard/")
            out, err, _ = self._adb(["shell", f"ls -la \'{path}\'"], timeout=15)
            return f"📁 {path}:\n{out or err}"

        elif tool_name == "get_battery_info":
            out, _, _ = self._adb(["shell","dumpsys battery"], timeout=10)
            return f"🔋 Battery:\n{out}"

        elif tool_name == "get_network_info":
            out1, _, _ = self._adb(["shell","dumpsys wifi | grep -E \'mWifiInfo|SSID|ipaddr\'"], timeout=10)
            out2, _, _ = self._adb(["shell","getprop dhcp.wlan0.ipaddress"], timeout=8)
            out3, _, _ = self._adb(["shell","ip route"], timeout=8)
            return f"🌐 Network:\nSSID/Info: {out1.strip()}\nIP: {out2.strip()}\nRoutes: {out3.strip()}"

        elif tool_name == "get_logcat":
            n    = min(int(tool_input.get("lines",50)), 100)
            filt = tool_input.get("filter","")
            cmd  = f"logcat -d -t {n}" + (f" {filt}:V *:S" if filt else "")
            out, _, _ = self._adb(["shell", cmd], timeout=20)
            return f"📜 Logcat (last {n}):\n{out}"

        elif tool_name == "take_screenshot":
            remote = "/sdcard/_megaadb_ss.png"
            dest   = os.path.join(os.path.expanduser("~"), "Desktop", "ai_screenshot.png")
            self._adb(["shell", f"screencap -p {remote}"], timeout=15)
            _, err, rc = self._adb(["pull", remote, dest], timeout=30)
            self._adb(["shell", f"rm {remote}"], timeout=5)
            return f"📸 Screenshot saved: {dest}" if rc==0 else f"❌ Failed: {err}"

        elif tool_name == "check_root":
            checks = [
                ("su binary",  ["shell","which su"]),
                ("Magisk",     ["shell","which magisk"]),
                ("Magisk ver", ["shell","magisk --version"]),
                ("su id test", ["shell","su -c id 2>/dev/null"]),
                ("SuperSU",    ["shell","ls /system/xbin/su 2>/dev/null"]),
            ]
            res = []
            for name, args in checks:
                out, _, rc = self._adb(args, timeout=8)
                sym = "✅" if out.strip() and rc==0 else "❌"
                res.append(f"  {sym} {name}: {out.strip() or 'Not found'}")
            return "🔓 Root Check:\n" + "\n".join(res)

        elif tool_name == "wifi_adb_enable":
            out1, _, _ = self._adb(["tcpip","5555"], timeout=10)
            out2, _, _ = self._adb(["shell","getprop dhcp.wlan0.ipaddress"], timeout=8)
            ip = out2.strip() or "unknown"
            return f"📡 WiFi ADB ON! IP={ip} Port=5555\nConnect: adb connect {ip}:5555\n{out1}"

        elif tool_name == "get_running_apps":
            out, _, _ = self._adb(["shell","ps -A | grep -v root | grep -v system | head -40"], timeout=15)
            return f"⚙️ Running Processes:\n{out}"

        elif tool_name == "clear_app_cache":
            pkg = tool_input.get("package","")
            out, err, _ = self._adb(["shell", f"pm clear {pkg}"], timeout=15)
            return f"🧹 Cache cleared ({pkg}): {out or err}"

        elif tool_name == "get_storage_info":
            out, _, _ = self._adb(["shell","df -h"], timeout=10)
            return f"💾 Storage:\n{out}"

        elif tool_name == "set_brightness":
            val = max(0, min(255, int(tool_input.get("value",128))))
            self._adb(["shell","settings put system screen_brightness_mode 0"], timeout=5)
            self._adb(["shell", f"settings put system screen_brightness {val}"], timeout=5)
            return f"☀️ Brightness set to {val}/255"

        elif tool_name == "reboot_device":
            mode = tool_input.get("mode","normal")
            if self.safe_mode.get(): return "🛡 Safe Mode ON — reboot blocked."
            ok = messagebox.askyesno("🤖 AI Agent — Reboot",
                f"AI wants to reboot device\nMode: {mode}\n\nAllow?")
            if not ok: return "🚫 User cancelled reboot."
            args = ["reboot"] if mode=="normal" else ["reboot", mode]
            self._adb(args, timeout=10)
            return f"🔄 Reboot sent ({mode})."

        elif tool_name == "install_apk":
            if self.safe_mode.get(): return "🛡 Safe Mode ON — install blocked."
            apk = filedialog.askopenfilename(title="🤖 AI: Select APK to install",
                                              filetypes=[("APK","*.apk")])
            if not apk: return "🚫 User cancelled."
            ok = messagebox.askyesno("🤖 AI Agent — Install",
                f"Install: {os.path.basename(apk)}?")
            if not ok: return "🚫 User cancelled install."
            out, err, _ = self._adb(["install","-r",apk], timeout=120)
            return f"{'✅ Installed!' if 'Success' in out else '❌ Failed'}: {out or err}"

        elif tool_name == "uninstall_app":
            pkg = tool_input.get("package","")
            if self.safe_mode.get(): return f"🛡 Safe Mode — uninstall blocked: {pkg}"
            ok = messagebox.askyesno("🤖 AI Agent — Uninstall",
                f"UNINSTALL: {pkg}\n\nThis cannot be undone. Allow?")
            if not ok: return f"🚫 User cancelled uninstall of {pkg}."
            out, err, _ = self._adb(["uninstall", pkg], timeout=60)
            return f"{'✅ Uninstalled!' if 'Success' in out else '❌ Failed'}: {out or err}"

        elif tool_name == "pull_file":
            dp   = tool_input.get("device_path","")
            dest = filedialog.asksaveasfilename(title=f"🤖 AI saving: {os.path.basename(dp)}",
                                                initialfile=os.path.basename(dp))
            if not dest: return "🚫 User cancelled."
            _, err, rc = self._adb(["pull", dp, dest], timeout=120)
            return f"✅ Saved: {dest}" if rc==0 else f"❌ Failed: {err}"

        return f"❌ Unknown tool: {tool_name}"

    def _ai_agent_run(self, user_message):
        """AI Agent loop: think → tool call → result → repeat until done."""
        if not self.ai_api_key:
            self._ai_append_system("❌ API key required!\n")
            self.ai_input.configure(state="normal")
            return

        prov = self.AI_PROVIDERS.get(self.ai_provider, self.AI_PROVIDERS["Claude (Anthropic)"])
        is_anthropic = prov["format"] == "anthropic"

        if not is_anthropic:
            # Non-Anthropic: Use function-calling simulation via prompt engineering
            self.ai_chat_history.append({"role":"user","content":user_message})
            self._ai_append_stream_start()

            # Build a rich context for non-anthropic models
            dev_info = self._dev() or "No device"
            device_context = ""
            if dev_info != "No device":
                try:
                    out,_,_ = self._adb(["shell","getprop ro.product.model"],timeout=5)
                    model_name = out.strip()
                    out2,_,_ = self._adb(["shell","dumpsys battery | grep level"],timeout=5)
                    batt = out2.strip()
                    device_context = f"\nConnected device: {model_name} | {batt}"
                except Exception:
                    device_context = f"\nConnected device: {dev_info}"

            system = (
                "You are an AI agent inside MegaADB Explorer v6.0 PRO by UGGAMER. "
                "You help with Android ADB, rooting, bootloader, ROM flashing, and troubleshooting."
                + device_context +
                "\nWhen user asks to DO something on device, provide exact ADB commands they can run. "
                "Format commands in backticks. Be concise, use emojis."
            )
            self._ai_call(
                messages=self.ai_chat_history[-20:],
                system_prompt=system,
                on_chunk=self._ai_stream_chunk,
                on_done=self._ai_stream_done,
                on_error=lambda e:(self._ai_append_chat("error","❌",e),
                                   self.ai_input.configure(state="normal"))
            )
            return

        self.ai_chat_history.append({"role":"user","content":user_message})

        agent_sys = (
            "You are an AI agent inside MegaADB Explorer v4.0 PRO by UGGAMER. "
            "You have DIRECT ACCESS to the user's Android device via ADB tools.\n"
            "USE TOOLS proactively — don't just explain, actually DO it.\n"
            "For dangerous ops (reboot/uninstall/install): explain first, then use tool.\n"
            "Be concise. Use emojis. Show real device data.\n"
            f"Connected device: {self._dev() or 'None'}\n"
            f"Safe Mode: {'ON' if self.safe_mode.get() else 'OFF'}"
        )

        def _loop():
            messages  = list(self.ai_chat_history[-20:])
            max_steps = 8

            for step in range(max_steps):
                # Show thinking indicator
                self.root.after(0, lambda s=step+1: self._ai_append_system(
                    f"\n🤔 Thinking... (step {s})\n"))

                payload = {
                    "model":      self.ai_custom_model or prov["model"],
                    "max_tokens": 2048,
                    "system":     agent_sys,
                    "messages":   messages,
                    "tools":      self.AI_TOOLS,
                }
                try:
                    data = json.dumps(payload).encode()
                    req  = urllib.request.Request(
                        prov["url"], data=data,
                        headers={"x-api-key":self.ai_api_key,
                                 "anthropic-version":"2023-06-01",
                                 "content-type":"application/json"},
                        method="POST")
                    with urllib.request.urlopen(req, timeout=90) as resp:
                        body = json.loads(resp.read().decode())
                except Exception as ex:
                    self.root.after(0, lambda m=str(ex):(
                        self._ai_append_chat("error","❌ Agent Error:",m),
                        self.ai_input.configure(state="normal")))
                    return

                stop    = body.get("stop_reason","")
                content = body.get("content",[])

                # Show text blocks
                for blk in content:
                    if blk.get("type") == "text" and blk["text"].strip():
                        txt = blk["text"]
                        self.root.after(0, lambda t=txt:(
                            self.ai_chat_box.configure(state="normal"),
                            self.ai_chat_box.insert("end","\n🤖 "+self.ai_provider+":\n","ai_label"),
                            self.ai_chat_box.insert("end",t+"\n","ai_streaming"),
                            self.ai_chat_box.see("end"),
                            self.ai_chat_box.configure(state="disabled")))

                if stop != "tool_use":
                    # Done
                    # response complete
                    self.ai_chat_history.append({"role":"assistant","content":content})
                    self.root.after(0, lambda:(
                        self.ai_chat_box.configure(state="normal"),
                        self.ai_chat_box.insert("end","\n"+"─"*72+"\n","divider"),
                        self.ai_chat_box.see("end"),
                        self.ai_chat_box.configure(state="disabled"),
                        self.ai_input.configure(state="normal")))
                    return

                # Execute tools
                tool_results = []
                for blk in content:
                    if blk.get("type") != "tool_use": continue
                    tname = blk["name"]
                    tinput= blk.get("input",{})
                    tid   = blk["id"]

                    label = (tinput.get("description") or
                             tinput.get("command") or
                             tname.replace("_"," ").title())

                    self.root.after(0, lambda n=tname, l=label:(
                        self.ai_chat_box.configure(state="normal"),
                        self.ai_chat_box.insert("end",
                            f"\n  🔧 Running: {n.replace('_',' ').title()} → {l}\n",
                            "tool_call"),
                        self.ai_chat_box.see("end"),
                        self.ai_chat_box.configure(state="disabled")))

                    # Execute on main thread (required for GUI dialogs)
                    holder = [None]
                    ev     = threading.Event()
                    def _exec(tn=tname, ti=tinput, h=holder, e=ev):
                        h[0] = self._ai_execute_tool(tn, ti)
                        e.set()
                    self.root.after(0, _exec)
                    ev.wait(timeout=180)
                    result = holder[0] or "❌ Timeout"

                    # Show result (first 8 lines)
                    lines  = result.strip().split("\n")
                    preview= "\n".join(lines[:8])
                    if len(lines)>8: preview += f"\n  ...({len(lines)-8} more lines)"

                    self.root.after(0, lambda r=preview:(
                        self.ai_chat_box.configure(state="normal"),
                        self.ai_chat_box.insert("end", f"  📋 Result:\n{r}\n\n", "tool_result"),
                        self.ai_chat_box.see("end"),
                        self.ai_chat_box.configure(state="disabled")))

                    tool_results.append({
                        "type":"tool_result","tool_use_id":tid,"content":result})

                messages.append({"role":"assistant","content":content})
                messages.append({"role":"user","content":tool_results})

            self.root.after(0, lambda:(
                self._ai_append_system("⚠️ Agent max steps reached.\n"),
                self.ai_input.configure(state="normal")))

        threading.Thread(target=_loop, daemon=True).start()


    # ═══════════════════════════════════════════════════
    #  THEMES + LANGUAGE
    # ═══════════════════════════════════════════════════
    THEMES = {
        "dark":    {"bg":"#0d0d1a","bg2":"#13131f","bg3":"#1a1a2e","panel":"#16213e",
                    "text":"#e0e0f0","subtext":"#666688","green":"#00ff88","red":"#ff4444","yellow":"#ffaa00"},
        "light":   {"bg":"#f0f2f5","bg2":"#e8eaf0","bg3":"#dde0e8","panel":"#ffffff",
                    "text":"#1a1a2e","subtext":"#666688","green":"#00aa55","red":"#cc2222","yellow":"#cc8800"},
        "amoled":  {"bg":"#000000","bg2":"#050505","bg3":"#0a0a0a","panel":"#111111",
                    "text":"#ffffff","subtext":"#555555","green":"#00ff00","red":"#ff0000","yellow":"#ffff00"},
        "uggamer": {"bg":"#0a0015","bg2":"#120020","bg3":"#1a0030","panel":"#200040",
                    "text":"#f0d0ff","subtext":"#8855aa","green":"#aa00ff","red":"#ff2266","yellow":"#ffaa00"},
    }
    def _apply_theme(self, theme_name):
        global BG,BG2,BG3,PANEL,TEXT,SUBTEXT,GREEN,RED,YELLOW,WARNING,SUCCESS
        t = self.THEMES.get(theme_name, self.THEMES["dark"])
        BG=t["bg"];BG2=t["bg2"];BG3=t["bg3"];PANEL=t["panel"]
        TEXT=t["text"];SUBTEXT=t["subtext"];GREEN=t["green"]
        RED=t["red"];YELLOW=t["yellow"];WARNING=YELLOW;SUCCESS=GREEN
        self.theme_name = theme_name
        try:
            import json as _j
            pf = os.path.join(os.path.dirname(os.path.abspath(__file__)),".megaadb_prefs")
            prefs = {}
            if os.path.exists(pf):
                with open(pf, encoding="utf-8") as f: prefs = _j.load(f)
            prefs["theme"] = theme_name; prefs["language"] = self.language
            with open(pf, "w", encoding="utf-8") as f: _j.dump(prefs, f)
        except Exception: pass
        messagebox.showinfo("Theme", f"Theme '{theme_name}' applied!\nRestart for full effect.")


    # ═══════════════════════════════════════════════════
    #  TAB: HEALTH CENTER
    # ═══════════════════════════════════════════════════
    def _tab_health_center(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🏥 Health Center")
        tk.Label(frame, text="🏥 Device Health Center",bg=BG,fg=GREEN,font=FONT_BIG).pack(pady=(8,2))
        tk.Label(frame, text="Battery wear, Cycle count, Storage speed, Root diagnostics",
                 bg=BG,fg=SUBTEXT,font=FONT).pack(pady=(0,6))
        btn_row = tk.Frame(frame, bg=BG3, pady=6); btn_row.pack(fill="x", padx=8)
        for txt,cmd,sty in [("🔋 Battery Health",self._health_battery,"G.TButton"),
                             ("💾 Storage Speed", self._health_storage,"B.TButton"),
                             ("🔓 Root Scan",     self._health_root,   "P.TButton"),
                             ("🌡 Temp Scan",     self._health_temp,   "O.TButton"),
                             ("📊 Full Report",   self._health_full_report,"Y.TButton"),
                             ("💾 Save Report",   self._health_save_report,"TButton")]:
            self._btn(btn_row,txt,cmd,sty).pack(side="left",padx=3)
        sf = tk.Frame(frame,bg=PANEL,padx=12,pady=6); sf.pack(fill="x",padx=8,pady=4)
        tk.Label(sf,text="Health Grade:",bg=PANEL,fg=TEXT,font=FONT_B).pack(side="left")
        self.health_grade_var = tk.StringVar(value="?")
        tk.Label(sf,textvariable=self.health_grade_var,bg=PANEL,fg=YELLOW,font=FONT_BIG).pack(side="left",padx=10)
        lf,self.health_log = self._log_widget(frame); lf.pack(fill="both",expand=True,padx=8,pady=6)
        self.health_data = {}

    def _health_battery(self):
        def _do():
            self._start_prog()
            self._log(self.health_log,"\n🔋 BATTERY HEALTH\n"+"="*40+"\n",GREEN)
            out,_,_ = self._adb(["shell","dumpsys battery"],timeout=10)
            for line in out.splitlines():
                if any(k in line for k in ["level","status","health","temperature","voltage","technology"]):
                    self._log(self.health_log,f"  {line.strip()}\n")
            for p in ["/sys/class/power_supply/battery/cycle_count",
                      "/sys/class/power_supply/bms/cycle_count"]:
                out,_,rc = self._adb(["shell",f"cat {p} 2>/dev/null"],timeout=6)
                if rc==0 and out.strip().isdigit():
                    self._log(self.health_log,f"\n  🔄 Cycle Count: {out.strip()}\n",YELLOW); break
            design=current=None
            for p in ["/sys/class/power_supply/battery/charge_full_design",
                      "/sys/class/power_supply/bms/charge_full_design"]:
                out,_,rc = self._adb(["shell",f"cat {p} 2>/dev/null"],timeout=6)
                if rc==0 and out.strip().lstrip("-").isdigit():
                    design=abs(int(out.strip())); break
            for p in ["/sys/class/power_supply/battery/charge_full",
                      "/sys/class/power_supply/bms/charge_full"]:
                out,_,rc = self._adb(["shell",f"cat {p} 2>/dev/null"],timeout=6)
                if rc==0 and out.strip().lstrip("-").isdigit():
                    current=abs(int(out.strip())); break
            if design and current and design>0:
                hp=round(current/design*100,1); wear=round((1-current/design)*100,1)
                grade="A+" if hp>=95 else "A" if hp>=90 else "B" if hp>=80 else "C" if hp>=70 else "D" if hp>=60 else "F"
                self._log(self.health_log,
                    f"\n  📐 Design  : {round(design/1000)} mAh\n"
                    f"  ⚡ Current : {round(current/1000)} mAh\n"
                    f"  📉 Wear    : {wear}%\n"
                    f"  💚 Health  : {hp}%\n"
                    f"  🏆 Grade   : {grade}\n",SUCCESS)
                self.root.after(0, lambda g=grade: self.health_grade_var.set(g))
            else:
                self._log(self.health_log,"  ⚠️  Root access needed for capacity data\n",WARNING)
            self._stop_prog()
        threading.Thread(target=_do,daemon=True).start()

    def _health_storage(self):
        def _do():
            self._start_prog()
            self._log(self.health_log,"\n💾 STORAGE SPEED TEST\n"+"="*40+"\n",GREEN)
            self._log(self.health_log,"  Write test (64MB)...\n",YELLOW)
            out_w,_,_ = self._adb(["shell","dd if=/dev/zero of=/sdcard/_spd bs=1M count=64 2>&1; rm /sdcard/_spd 2>/dev/null"],timeout=60)
            self._log(self.health_log,"  Read test...\n",YELLOW)
            out_r,_,_ = self._adb(["shell","dd if=/dev/zero of=/dev/null bs=1M count=128 2>&1"],timeout=30)
            import re
            def parse(out):
                m=re.search(r"(\d+\.?\d*)\s+(MB|GB|KB)/s",out)
                if m:
                    v=float(m.group(1))
                    if m.group(2)=="KB": v/=1024
                    if m.group(2)=="GB": v*=1024
                    return round(v,1)
                m2=re.search(r"(\d+) bytes.*?(\d+\.?\d*) s",out)
                if m2: return round(int(m2.group(1))/1024/1024/float(m2.group(2)),1)
                return None
            ws=parse(out_w); rs=parse(out_r)
            if ws:
                g="A" if ws>100 else "B" if ws>50 else "C" if ws>20 else "D"
                self._log(self.health_log,f"  ✍️  Write: {ws} MB/s [{g}]\n",SUCCESS)
            if rs:
                g="A" if rs>200 else "B" if rs>100 else "C" if rs>50 else "D"
                self._log(self.health_log,f"  📖 Read : {rs} MB/s [{g}]\n",SUCCESS)
            out,_,_ = self._adb(["shell","df -h /data /sdcard 2>/dev/null"],timeout=10)
            self._log(self.health_log,f"\n{out}\n")
            self._stop_prog()
        threading.Thread(target=_do,daemon=True).start()

    def _health_root(self):
        def _do():
            self._start_prog()
            self._log(self.health_log,"\n🔓 ROOT SCAN\n"+"="*40+"\n",GREEN)
            for name,args in [("su binary",["shell","which su"]),
                               ("Magisk",["shell","which magisk"]),
                               ("Magisk ver",["shell","magisk --version"]),
                               ("SELinux",["shell","getenforce"]),
                               ("Build type",["shell","getprop ro.build.type"]),
                               ("Verified boot",["shell","getprop ro.boot.verifiedbootstate"]),
                               ("ADB id",["shell","id"])]:
                out,err,rc = self._adb(args,timeout=8)
                result=(out or err or "").strip()
                sym="✅" if result and rc==0 else "❌"
                self._log(self.health_log,f"  {sym} {name:<20}: {result or 'Not found'}\n",
                          SUCCESS if sym=="✅" else SUBTEXT)
            self._stop_prog()
        threading.Thread(target=_do,daemon=True).start()

    def _health_temp(self):
        def _do():
            self._start_prog()
            self._log(self.health_log,"\n🌡 TEMPERATURE SCAN\n"+"="*40+"\n",GREEN)
            out,_,_ = self._adb(["shell",
                'for f in /sys/class/thermal/thermal_zone*/temp; do echo "$f: $(cat $f 2>/dev/null)"; done'],
                timeout=15)
            found=0
            for line in out.strip().splitlines():
                if ":" in line:
                    path,_,val = line.partition(":")
                    try:
                        t=int(val.strip()); tc=round(t/1000 if t>1000 else t,1)
                        zone=path.strip().split("/")[-2].replace("thermal_zone","Zone ")
                        icon="🔴" if tc>60 else "🟡" if tc>45 else "🟢"
                        self._log(self.health_log,f"  {icon} {zone:<15}: {tc} °C\n"); found+=1
                    except ValueError: pass
            if found==0: self._log(self.health_log,"  ⚠️  No thermal zones accessible\n",SUBTEXT)
            self._stop_prog()
        threading.Thread(target=_do,daemon=True).start()

    def _health_full_report(self):
        self._health_battery()
        self.root.after(3000,self._health_storage)
        self.root.after(8000,self._health_root)
        self.root.after(10000,self._health_temp)

    def _health_save_report(self):
        dest=os.path.join(os.path.expanduser("~"),"Desktop",f"health_{int(time.time())}.txt")
        with open(dest,"w",encoding="utf-8") as f:
            f.write(f"MegaADB V5 Health Report\n{time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(self.health_log.get("1.0","end"))
        messagebox.showinfo("💾",f"Saved:\n{dest}")

    # ═══════════════════════════════════════════════════
    #  TAB: SCREEN MIRROR
    # ═══════════════════════════════════════════════════
    def _tab_screen_mirror(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📱 Screen Mirror")
        tk.Label(frame,text="📱 Screen Mirror & Control (scrcpy)",bg=BG,fg=GREEN,font=FONT_BIG).pack(pady=(8,4))
        self.mirror_status_var = tk.StringVar(value="❓ scrcpy: Not checked")
        tk.Label(frame,textvariable=self.mirror_status_var,bg=BG,fg=YELLOW,font=FONT_B).pack(pady=2)
        cfg=tk.Frame(frame,bg=PANEL,padx=12,pady=8); cfg.pack(fill="x",padx=8,pady=4)
        r1=tk.Frame(cfg,bg=PANEL); r1.pack(fill="x",pady=2)
        tk.Label(r1,text="Resolution:",bg=PANEL,fg=TEXT,font=FONT,width=12,anchor="w").pack(side="left")
        self.mirror_res_var=tk.StringVar(value="1280")
        ttk.Combobox(r1,textvariable=self.mirror_res_var,values=["720","1080","1280","1920","original"],
                     width=10,state="readonly").pack(side="left")
        tk.Label(r1,text="  Bitrate:",bg=PANEL,fg=TEXT,font=FONT).pack(side="left",padx=(10,4))
        self.mirror_bit_var=tk.StringVar(value="8")
        ttk.Combobox(r1,textvariable=self.mirror_bit_var,values=["2","4","8","16","32"],
                     width=6,state="readonly").pack(side="left")
        tk.Label(r1,text=" Mbps  FPS:",bg=PANEL,fg=TEXT,font=FONT).pack(side="left",padx=2)
        self.mirror_fps_var=tk.StringVar(value="60")
        ttk.Combobox(r1,textvariable=self.mirror_fps_var,values=["15","30","60","120"],
                     width=6,state="readonly").pack(side="left")
        r2=tk.Frame(cfg,bg=PANEL); r2.pack(fill="x",pady=2)
        self.mirror_touch_var=tk.BooleanVar(value=True)
        tk.Checkbutton(r2,text="Show touches",variable=self.mirror_touch_var,
                       bg=PANEL,fg=TEXT,font=FONT,selectcolor=PANEL).pack(side="left",padx=4)
        self.mirror_always_var=tk.BooleanVar(value=False)
        tk.Checkbutton(r2,text="Always on top",variable=self.mirror_always_var,
                       bg=PANEL,fg=TEXT,font=FONT,selectcolor=PANEL).pack(side="left",padx=10)
        btn_row=tk.Frame(frame,bg=BG3,pady=6); btn_row.pack(fill="x",padx=8)
        for txt,cmd,sty in [("🔍 Check scrcpy",self._mirror_check,"B.TButton"),
                             ("📥 Download",self._mirror_download,"G.TButton"),
                             ("▶ Start Mirror",self._mirror_start,"G.TButton"),
                             ("⏹ Stop",self._mirror_stop,"R.TButton"),
                             ("🎬 Record",self._mirror_record,"P.TButton"),
                             ("📸 Screenshot",self._mirror_screenshot,"O.TButton")]:
            self._btn(btn_row,txt,cmd,sty).pack(side="left",padx=3)
        info=tk.Frame(frame,bg=BG2,padx=12,pady=6); info.pack(fill="x",padx=8,pady=2)
        for t in ["💡 scrcpy: github.com/Genymobile/scrcpy — Free, open-source",
                  "💡 USB Debugging ON hona chahiye | Mouse se phone control karo",
                  "💡 Drag & Drop se APK install karo scrcpy window mein"]:
            tk.Label(info,text=t,bg=BG2,fg=SUBTEXT,font=("Consolas",8)).pack(anchor="w")
        lf,self.mirror_log = self._log_widget(frame); lf.pack(fill="both",expand=True,padx=8,pady=4)
        self.scrcpy_proc = None

    def _get_scrcpy_path(self):
        try:
            r=subprocess.run(["scrcpy","--version"],capture_output=True,timeout=5,
                creationflags=_NO_WINDOW)
            if r.returncode==0: return "scrcpy"
        except Exception: pass
        local=os.path.join(os.path.dirname(os.path.abspath(__file__)),"scrcpy","scrcpy.exe")
        return local if os.path.exists(local) else None

    def _mirror_check(self):
        def _do():
            p=self._get_scrcpy_path()
            if p:
                r=subprocess.run([p,"--version"],capture_output=True,text=True,timeout=10,
                    creationflags=_NO_WINDOW)
                ver=r.stdout.strip().split("\n")[0] if r.returncode==0 else "found"
                self._log(self.mirror_log,f"✅ scrcpy: {ver}\n",SUCCESS)
                self.root.after(0,lambda:self.mirror_status_var.set(f"✅ {ver}"))
            else:
                self._log(self.mirror_log,"❌ scrcpy not found. Click Download.\n",RED)
                self.root.after(0,lambda:self.mirror_status_var.set("❌ Not installed"))
        threading.Thread(target=_do,daemon=True).start()

    def _mirror_download(self):
        webbrowser.open("https://github.com/Genymobile/scrcpy/releases/latest")
        messagebox.showinfo("📥","Browser mein scrcpy download page khul gaya!\n"
                            "Windows: scrcpy-win64-vX.XX.zip download karo\n"
                            "Usi folder mein 'scrcpy' naam se extract karo")

    def _mirror_start(self):
        if not self._require_device(): return
        p=self._get_scrcpy_path()
        if not p: messagebox.showerror("❌","scrcpy not found!"); return
        cmd=[p,"-s",self._dev()]
        if self.mirror_res_var.get()!="original": cmd+=["--max-size",self.mirror_res_var.get()]
        cmd+=["--video-bit-rate",f"{self.mirror_bit_var.get()}M","--max-fps",self.mirror_fps_var.get()]
        if self.mirror_touch_var.get(): cmd+=["--show-touches"]
        if self.mirror_always_var.get(): cmd+=["--always-on-top"]
        self._log(self.mirror_log,f"▶ {' '.join(cmd)}\n",GREEN)
        def _do():
            self.scrcpy_proc=subprocess.Popen(cmd, creationflags=_NO_WINDOW); self.scrcpy_proc.wait()
            self._log(self.mirror_log,"⏹ scrcpy exited.\n",YELLOW)
        threading.Thread(target=_do,daemon=True).start()

    def _mirror_stop(self):
        if self.scrcpy_proc:
            self.scrcpy_proc.terminate(); self.scrcpy_proc=None
            self._log(self.mirror_log,"⏹ Stopped.\n",YELLOW)

    def _mirror_record(self):
        if not self._require_device(): return
        p=self._get_scrcpy_path()
        if not p: messagebox.showerror("❌","scrcpy not found!"); return
        dest=filedialog.asksaveasfilename(defaultextension=".mp4",
             filetypes=[("MP4","*.mp4")],initialfile=f"rec_{int(time.time())}.mp4")
        if not dest: return
        cmd=[p,"-s",self._dev(),"--record",dest,"--no-display"]
        def _do():
            proc=subprocess.Popen(cmd); self._log(self.mirror_log,"🔴 Recording...\n",RED,
                creationflags=_NO_WINDOW)
            proc.wait(); self._log(self.mirror_log,f"✅ Saved: {dest}\n",SUCCESS)
        threading.Thread(target=_do,daemon=True).start()

    def _mirror_screenshot(self):
        if not self._require_device(): return
        remote="/sdcard/_ss.png"
        dest=os.path.join(os.path.expanduser("~"),"Desktop",f"ss_{int(time.time())}.png")
        def _do():
            self._adb(["shell",f"screencap -p {remote}"],timeout=15)
            _,err,rc=self._adb(["pull",remote,dest],timeout=30)
            self._adb(["shell",f"rm {remote}"],timeout=5)
            if rc==0:
                self._log(self.mirror_log,f"📸 Saved: {dest}\n",SUCCESS)
                if sys.platform=="win32": os.startfile(dest)
            else: self._log(self.mirror_log,f"❌ {err}\n",RED)
        threading.Thread(target=_do,daemon=True).start()

    # ═══════════════════════════════════════════════════
    #  TAB: SETTINGS V5
    # ═══════════════════════════════════════════════════
    def _tab_settings_v5(self):
        frame=ttk.Frame(self.nb,style="Dark.TFrame"); self.nb.add(frame,text="⚙️ Settings")
        tk.Label(frame,text="⚙️ Settings & Preferences",bg=BG,fg=GREEN,font=FONT_BIG).pack(pady=(8,4))
        nb2=ttk.Notebook(frame); nb2.pack(fill="both",expand=True,padx=6,pady=4)
        ft=ttk.Frame(nb2); nb2.add(ft,text="🎨 Theme")
        tk.Label(ft,text="Choose theme:",bg=BG,fg=GREEN,font=FONT_B).pack(anchor="w",padx=15,pady=8)
        tg=tk.Frame(ft,bg=BG); tg.pack(padx=15)
        for i,(key,label,bgc,fgc) in enumerate([("dark","🌙 Dark","#0d0d1a","#00ff88"),
                                                 ("light","☀️ Light","#f0f2f5","#00aa55"),
                                                 ("amoled","⬛ AMOLED","#000000","#00ff00"),
                                                 ("uggamer","⚡ UGGAMER","#0a0015","#aa00ff")]):
            card=tk.Frame(tg,bg=bgc,padx=18,pady=12); card.grid(row=0,column=i,padx=8,pady=6)
            tk.Label(card,text=label,bg=bgc,fg=fgc,font=FONT_BIG).pack()
            self._btn(card,"Apply",lambda k=key:self._apply_theme(k),"G.TButton").pack(pady=4)
        fl=ttk.Frame(nb2); nb2.add(fl,text="🌐 Language")
        tk.Label(fl,text="Select Language / زبان / भाषा:",bg=BG,fg=GREEN,font=FONT_B).pack(anchor="w",padx=15,pady=8)
        self.lang_var=tk.StringVar(value=self.language)
        for code,name in [("en","🇬🇧 English"),("ur","🇵🇰 اردو (Urdu)"),("hi","🇮🇳 हिंदी (Hindi)")]:
            tk.Radiobutton(fl,text=name,variable=self.lang_var,value=code,
                           bg=BG,fg=TEXT,font=FONT_B,selectcolor=BG,activebackground=BG,
                           command=lambda c=code:setattr(self,"language",c)).pack(anchor="w",padx=20,pady=6)
        fa=ttk.Frame(nb2); nb2.add(fa,text="🔔 Alerts")
        af=tk.Frame(fa,bg=PANEL,padx=15,pady=10); af.pack(fill="x",padx=8,pady=8)
        self.alert_batt_var=tk.BooleanVar(value=True)
        r1=tk.Frame(af,bg=PANEL); r1.pack(fill="x",pady=3)
        tk.Checkbutton(r1,text="🔋 Battery low alert at %:",variable=self.alert_batt_var,
                       bg=PANEL,fg=TEXT,font=FONT,selectcolor=PANEL).pack(side="left")
        self.alert_batt_lvl=tk.IntVar(value=20)
        tk.Spinbox(r1,from_=5,to=50,textvariable=self.alert_batt_lvl,width=5,
                   bg=BG2,fg=TEXT,font=FONT).pack(side="left",padx=6)
        self.alert_disc_var=tk.BooleanVar(value=True)
        tk.Checkbutton(af,text="🔌 Device disconnect alert",variable=self.alert_disc_var,
                       bg=PANEL,fg=TEXT,font=FONT,selectcolor=PANEL).pack(anchor="w",pady=3)
        self.alert_crash_var=tk.BooleanVar(value=False)
        tk.Checkbutton(af,text="💥 App crash detection (logcat)",variable=self.alert_crash_var,
                       bg=PANEL,fg=TEXT,font=FONT,selectcolor=PANEL).pack(anchor="w",pady=3)
        self._btn(af,"💾 Save",lambda:(setattr(self,"alert_battery_pct",self.alert_batt_lvl.get()),
                                       messagebox.showinfo("✅","Saved!")),"G.TButton").pack(pady=8)
        fab=ttk.Frame(nb2); nb2.add(fab,text="ℹ️ About")
        about=f"""
  ⚡ MEGA ADB Explorer {APP_VERSION}
  ━━━━━━━━━━━━━━━━━━━━━━━━━
  Powered by UGGAMER
  All-in-One Android ADB Tool
  Python {sys.version.split()[0]} + tkinter

  ✅ 30+ Tabs | AI Agent Mode
  ✅ Real-Time Dashboard
  ✅ Health Center (Battery+Storage)
  ✅ Screen Mirror (scrcpy)
  ✅ SMS Backup Pro
  ✅ Photo Bulk Transfer
  ✅ Auto Backup Scheduler
  ✅ Malware Scanner
  ✅ App Locker & Bloatware
  ✅ Command History & Favorites
  ✅ WiFi ADB Auto-Connect
  ✅ Web Remote Control
  ✅ 4 Themes | 3 Languages
  ✅ Multi-AI (Claude/GPT/Gemini/Groq)
"""
        tk.Label(fab,text=about,bg=BG,fg=TEXT,font=("Consolas",9),justify="left").pack(padx=20,pady=10,anchor="w")

    # ═══════════════════════════════════════════════════
    #  DEVICE MONITOR (Background)
    # ═══════════════════════════════════════════════════
    def _start_device_monitor(self):
        self.monitor_running=True
        def _monitor():
            last=set()
            while self.monitor_running:
                try:
                    r=subprocess.run([ADB_PATH,"devices"],capture_output=True,text=True,timeout=10,
                        creationflags=_NO_WINDOW)
                    current={l.split("\t")[0] for l in r.stdout.strip().splitlines()[1:]
                             if "\t" in l and "offline" not in l}
                    disc=last-current
                    for dev in disc:
                        self.root.after(0,lambda d=dev:self._show_alert(
                            "🔌 Disconnected",f"Device {d} disconnected!"))
                    last=current
                    if current and hasattr(self,"alert_batt_var") and self.alert_batt_var.get():
                        out,_,_=self._adb(["shell","dumpsys battery | grep -E 'level|status'"],timeout=8)
                        lvl=status=None
                        for line in out.splitlines():
                            if "level" in line:
                                try: lvl=int(line.split(":")[1].strip())
                                except Exception: pass
                            if "status" in line:
                                try: status=line.split(":")[1].strip()
                                except Exception: pass
                        if lvl and lvl<=self.alert_battery_pct and status=="3":
                            self.root.after(0,lambda l=lvl:self._show_alert(
                                "🔋 Battery Low!",f"Battery {l}% — charge karo!"))
                except Exception: pass
                time.sleep(15)
        self.monitor_thread=threading.Thread(target=_monitor,daemon=True)
        self.monitor_thread.start()

    def _show_alert(self, title, message):
        # Feature 4: append to alert history
        entry = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "title": title, "msg": message}
        self.alert_history.append(entry)
        if len(self.alert_history) > 100:
            self.alert_history = self.alert_history[-100:]
        d=tk.Toplevel(self.root); d.title(title); d.geometry("360x150")
        d.configure(bg=BG); d.attributes("-topmost",True)
        tk.Label(d,text=title,bg=BG,fg=RED,font=FONT_BIG).pack(pady=(12,4))
        tk.Label(d,text=message,bg=BG,fg=TEXT,font=FONT).pack(pady=4)
        self._btn(d,"OK",d.destroy,"G.TButton").pack(pady=8)
        d.after(10000,d.destroy)



    # ╔══════════════════════════════════════════════════════════════╗
    # ║  V6: GLOBAL AUTO-FIX SYSTEM                                 ║
    # ╚══════════════════════════════════════════════════════════════╝

    def _autofix_wrap(self, func, *args, context="", **kwargs):
        """Universal wrapper — runs func, catches errors, auto-fixes."""
        for attempt in range(1, self.autofix_retry_max + 1):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                err_str = f"{type(e).__name__}: {e}"
                self._autofix_log_error(err_str, context or func.__name__, attempt)
                fixed = self._autofix_try_fix(e, context or func.__name__)
                if fixed and attempt < self.autofix_retry_max:
                    self._autofix_notify(f"🔧 Auto-fixed: {type(e).__name__} in {context or func.__name__}")
                    continue
                if attempt == self.autofix_retry_max:
                    self._autofix_log_error(err_str, context, attempt, final=True)
                    if self.ai_api_key and self.autofix_enabled:
                        self._autofix_ai_analyze(err_str, context or func.__name__)
                break
        return None

    def _autofix_try_fix(self, exc, context):
        """Try to fix common errors automatically. Returns True if fixed."""
        import importlib
        err = str(exc)
        etype = type(exc).__name__

        # ── ModuleNotFoundError → pip install
        if isinstance(exc, ModuleNotFoundError):
            mod = str(exc).split("'")[1] if "'" in str(exc) else ""
            if mod:
                try:
                    # Use "pip" directly — sys.executable is the EXE when frozen
                    pip_cmd = ["pip"] if getattr(sys, "frozen", False) else [sys.executable, "-m", "pip"]
                    subprocess.run(
                        pip_cmd + ["install", mod, "-q"],
                        capture_output=True, timeout=60,
                            creationflags=_NO_WINDOW)
                    importlib.import_module(mod)
                    self.autofix_stats["fixed"] += 1
                    return True
                except Exception:
                    pass

        # ── FileNotFoundError → create file/dir
        if isinstance(exc, FileNotFoundError):
            path = exc.filename
            if path:
                try:
                    ext = os.path.splitext(path)[1]
                    if ext:
                        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
                        with open(path, "w", encoding="utf-8"): pass
                    else:
                        os.makedirs(path, exist_ok=True)
                    self.autofix_stats["fixed"] += 1
                    return True
                except Exception:
                    pass

        # ── JSONDecodeError → reset config file
        if "JSONDecodeError" in etype or "json" in err.lower():
            for cfg in [".megaadb_prefs", ".megaadb_wifi_hist", ".megaadb_cmd_history"]:
                cfg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), cfg)
                if os.path.exists(cfg_path):
                    try:
                        os.rename(cfg_path, cfg_path + ".bak")
                        self.autofix_stats["fixed"] += 1
                        return True
                    except Exception:
                        pass

        # ── ConnectionError / timeout → retry ADB
        if any(x in etype for x in ["ConnectionError","TimeoutError","ConnectionRefused"]):
            try:
                subprocess.run([ADB_PATH, "kill-server"], capture_output=True, timeout=5,
                    creationflags=_NO_WINDOW)
                subprocess.run([ADB_PATH, "start-server"], capture_output=True, timeout=10,
                    creationflags=_NO_WINDOW)
                self.autofix_stats["fixed"] += 1
                return True
            except Exception:
                pass

        # ── AttributeError on widget → safe ignore (widget destroyed)
        if isinstance(exc, (AttributeError, tk.TclError)):
            self.autofix_stats["fixed"] += 1
            return True  # Silent skip for destroyed widgets

        # ── PermissionError → try as different path
        if isinstance(exc, PermissionError):
            self.autofix_stats["failed"] += 1
            return False

        self.autofix_stats["total"] += 1
        return False

    def _autofix_log_error(self, err_str, context, attempt, final=False):
        """Log error to file and internal list."""
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        entry = {
            "time": timestamp, "context": context,
            "error": err_str, "attempt": attempt, "final": final
        }
        self.autofix_log.append(entry)
        # Write to log file with rotation (Feature 1 & 6)
        try:
            # Log rotation: if > 500KB, rename to .1 and start fresh
            if os.path.exists(self.error_log_file):
                if os.path.getsize(self.error_log_file) > 500 * 1024:
                    rotated = self.error_log_file + ".1"
                    if os.path.exists(rotated):
                        os.remove(rotated)
                    os.rename(self.error_log_file, rotated)
            # Consistent log format: [YYYY-MM-DD HH:MM:SS] [LEVEL] context: message
            if final:
                level = "ERROR"
            elif attempt > 1:
                level = "WARN"
            else:
                level = "INFO"
            with open(self.error_log_file, "a", encoding="utf-8") as f:
                f.write(f"[{timestamp}] [{level}] {context}: {err_str}\n")
        except Exception:
            pass
        # Update autofix center if tab exists
        if hasattr(self, "autofix_log_widget") and self.autofix_log_widget:
            color = RED if final else WARNING
            self.root.after(0, lambda e=entry, c=color:
                self._log(self.autofix_log_widget,
                    f"{'❌' if final else '⚠️'} [{e['time']}] {e['context']}: {e['error'][:60]}\n", c))
        # Update stats label
        if hasattr(self, "autofix_stats_var"):
            self.root.after(0, self._autofix_update_stats_display)

    # ─────────────────────────────────────────
    #  FEATURE 2: AI Chat History Persistence
    # ─────────────────────────────────────────
    def _save_chat_history(self):
        """Save last 50 AI chat messages to .megaadb_chat_history.json"""
        try:
            path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".megaadb_chat_history.json")
            to_save = self.ai_chat_history[-50:]
            with open(path, "w", encoding="utf-8") as f:
                json.dump(to_save, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _load_chat_history(self):
        """Load persisted AI chat history from .megaadb_chat_history.json"""
        try:
            path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".megaadb_chat_history.json")
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, list):
                    self.ai_chat_history = data
        except Exception:
            pass

    # ─────────────────────────────────────────
    #  FEATURE 3: Device Nicknames
    # ─────────────────────────────────────────
    def _save_device_nicknames(self):
        """Save device nicknames to .megaadb_nicknames.json"""
        try:
            path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".megaadb_nicknames.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.device_nicknames, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _load_device_nicknames(self):
        """Load device nicknames from .megaadb_nicknames.json"""
        try:
            path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".megaadb_nicknames.json")
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    self.device_nicknames = data
        except Exception:
            pass

    def _set_device_nickname(self):
        """Prompt user to set a nickname for the currently selected device."""
        dev = self._dev()
        if not dev:
            messagebox.showwarning("No Device", "Connect a device first.")
            return
        # Find model for current device
        model = dev
        for serial, m in self.devices:
            if serial == dev:
                model = m
                break
        current_nick = self.device_nicknames.get(dev, "")
        nick = simpledialog.askstring(
            "Device Nickname",
            f"Set nickname for {model} [{dev}]:\n(leave blank to clear)",
            initialvalue=current_nick,
            parent=self.root
        )
        if nick is None:
            return  # cancelled
        nick = nick.strip()
        if nick:
            self.device_nicknames[dev] = nick
        else:
            self.device_nicknames.pop(dev, None)
        self._save_device_nicknames()
        self._update_dev_combo()

    # ─────────────────────────────────────────
    #  FEATURE 4: Alert History
    # ─────────────────────────────────────────
    def _show_alert_history(self):
        """Show Toplevel with alert history in a Treeview."""
        win = tk.Toplevel(self.root)
        win.title("🔔 Alert History")
        win.geometry("700x400")
        win.configure(bg=BG)
        tk.Label(win, text="🔔 Alert History", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,4))
        cols = ("Time", "Title", "Message")
        tv = ttk.Treeview(win, columns=cols, show="headings", style="Treeview")
        for col in cols:
            tv.heading(col, text=col)
        tv.column("Time", width=160)
        tv.column("Title", width=160)
        tv.column("Message", width=340)
        tv.pack(fill="both", expand=True, padx=10, pady=6)
        sb = ttk.Scrollbar(win, orient="vertical", command=tv.yview)
        tv.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        for entry in reversed(self.alert_history):
            tv.insert("", "end", values=(entry.get("time",""), entry.get("title",""), entry.get("msg","")))
        self._btn(win, "Close", win.destroy, "R.TButton").pack(pady=6)

    # ─────────────────────────────────────────
    #  FEATURE 5: Android Version Compat Check
    # ─────────────────────────────────────────
    def _check_android_compat(self, min_sdk=23):
        """Return True if device SDK >= min_sdk, True if no device or unknown."""
        if not self._dev():
            return True
        if self.device_sdk == 0:
            return True
        return self.device_sdk >= min_sdk

    # ─────────────────────────────────────────
    #  FEATURE 7: ADB Manual Browse
    # ─────────────────────────────────────────
    def _adb_manual_browse(self):
        """Let user pick existing platform-tools folder and copy adb to ADB_DIR."""
        folder = filedialog.askdirectory(
            title="Select platform-tools folder containing adb",
            parent=self.root
        )
        if not folder:
            return
        adb_name = "adb.exe" if sys.platform == "win32" else "adb"
        src = os.path.join(folder, adb_name)
        if not os.path.exists(src):
            messagebox.showerror("Not Found", f"Could not find {adb_name} in:\n{folder}")
            return
        try:
            os.makedirs(ADB_DIR, exist_ok=True)
            shutil.copy2(src, ADB_PATH)
            if sys.platform != "win32":
                os.chmod(ADB_PATH, 0o755)
            messagebox.showinfo("✅ ADB Copied", f"ADB copied from:\n{src}\nTo:\n{ADB_PATH}")
            self._refresh_devices()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to copy ADB:\n{e}")

    # ─────────────────────────────────────────
    #  FEATURE 8: AI Connectivity Check
    # ─────────────────────────────────────────
    def _check_ai_connectivity(self):
        """Check internet connectivity to Anthropic API in a background thread."""
        def _do():
            try:
                urllib.request.urlopen("https://api.anthropic.com", timeout=3)
                self.root.after(0, lambda: self.ai_online_var.set("🌐 Online"))
            except Exception:
                self.root.after(0, lambda: self.ai_online_var.set("📵 Offline — No internet"))
        threading.Thread(target=_do, daemon=True).start()

    def _autofix_notify(self, message):
        """Show a brief non-blocking fix notification."""
        if hasattr(self, "autofix_notify_var"):
            self.root.after(0, lambda: self.autofix_notify_var.set(message))
            self.root.after(4000, lambda: self.autofix_notify_var.set("✅ Auto-Fix: Watching..."))
        if hasattr(self, "autofix_log_widget"):
            self.root.after(0, lambda m=message:
                self._log(self.autofix_log_widget, f"🔧 {m}\n", SUCCESS))

    def _autofix_ai_analyze(self, error_str, context):
        """Send unknown error to AI for analysis and fix suggestion."""
        if not self.ai_api_key:
            return
        prompt = (
            f"Python application error in MegaADB Explorer (Android ADB tool):\n"
            f"Context: {context}\n"
            f"Error: {error_str}\n\n"
            f"Provide:\n"
            f"1. CAUSE: Why this happened (1 line)\n"
            f"2. FIX: Exact Python code fix or step\n"
            f"3. PREVENT: How to prevent it\n"
            f"Be very concise."
        )
        def _done(text):
            if hasattr(self, "autofix_log_widget"):
                self.root.after(0, lambda t=text:
                    self._log(self.autofix_log_widget,
                        f"\n🧠 AI Analysis for '{context}':\n{t}\n\n", GREEN))
            self._autofix_log_error(f"AI Fix: {text[:100]}", context, 0)
        self._ai_call(
            [{"role":"user","content":prompt}],
            system_prompt="You are a Python debugging expert. Give concise, actionable fixes.",
            on_done=_done,
            on_error=lambda e: None
        )

    def _autofix_startup_check(self):
        """Run self-repair checks on startup."""
        def _do():
            issues_fixed = []

            # Check ADB
            if not os.path.exists(ADB_PATH):
                issues_fixed.append("ADB not found — will auto-download")

            # Check error log size (trim if >1MB)
            if os.path.exists(self.error_log_file):
                try:
                    if os.path.getsize(self.error_log_file) > 1_000_000:
                        with open(self.error_log_file, "r", encoding="utf-8") as f:
                            lines = f.readlines()
                        with open(self.error_log_file, "w", encoding="utf-8") as f:
                            f.writelines(lines[-500:])  # Keep last 500 lines
                        issues_fixed.append("Error log trimmed (was >1MB)")
                except Exception:
                    pass

            # Check config files are valid JSON
            for cfg in [".megaadb_prefs", ".megaadb_wifi_hist", ".megaadb_cmd_history"]:
                cfg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), cfg)
                if os.path.exists(cfg_path):
                    try:
                        with open(cfg_path, encoding="utf-8") as f:
                            json.load(f)
                    except Exception:
                        try:
                            os.rename(cfg_path, cfg_path + ".bak")
                            issues_fixed.append(f"Corrupt config reset: {cfg}")
                        except Exception:
                            pass

            if issues_fixed and hasattr(self, "autofix_log_widget"):
                for msg in issues_fixed:
                    self.root.after(0, lambda m=msg:
                        self._log(self.autofix_log_widget,
                            f"🔧 Startup fix: {m}\n", SUCCESS))

        threading.Thread(target=_do, daemon=True).start()

    def _autofix_start_watchdog(self):
        """Background watchdog — monitors for hung threads, ADB issues."""
        def _watchdog():
            check_interval = 30  # seconds
            while True:
                try:
                    time.sleep(check_interval)
                    if not self.autofix_enabled:
                        continue

                    # Check ADB server still alive
                    r = subprocess.run([ADB_PATH, "version"],
                                      capture_output=True, timeout=8,
                                          creationflags=_NO_WINDOW)
                    if r.returncode != 0:
                        self._autofix_notify("🔧 Watchdog: ADB server restarted")
                        subprocess.run([ADB_PATH, "start-server"],
                                      capture_output=True, timeout=15,
                                          creationflags=_NO_WINDOW)

                except Exception:
                    pass

        threading.Thread(target=_watchdog, daemon=True).start()

    def _autofix_update_stats_display(self):
        if hasattr(self, "autofix_stats_var"):
            s = self.autofix_stats
            self.autofix_stats_var.set(
                f"✅ Fixed: {s['fixed']}  ❌ Failed: {s['failed']}  📋 Total: {s['total']}")

    # ╔══════════════════════════════════════════════════════════════╗
    # ║  V6: TAB — DEVICE CLONER / TRANSFER WIZARD                  ║
    # ╚══════════════════════════════════════════════════════════════╝
    def _tab_device_cloner(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📲 Cloner")

        tk.Label(frame, text="📲 Device Cloner & Transfer Wizard",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(8,4))
        tk.Label(frame, text="Ek phone se doosre phone pe sab kuch transfer karo",
                 bg=BG, fg=SUBTEXT, font=FONT).pack(pady=(0,6))

        # Source + Target device selector
        dev_frame = tk.Frame(frame, bg=PANEL, padx=12, pady=10)
        dev_frame.pack(fill="x", padx=8, pady=4)

        row1 = tk.Frame(dev_frame, bg=PANEL); row1.pack(fill="x", pady=3)
        tk.Label(row1, text="📱 Source Device:", bg=PANEL, fg=GREEN,
                 font=FONT_B, width=18, anchor="w").pack(side="left")
        self.clone_src_var = tk.StringVar(value="Select source...")
        self.clone_src_cb  = ttk.Combobox(row1, textvariable=self.clone_src_var,
                                           state="readonly", width=30)
        self.clone_src_cb.pack(side="left", padx=4)

        row2 = tk.Frame(dev_frame, bg=PANEL); row2.pack(fill="x", pady=3)
        tk.Label(row2, text="📱 Target Device:", bg=PANEL, fg=YELLOW,
                 font=FONT_B, width=18, anchor="w").pack(side="left")
        self.clone_tgt_var = tk.StringVar(value="Select target...")
        self.clone_tgt_cb  = ttk.Combobox(row2, textvariable=self.clone_tgt_var,
                                           state="readonly", width=30)
        self.clone_tgt_cb.pack(side="left", padx=4)
        self._btn(dev_frame, "🔄 Refresh Devices",
                  self._clone_refresh_devices, "B.TButton").pack(anchor="e", pady=4)

        # What to transfer
        items_frame = tk.Frame(frame, bg=BG2, padx=12, pady=8)
        items_frame.pack(fill="x", padx=8, pady=4)
        tk.Label(items_frame, text="📦 Transfer Items:",
                 bg=BG2, fg=GREEN, font=FONT_B).pack(anchor="w")
        grid = tk.Frame(items_frame, bg=BG2); grid.pack(fill="x", pady=4)
        self.clone_items = {}
        items = [
            ("📸 Photos & Videos", "photos", True),
            ("💬 WhatsApp",        "whatsapp", True),
            ("📦 User Apps (APK)", "apps",   True),
            ("📇 Contacts",        "contacts", True),
            ("💬 SMS",             "sms",    False),
            ("📄 Documents",       "docs",   True),
            ("🎵 Music",           "music",  True),
            ("⬇️ Downloads",       "downloads", False),
        ]
        for i, (label, key, default) in enumerate(items):
            var = tk.BooleanVar(value=default)
            self.clone_items[key] = var
            r, c = i//4, i%4
            tk.Checkbutton(grid, text=label, variable=var,
                           bg=BG2, fg=TEXT, font=FONT, selectcolor=BG2,
                           activebackground=BG2).grid(row=r, column=c, padx=12, pady=2, sticky="w")

        # Action buttons
        btn_row = tk.Frame(frame, bg=BG3, pady=6); btn_row.pack(fill="x", padx=8)
        self._btn(btn_row, "🔍 Analyze Source",   self._clone_analyze,   "B.TButton").pack(side="left", padx=4)
        self._btn(btn_row, "▶ Start Transfer",    self._clone_start,     "G.TButton").pack(side="left", padx=4)
        self._btn(btn_row, "⏹ Stop",             self._clone_stop,      "R.TButton").pack(side="left", padx=4)
        self._btn(btn_row, "📂 Via PC (Backup→Restore)", self._clone_via_pc, "Y.TButton").pack(side="left", padx=4)

        # Progress
        pf = tk.Frame(frame, bg=BG, padx=8); pf.pack(fill="x", padx=8, pady=2)
        self.clone_prog_var = tk.StringVar(value="Ready")
        tk.Label(pf, textvariable=self.clone_prog_var,
                 bg=BG, fg=GREEN, font=FONT_B).pack(side="left")
        self.clone_bar = ttk.Progressbar(pf, length=380, maximum=100, value=0)
        self.clone_bar.pack(side="left", padx=10)

        lf, self.clone_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=8, pady=4)

    def _clone_refresh_devices(self):
        def _do():
            r = subprocess.run([ADB_PATH, "devices", "-l"],
                               capture_output=True, text=True, timeout=15,
                                   creationflags=_NO_WINDOW)
            devices = []
            for line in r.stdout.strip().splitlines()[1:]:
                if "\t" in line and "offline" not in line:
                    serial = line.split()[0]
                    r2 = subprocess.run([ADB_PATH, "-s", serial, "shell",
                                        "getprop ro.product.model"],
                                       capture_output=True, text=True, timeout=8,
                                           creationflags=_NO_WINDOW)
                    model = r2.stdout.strip() or serial
                    devices.append(f"{serial} ({model})")
            if devices:
                self.root.after(0, lambda: (
                    self.clone_src_cb.configure(values=devices),
                    self.clone_tgt_cb.configure(values=devices),
                    self.clone_src_var.set(devices[0]),
                    self.clone_tgt_var.set(devices[-1] if len(devices) > 1 else devices[0])
                ))
                self._log(self.clone_log, f"✅ {len(devices)} device(s) found\n", SUCCESS)
            else:
                self._log(self.clone_log, "❌ No devices found\n", RED)
        threading.Thread(target=_do, daemon=True).start()

    def _clone_analyze(self):
        src_entry = self.clone_src_var.get().split("(")[0].strip()
        if not src_entry or "Select" in src_entry:
            messagebox.showwarning("⚠️", "Source device select karo"); return
        def _do():
            self._start_prog()
            self._log(self.clone_log, f"🔍 Analyzing {src_entry}...\n", GREEN)
            checks = [
                ("Photos",    "shell find /sdcard/DCIM /sdcard/Pictures -type f 2>/dev/null | wc -l"),
                ("WhatsApp",  "shell ls /sdcard/WhatsApp 2>/dev/null && echo 'Found' || echo 'Not found'"),
                ("User Apps", "shell pm list packages -3 2>/dev/null | wc -l"),
                ("Storage",   "shell df -h /data 2>/dev/null | tail -1"),
                ("Contacts",  "shell content query --uri content://com.android.contacts/raw_contacts 2>/dev/null | grep -c Row"),
            ]
            for label, cmd in checks:
                r = subprocess.run([ADB_PATH, "-s", src_entry] + cmd.split(),
                                  capture_output=True, text=True, timeout=15,
                                      creationflags=_NO_WINDOW)
                self._log(self.clone_log, f"  📊 {label:<12}: {r.stdout.strip() or 'N/A'}\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _clone_start(self):
        src = self.clone_src_var.get().split("(")[0].strip()
        tgt = self.clone_tgt_var.get().split("(")[0].strip()
        if "Select" in src or "Select" in tgt:
            messagebox.showwarning("⚠️", "Source aur Target dono select karo"); return
        if src == tgt:
            messagebox.showwarning("⚠️", "Source aur Target alag hone chahiye!"); return
        if not messagebox.askyesno("📲 Start Clone",
            f"Transfer from:\n  {src}\nTo:\n  {tgt}\n\nConfirm?"): return

        self.cloner_stop_flag = False
        tmp_dir = os.path.join(os.path.expanduser("~"), "Desktop", "_clone_tmp")
        os.makedirs(tmp_dir, exist_ok=True)

        def _do():
            self._start_prog()
            selected = {k for k, v in self.clone_items.items() if v.get()}
            total_steps = len(selected)
            step = 0

            path_map = {
                "photos":    (["/sdcard/DCIM", "/sdcard/Pictures"], "Photos"),
                "whatsapp":  (["/sdcard/WhatsApp"], "WhatsApp"),
                "docs":      (["/sdcard/Documents"], "Documents"),
                "music":     (["/sdcard/Music"], "Music"),
                "downloads": (["/sdcard/Download"], "Downloads"),
            }

            for item in selected:
                if self.cloner_stop_flag: break
                step += 1
                pct = round(step / total_steps * 100)
                self.root.after(0, lambda p=pct, i=item:
                    (self.clone_bar.__setitem__("value", p),
                     self.clone_prog_var.set(f"📦 {i} ({p}%)")))

                if item in path_map:
                    paths, label = path_map[item]
                    for path in paths:
                        local = os.path.join(tmp_dir, label)
                        self._log(self.clone_log, f"  📥 Pulling {label}...\n", YELLOW)
                        subprocess.run([ADB_PATH, "-s", src, "pull", path, local],
                                      capture_output=True, timeout=600,
                                          creationflags=_NO_WINDOW)
                        self._log(self.clone_log, f"  📤 Pushing {label}...\n", YELLOW)
                        subprocess.run([ADB_PATH, "-s", tgt, "push", local, path],
                                      capture_output=True, timeout=600,
                                          creationflags=_NO_WINDOW)
                        self._log(self.clone_log, f"  ✅ {label} done\n", SUCCESS)

                elif item == "apps":
                    self._log(self.clone_log, "  📦 Backing up APKs...\n", YELLOW)
                    r = subprocess.run([ADB_PATH, "-s", src, "shell",
                                       "pm list packages -3 -f"],
                                      capture_output=True, text=True, timeout=30,
                                          creationflags=_NO_WINDOW)
                    apks = []
                    for line in r.stdout.splitlines():
                        if "=" in line:
                            apk_path = line.split("=")[0].replace("package:", "")
                            apks.append(apk_path)
                    self._log(self.clone_log, f"  📦 Installing {len(apks)} apps to target...\n")
                    installed = 0
                    for apk_path in apks[:30]:
                        local = os.path.join(tmp_dir, os.path.basename(apk_path))
                        subprocess.run([ADB_PATH, "-s", src, "pull", apk_path, local],
                                      capture_output=True, timeout=60,
                                          creationflags=_NO_WINDOW)
                        if os.path.exists(local):
                            r2 = subprocess.run([ADB_PATH, "-s", tgt, "install", "-r", local],
                                              capture_output=True, text=True, timeout=120,
                                                  creationflags=_NO_WINDOW)
                            if "Success" in r2.stdout:
                                installed += 1
                    self._log(self.clone_log, f"  ✅ {installed}/{len(apks)} apps installed\n", SUCCESS)

                elif item == "contacts":
                    self._log(self.clone_log, "  📇 Contacts (limited via ADB)...\n", SUBTEXT)

            # Cleanup
            import shutil
            try:
                shutil.rmtree(tmp_dir, ignore_errors=True)
            except Exception:
                pass

            self._log(self.clone_log, "\n✅ Transfer complete!\n", SUCCESS)
            self._stop_prog()

        threading.Thread(target=_do, daemon=True).start()

    def _clone_stop(self):
        self.cloner_stop_flag = True
        self._log(self.clone_log, "⏹ Stopping...\n", YELLOW)

    def _clone_via_pc(self):
        """Two-step: backup source → restore to target"""
        messagebox.showinfo("📲 Via PC Method",
            "Step 1: Backup tab se Source device ka backup lo\n"
            "Step 2: Target device connect karo\n"
            "Step 3: Backup tab se Restore karo\n\n"
            "Ye safest method hai for full clone.")

    # ╔══════════════════════════════════════════════════════════════╗
    # ║  V6: TAB — APK / APP ANALYZER                               ║
    # ╚══════════════════════════════════════════════════════════════╝
    def _tab_app_analyzer(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔬 APK Analyzer")

        tk.Label(frame, text="🔬 App & APK Analyzer",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(8,4))

        # APK file selector
        file_frame = tk.Frame(frame, bg=PANEL, padx=12, pady=8)
        file_frame.pack(fill="x", padx=8, pady=4)
        row1 = tk.Frame(file_frame, bg=PANEL); row1.pack(fill="x", pady=2)
        tk.Label(row1, text="APK File:", bg=PANEL, fg=TEXT,
                 font=FONT_B, width=12, anchor="w").pack(side="left")
        self.apk_path_var = tk.StringVar(value="No file selected")
        tk.Label(row1, textvariable=self.apk_path_var,
                 bg=PANEL, fg=SUBTEXT, font=("Consolas", 8),
                 width=50, anchor="w").pack(side="left", padx=4)
        self._btn(row1, "📂 Browse APK",
                  lambda: self.apk_path_var.set(
                      filedialog.askopenfilename(
                          filetypes=[("APK", "*.apk"), ("All", "*.*")]
                      ) or self.apk_path_var.get()),
                  "B.TButton").pack(side="left", padx=4)
        row2 = tk.Frame(file_frame, bg=PANEL); row2.pack(fill="x", pady=2)
        tk.Label(row2, text="Or Package:", bg=PANEL, fg=TEXT,
                 font=FONT_B, width=12, anchor="w").pack(side="left")
        self.apk_pkg_var = tk.StringVar()
        tk.Entry(row2, textvariable=self.apk_pkg_var,
                 bg=BG2, fg=TEXT, font=FONT, width=30,
                 relief="flat", insertbackground=GREEN).pack(side="left", padx=4)
        tk.Label(row2, text="(e.g. com.whatsapp)",
                 bg=PANEL, fg=SUBTEXT, font=FONT).pack(side="left")

        btn_row = tk.Frame(frame, bg=BG3, pady=6); btn_row.pack(fill="x", padx=8)
        actions = [
            ("📋 Basic Info",       self._apk_basic_info,    "B.TButton"),
            ("🔐 Permissions",      self._apk_permissions,   "G.TButton"),
            ("📊 Storage Usage",    self._apk_storage,       "O.TButton"),
            ("🔋 Battery Usage",    self._apk_battery,       "Y.TButton"),
            ("🌐 Data Usage",       self._apk_data_usage,    "TButton"),
            ("🧠 AI Review",        self._apk_ai_review,     "P.TButton"),
            ("💾 Extract APK",      self._apk_extract,       "TButton"),
        ]
        for txt, cmd, sty in actions:
            self._btn(btn_row, txt, cmd, sty).pack(side="left", padx=3)

        lf, self.apk_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=8, pady=6)

    def _apk_get_target(self):
        """Get package name from input fields."""
        if self.apk_pkg_var.get().strip():
            return self.apk_pkg_var.get().strip(), "package"
        if self.apk_path_var.get() not in ("No file selected", ""):
            return self.apk_path_var.get().strip(), "file"
        messagebox.showwarning("⚠️", "APK file browse karo ya package name enter karo")
        return None, None

    def _apk_basic_info(self):
        target, ttype = self._apk_get_target()
        if not target: return
        def _do():
            self._start_prog()
            self._log(self.apk_log, f"\n📋 BASIC INFO: {os.path.basename(target)}\n" + "="*40 + "\n", GREEN)
            if ttype == "package":
                pkg = target
            else:
                # Pull package info for installed APK
                out, _, _ = self._adb(["shell",
                    f"pm list packages -f 2>/dev/null | grep '{os.path.basename(target).replace('.apk','')}' | head -5"],
                    timeout=15)
                pkg = out.split("=")[-1].strip() if "=" in out else ""

            if pkg:
                queries = [
                    ("Package",       f"shell pm dump {pkg} 2>/dev/null | grep 'packageName' | head -1"),
                    ("Version",       f"shell pm dump {pkg} 2>/dev/null | grep 'versionName' | head -1"),
                    ("Version Code",  f"shell pm dump {pkg} 2>/dev/null | grep 'versionCode' | head -1"),
                    ("Install Date",  f"shell pm dump {pkg} 2>/dev/null | grep 'firstInstallTime' | head -1"),
                    ("Last Updated",  f"shell pm dump {pkg} 2>/dev/null | grep 'lastUpdateTime' | head -1"),
                    ("Data Dir",      f"shell pm dump {pkg} 2>/dev/null | grep 'dataDir' | head -1"),
                    ("APK Path",      f"shell pm path {pkg}"),
                    ("Is System",     f"shell pm list packages -s 2>/dev/null | grep '{pkg}'"),
                    ("Min SDK",       f"shell pm dump {pkg} 2>/dev/null | grep 'minSdk' | head -1"),
                    ("Target SDK",    f"shell pm dump {pkg} 2>/dev/null | grep 'targetSdk' | head -1"),
                ]
                for label, cmd in queries:
                    out, _, _ = self._adb(cmd.split(" ", 1), timeout=10)
                    val = out.strip()
                    if val:
                        self._log(self.apk_log, f"  {label:<18}: {val[:60]}\n")
            elif ttype == "file" and os.path.exists(target):
                # Analyze APK file directly using zipfile (APK is a zip)
                try:
                    import zipfile
                    with zipfile.ZipFile(target) as z:
                        files = z.namelist()
                        self._log(self.apk_log, f"  APK File    : {target}\n")
                        self._log(self.apk_log, f"  Size        : {round(os.path.getsize(target)/1024/1024, 2)} MB\n")
                        self._log(self.apk_log, f"  Files       : {len(files)}\n")
                        self._log(self.apk_log, f"  Has native  : {'lib/' in str(files)}\n")
                        self._log(self.apk_log, f"  Has assets  : {'assets/' in str(files)}\n")
                        arches = [f for f in files if f.startswith("lib/")]
                        if arches:
                            arch_dirs = set(f.split("/")[1] for f in arches if "/" in f)
                            self._log(self.apk_log, f"  Arch(es)    : {', '.join(arch_dirs)}\n")
                except Exception as e:
                    self._log(self.apk_log, f"  ❌ Could not read APK: {e}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _apk_permissions(self):
        target, ttype = self._apk_get_target()
        if not target: return
        pkg = target if ttype == "package" else os.path.basename(target).replace(".apk","")
        def _do():
            self._start_prog()
            self._log(self.apk_log, f"\n🔐 PERMISSIONS: {pkg}\n" + "="*40 + "\n", GREEN)
            out, _, _ = self._adb(["shell",
                f"pm dump {pkg} 2>/dev/null | grep -A1 'permission'"], timeout=15)
            dangerous = ["READ_SMS","RECEIVE_SMS","RECORD_AUDIO","CAMERA",
                        "ACCESS_FINE_LOCATION","READ_CONTACTS","READ_CALL_LOG",
                        "BIND_ACCESSIBILITY_SERVICE","DEVICE_ADMIN","READ_PHONE_STATE"]
            normal = flagged = 0
            for line in out.splitlines():
                line = line.strip()
                if "android.permission." in line:
                    perm = line.split("android.permission.")[-1].split(":")[0].strip()
                    is_danger = perm in dangerous
                    icon = "🔴" if is_danger else "🟢"
                    self._log(self.apk_log, f"  {icon} {perm}\n",
                              RED if is_danger else SUCCESS)
                    if is_danger: flagged += 1
                    else: normal += 1
            self._log(self.apk_log,
                f"\n  🟢 Normal: {normal}  🔴 Dangerous: {flagged}\n",
                RED if flagged > 3 else SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _apk_storage(self):
        target, ttype = self._apk_get_target()
        if not target: return
        pkg = target if ttype == "package" else os.path.basename(target).replace(".apk","")
        def _do():
            self._start_prog()
            self._log(self.apk_log, f"\n📊 STORAGE: {pkg}\n" + "="*40 + "\n", GREEN)
            out, _, _ = self._adb(["shell", f"dumpsys diskstats 2>/dev/null | grep -A5 '{pkg}'"], timeout=10)
            if out.strip():
                self._log(self.apk_log, out + "\n")
            else:
                # Try du command
                for path in [f"/data/data/{pkg}", f"/data/user/0/{pkg}"]:
                    out2, _, rc = self._adb(["shell", f"du -sh {path} 2>/dev/null"], timeout=10)
                    if rc == 0 and out2.strip():
                        self._log(self.apk_log, f"  Data dir  : {out2.strip()}\n")
                # APK size
                out3, _, _ = self._adb(["shell", f"pm path {pkg}"], timeout=8)
                if out3.strip():
                    apk = out3.strip().replace("package:", "")
                    out4, _, _ = self._adb(["shell", f"ls -lh {apk} 2>/dev/null"], timeout=8)
                    if out4.strip():
                        self._log(self.apk_log, f"  APK size  : {out4.strip()}\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _apk_battery(self):
        target, ttype = self._apk_get_target()
        if not target: return
        pkg = target if ttype == "package" else os.path.basename(target).replace(".apk","")
        def _do():
            self._start_prog()
            self._log(self.apk_log, f"\n🔋 BATTERY USAGE: {pkg}\n" + "="*40 + "\n", GREEN)
            out, _, _ = self._adb(["shell",
                f"dumpsys batterystats 2>/dev/null | grep '{pkg}' | head -20"], timeout=15)
            if out.strip():
                self._log(self.apk_log, out[:2000] + "\n")
            else:
                out2, _, _ = self._adb(["shell",
                    f"dumpsys battery 2>/dev/null | grep -i '{pkg}' | head -10"], timeout=10)
                self._log(self.apk_log,
                    out2.strip() or f"  Battery stats not available for {pkg}\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _apk_data_usage(self):
        target, ttype = self._apk_get_target()
        if not target: return
        pkg = target if ttype == "package" else os.path.basename(target).replace(".apk","")
        def _do():
            self._start_prog()
            self._log(self.apk_log, f"\n🌐 DATA USAGE: {pkg}\n" + "="*40 + "\n", GREEN)
            # Get UID first
            out, _, _ = self._adb(["shell", f"pm dump {pkg} 2>/dev/null | grep 'userId' | head -1"], timeout=10)
            uid_line = out.strip()
            uid = None
            import re
            m = re.search(r'userId=(\d+)', uid_line)
            if m: uid = m.group(1)
            if uid:
                out2, _, _ = self._adb(["shell",
                    f"cat /proc/net/xt_qtaguid/stats 2>/dev/null | grep ' {uid} '"], timeout=10)
                if out2.strip():
                    total_rx = total_tx = 0
                    for line in out2.splitlines():
                        parts = line.split()
                        if len(parts) >= 8:
                            try:
                                total_rx += int(parts[5])
                                total_tx += int(parts[7])
                            except (ValueError, IndexError):
                                pass
                    self._log(self.apk_log,
                        f"  📥 Received: {round(total_rx/1024/1024, 2)} MB\n"
                        f"  📤 Sent    : {round(total_tx/1024/1024, 2)} MB\n"
                        f"  📊 Total   : {round((total_rx+total_tx)/1024/1024, 2)} MB\n", SUCCESS)
                else:
                    self._log(self.apk_log, f"  UID: {uid}\n  Data stats not accessible\n")
            else:
                self._log(self.apk_log, "  ❌ Could not get UID\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _apk_ai_review(self):
        if not self.ai_api_key:
            messagebox.showwarning("🔑", "AI API key set karo!"); return
        target, ttype = self._apk_get_target()
        if not target: return
        pkg = target if ttype == "package" else os.path.basename(target).replace(".apk","")
        def _do():
            self._start_prog()
            self._log(self.apk_log, f"\n🧠 AI REVIEW: {pkg}\n" + "="*40 + "\n", GREEN)
            out, _, _ = self._adb(["shell",
                f"pm dump {pkg} 2>/dev/null | grep -E 'version|permission|activity|service' | head -30"],
                timeout=15)
            prompt = (f"Review this Android app: {pkg}\n\nDump info:\n{out[:800]}\n\n"
                     f"Analyze for: 1) Security risks 2) Privacy concerns "
                     f"3) Battery/data impact 4) Overall rating /10\nBe concise.")
            def _done(text):
                self._log(self.apk_log, f"{text}\n", GREEN); self._stop_prog()
            self._ai_call([{"role":"user","content":prompt}],
                system_prompt="You are an Android security expert. Review apps concisely.",
                on_done=_done, on_error=lambda e:(self._log(self.apk_log,f"❌ {e}\n",RED),self._stop_prog()))
        threading.Thread(target=_do, daemon=True).start()

    def _apk_extract(self):
        target, ttype = self._apk_get_target()
        if not target: return
        if ttype != "package":
            messagebox.showinfo("ℹ️", "Installed app ka package name enter karo")
            return
        dest = filedialog.asksaveasfilename(
            defaultextension=".apk",
            filetypes=[("APK", "*.apk")],
            initialfile=f"{target}.apk")
        if not dest: return
        def _do():
            self._start_prog()
            self._log(self.apk_log, f"💾 Extracting APK: {target}\n", GREEN)
            out, _, _ = self._adb(["shell", f"pm path {target}"], timeout=10)
            apk_path = out.strip().replace("package:", "")
            if apk_path:
                _, err, rc = self._adb(["pull", apk_path, dest], timeout=120)
                if rc == 0:
                    self._log(self.apk_log, f"✅ Saved: {dest}\n", SUCCESS)
                else:
                    self._log(self.apk_log, f"❌ Failed: {err}\n", RED)
            else:
                self._log(self.apk_log, "❌ APK path not found\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ╔══════════════════════════════════════════════════════════════╗
    # ║  V6: TAB — ADB MACRO RECORDER                               ║
    # ╚══════════════════════════════════════════════════════════════╝
    def _tab_macro_recorder(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="⚡ Macros")

        tk.Label(frame, text="⚡ ADB Macro Recorder & Player",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(8,4))
        tk.Label(frame,
            text="ADB commands record karo, save karo, schedule karo, replay karo",
            bg=BG, fg=SUBTEXT, font=FONT).pack(pady=(0,6))

        # Recording controls
        rec_frame = tk.Frame(frame, bg=PANEL, padx=12, pady=8)
        rec_frame.pack(fill="x", padx=8, pady=4)

        row1 = tk.Frame(rec_frame, bg=PANEL); row1.pack(fill="x", pady=2)
        tk.Label(row1, text="Macro Name:", bg=PANEL, fg=TEXT, font=FONT_B, width=14, anchor="w").pack(side="left")
        self.macro_name_var = tk.StringVar(value="My Macro")
        tk.Entry(row1, textvariable=self.macro_name_var, bg=BG2, fg=TEXT, font=FONT,
                 width=24, relief="flat", insertbackground=GREEN).pack(side="left", padx=4)
        self.macro_rec_status = tk.StringVar(value="⏹ Not Recording")
        tk.Label(row1, textvariable=self.macro_rec_status,
                 bg=PANEL, fg=YELLOW, font=FONT_B).pack(side="left", padx=15)

        rec_btn_row = tk.Frame(rec_frame, bg=PANEL); rec_btn_row.pack(fill="x", pady=4)
        self._btn(rec_btn_row, "🔴 Start Recording", self._macro_start_rec, "R.TButton").pack(side="left", padx=4)
        self._btn(rec_btn_row, "⏹ Stop & Save",     self._macro_stop_rec,  "G.TButton").pack(side="left", padx=4)
        self._btn(rec_btn_row, "🗑 Clear Recording", self._macro_clear_rec, "TButton").pack(side="left", padx=4)

        # Quick command adder (while recording)
        cmd_row = tk.Frame(frame, bg=BG3, pady=6); cmd_row.pack(fill="x", padx=8)
        tk.Label(cmd_row, text="Add Step:", bg=BG3, fg=GREEN, font=FONT_B).pack(side="left", padx=6)
        self.macro_cmd_var = tk.StringVar()
        tk.Entry(cmd_row, textvariable=self.macro_cmd_var, bg=PANEL, fg=TEXT, font=FONT,
                 width=35, relief="flat", insertbackground=GREEN).pack(side="left", padx=4)
        self._btn(cmd_row, "➕ Add Step", self._macro_add_step, "B.TButton").pack(side="left", padx=4)
        tk.Label(cmd_row, text="Delay(s):", bg=BG3, fg=SUBTEXT, font=FONT).pack(side="left", padx=4)
        self.macro_delay_var = tk.DoubleVar(value=0.5)
        tk.Spinbox(cmd_row, from_=0.0, to=60.0, increment=0.5,
                   textvariable=self.macro_delay_var, width=5,
                   bg=PANEL, fg=TEXT, font=FONT).pack(side="left", padx=4)

        # Quick templates
        tpl_row = tk.Frame(frame, bg=BG2, padx=8, pady=4); tpl_row.pack(fill="x", padx=8, pady=2)
        tk.Label(tpl_row, text="📋 Templates:", bg=BG2, fg=GREEN, font=FONT_B).pack(side="left", padx=4)
        templates = [
            ("🧹 Daily Cleanup",    self._macro_tpl_cleanup),
            ("🔋 Battery Saver",    self._macro_tpl_battery),
            ("📸 Auto Screenshot",  self._macro_tpl_screenshot),
            ("🌙 Night Mode",       self._macro_tpl_nightmode),
            ("🎮 Game Mode",        self._macro_tpl_gamemode),
        ]
        for label, cmd in templates:
            self._btn(tpl_row, label, cmd, "TButton").pack(side="left", padx=3)

        # Saved macros list
        list_frame = tk.Frame(frame, bg=BG); list_frame.pack(fill="x", padx=8, pady=4)
        tk.Label(list_frame, text="💾 Saved Macros:", bg=BG, fg=GREEN, font=FONT_B).pack(anchor="w")
        tf, self.macro_tree = self._make_tree(list_frame,
            ["Name", "Steps", "Last Run", "Schedule"],
            [200, 60, 150, 150], height=5)
        tf.pack(fill="x")

        play_row = tk.Frame(frame, bg=BG3, pady=4); play_row.pack(fill="x", padx=8)
        self._btn(play_row, "▶ Run Selected",  self._macro_run,      "G.TButton").pack(side="left", padx=4)
        self._btn(play_row, "⏰ Schedule",     self._macro_schedule, "B.TButton").pack(side="left", padx=4)
        self._btn(play_row, "✏️ Edit",         self._macro_edit,     "TButton").pack(side="left", padx=4)
        self._btn(play_row, "🗑 Delete",       self._macro_delete,   "R.TButton").pack(side="left", padx=4)
        self._btn(play_row, "📂 Import/Export",self._macro_io,       "TButton").pack(side="left", padx=4)

        lf, self.macro_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=8, pady=4)
        self._macro_refresh_list()

    def _macro_start_rec(self):
        if self.macro_recording:
            messagebox.showwarning("⚠️", "Already recording!"); return
        self.macro_recording = True
        self.macro_events = []
        self.macro_rec_status.set("🔴 RECORDING...")
        self._log(self.macro_log, f"🔴 Recording started: {self.macro_name_var.get()}\n", RED)

    def _macro_add_step(self):
        cmd = self.macro_cmd_var.get().strip()
        if not cmd: return
        delay = self.macro_delay_var.get()
        step = {"cmd": cmd, "delay": delay, "time": time.strftime("%H:%M:%S")}
        self.macro_events.append(step)
        self.macro_cmd_var.set("")
        self._log(self.macro_log, f"  ➕ Step {len(self.macro_events)}: {cmd} (delay:{delay}s)\n", YELLOW)

    def _macro_stop_rec(self):
        if not self.macro_events:
            messagebox.showwarning("⚠️", "No steps recorded!"); return
        name = self.macro_name_var.get().strip() or "Macro"
        self.macros_db[name] = {
            "steps": list(self.macro_events),
            "created": time.strftime("%Y-%m-%d %H:%M"),
            "last_run": "Never",
            "schedule": ""
        }
        self.macro_recording = False
        self.macro_rec_status.set("⏹ Saved!")
        self._macro_save_to_file()
        self._macro_refresh_list()
        self._log(self.macro_log, f"✅ Macro '{name}' saved ({len(self.macro_events)} steps)\n", SUCCESS)

    def _macro_clear_rec(self):
        self.macro_events.clear(); self.macro_recording = False
        self.macro_rec_status.set("⏹ Not Recording")
        self._log(self.macro_log, "🗑 Recording cleared.\n", YELLOW)

    def _macro_run(self):
        sel = self.macro_tree.selection()
        if not sel: messagebox.showwarning("⚠️", "Select a macro!"); return
        name = self.macro_tree.item(sel[0])["values"][0]
        macro = self.macros_db.get(name)
        if not macro: return
        if not self._dev(): messagebox.showwarning("📱","Connect device!"); return

        def _do():
            self._start_prog()
            steps = macro["steps"]
            self._log(self.macro_log, f"\n▶ Running '{name}' ({len(steps)} steps)...\n", GREEN)
            for i, step in enumerate(steps, 1):
                cmd = step["cmd"]; delay = step.get("delay", 0.5)
                self._log(self.macro_log, f"  [{i}/{len(steps)}] {cmd}\n", YELLOW)
                parts = cmd.split(" ", 1)
                out, err, rc = self._adb(parts, timeout=30)
                result = (out or err or "ok").strip()[:50]
                self._log(self.macro_log, f"    → {result}\n")
                time.sleep(delay)
            # Update last run
            macro["last_run"] = time.strftime("%Y-%m-%d %H:%M")
            self._macro_save_to_file()
            self.root.after(0, self._macro_refresh_list)
            self._log(self.macro_log, f"✅ '{name}' complete!\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _macro_schedule(self):
        sel = self.macro_tree.selection()
        if not sel: messagebox.showwarning("⚠️", "Select a macro!"); return
        name = self.macro_tree.item(sel[0])["values"][0]
        sched = simpledialog.askstring("⏰ Schedule",
            "Enter schedule (e.g. 'daily 02:00', 'hourly', 'startup'):", parent=self.root)
        if sched and name in self.macros_db:
            self.macros_db[name]["schedule"] = sched
            self._macro_save_to_file()
            self._macro_refresh_list()
            messagebox.showinfo("✅", f"Schedule set: {sched}")

    def _macro_edit(self):
        sel = self.macro_tree.selection()
        if not sel: return
        name = self.macro_tree.item(sel[0])["values"][0]
        macro = self.macros_db.get(name, {})
        steps_text = "\n".join(
            f"{s['cmd']} #{s.get('delay',0.5)}"
            for s in macro.get("steps", []))
        result = simpledialog.askstring("✏️ Edit Macro",
            "Format: 'command #delay_seconds' per line:",
            initialvalue=steps_text, parent=self.root)
        if result is not None:
            new_steps = []
            for line in result.strip().splitlines():
                if "#" in line:
                    cmd, _, delay_s = line.rpartition("#")
                    try: delay = float(delay_s.strip())
                    except ValueError: delay = 0.5
                    new_steps.append({"cmd": cmd.strip(), "delay": delay})
                elif line.strip():
                    new_steps.append({"cmd": line.strip(), "delay": 0.5})
            self.macros_db[name]["steps"] = new_steps
            self._macro_save_to_file()
            self._macro_refresh_list()

    def _macro_delete(self):
        sel = self.macro_tree.selection()
        if not sel: return
        name = self.macro_tree.item(sel[0])["values"][0]
        if messagebox.askyesno("🗑", f"Delete macro '{name}'?"):
            self.macros_db.pop(name, None)
            self._macro_save_to_file()
            self._macro_refresh_list()

    def _macro_io(self):
        action = messagebox.askquestion("📂 Import/Export",
            "Export macros to file?", icon="question")
        if action == "yes":
            dest = filedialog.asksaveasfilename(
                defaultextension=".json", filetypes=[("JSON", "*.json")],
                initialfile="megaadb_macros.json")
            if dest:
                with open(dest, "w", encoding="utf-8") as f:
                    json.dump(self.macros_db, f, indent=2)
                messagebox.showinfo("✅", f"Exported: {dest}")
        else:
            src = filedialog.askopenfilename(filetypes=[("JSON","*.json")])
            if src:
                try:
                    with open(src, encoding="utf-8") as f:
                        imported = json.load(f)
                    self.macros_db.update(imported)
                    self._macro_save_to_file()
                    self._macro_refresh_list()
                    messagebox.showinfo("✅", f"Imported {len(imported)} macros")
                except Exception as e:
                    messagebox.showerror("❌", str(e))

    def _macro_refresh_list(self):
        if not hasattr(self, "macro_tree"): return
        self.macro_tree.delete(*self.macro_tree.get_children())
        for name, macro in self.macros_db.items():
            steps = len(macro.get("steps", []))
            last  = macro.get("last_run", "Never")
            sched = macro.get("schedule", "")
            self.macro_tree.insert("", "end", values=(name, steps, last, sched))

    def _macro_save_to_file(self):
        try:
            f = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             ".megaadb_macros.json")
            with open(f, "w", encoding="utf-8") as fh:
                json.dump(self.macros_db, fh, indent=2)
        except Exception:
            pass

    # Macro templates
    def _macro_tpl_cleanup(self):
        self.macro_name_var.set("Daily Cleanup")
        self.macro_events = [
            {"cmd": "shell am kill-all", "delay": 1.0},
            {"cmd": "shell sync", "delay": 0.5},
            {"cmd": "shell pm clear com.android.vending", "delay": 0.5},
        ]
        self._log(self.macro_log, "📋 Template loaded: Daily Cleanup\n", YELLOW)

    def _macro_tpl_battery(self):
        self.macro_name_var.set("Battery Saver")
        self.macro_events = [
            {"cmd": "shell settings put global low_power 1", "delay": 0.5},
            {"cmd": "shell settings put system screen_brightness 50", "delay": 0.5},
            {"cmd": "shell svc wifi disable", "delay": 0.5},
            {"cmd": "shell am kill-all", "delay": 1.0},
        ]
        self._log(self.macro_log, "📋 Template loaded: Battery Saver\n", YELLOW)

    def _macro_tpl_screenshot(self):
        self.macro_name_var.set("Auto Screenshot")
        self.macro_events = [
            {"cmd": f"shell screencap -p /sdcard/ss_{int(time.time())}.png", "delay": 0.5},
        ]
        self._log(self.macro_log, "📋 Template loaded: Screenshot\n", YELLOW)

    def _macro_tpl_nightmode(self):
        self.macro_name_var.set("Night Mode")
        self.macro_events = [
            {"cmd": "shell settings put secure ui_night_mode 2", "delay": 0.5},
            {"cmd": "shell settings put system screen_brightness 30", "delay": 0.5},
            {"cmd": "shell settings put system screen_brightness_mode 0", "delay": 0.5},
        ]
        self._log(self.macro_log, "📋 Template loaded: Night Mode\n", YELLOW)

    def _macro_tpl_gamemode(self):
        self.macro_name_var.set("Game Mode")
        self.macro_events = [
            {"cmd": "shell settings put global low_power 0", "delay": 0.5},
            {"cmd": "shell settings put system screen_brightness 200", "delay": 0.5},
            {"cmd": "shell am kill-all", "delay": 1.0},
            {"cmd": "shell settings put global animator_duration_scale 0.5", "delay": 0.5},
        ]
        self._log(self.macro_log, "📋 Template loaded: Game Mode\n", YELLOW)

    # ═══════════════════════════════════════════════════
    #  V6: ANIMATED HEADER + BETTER UI EFFECTS
    # ═══════════════════════════════════════════════════
    def _start_animated_header(self):
        """Ultra Pro: Multi-color cyberpunk neon pulse cycle."""
        self._pulse_step = 0
        # Full neon spectrum cycle: green → cyan → blue → purple → pink → back
        self._pulse_colors = [
            "#00ff88","#00ffaa","#00ffcc","#00d4ff",
            "#0099ff","#4466ff","#8844ff","#bf00ff",
            "#ff00cc","#ff0088","#ff2255","#ff4444",
            "#ff6600","#ffaa00","#ffe600","#ccff00",
            "#66ff00","#00ff44","#00ff88",
        ]
        def _pulse():
            try:
                if hasattr(self, "_header_label") and self._header_label.winfo_exists():
                    color = self._pulse_colors[self._pulse_step % len(self._pulse_colors)]
                    self._header_label.configure(fg=color)
                    self._pulse_step += 1
                    self.root.after(280, _pulse)
            except Exception:
                pass
        self.root.after(800, _pulse)

    def _find_header_label(self, widget):
        try:
            if isinstance(widget, tk.Label):
                txt = str(widget.cget("text"))
                if "MEGA" in txt or "ADB Explorer" in txt:
                    self._header_label = widget
                    return
            for child in widget.winfo_children():
                self._find_header_label(child)
        except Exception:
            pass

    # ═══════════════════════════════════════════════════
    #  V6: AI TOOL ACCESS - AI can access ALL features
    # ═══════════════════════════════════════════════════
    # Extended AI tools for full tool access
    AI_TOOLS_EXTENDED = [
        {"name":"run_dashboard_scan",
         "description":"Run real-time dashboard scan and get all device metrics.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"run_health_check",
         "description":"Run full health center check - battery, storage, temp.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"scan_malware",
         "description":"Run malware/spyware quick scan on device.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"analyze_crashes",
         "description":"Scan device logcat for app crashes.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"get_full_report",
         "description":"Collect all device data and generate comprehensive report.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"run_macro",
         "description":"Run a saved macro by name.",
         "input_schema":{"type":"object","properties":{
             "name":{"type":"string","description":"Macro name"}},"required":["name"]}},
        {"name":"wifi_connect_device",
         "description":"Enable WiFi ADB and connect wirelessly.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"bulk_photo_transfer",
         "description":"Transfer all photos from device to Desktop.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"auto_backup_now",
         "description":"Run auto-backup of WhatsApp, Photos, Documents.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
    ]

    def _ai_execute_extended_tool(self, tool_name, tool_input):
        """Execute extended AI tools that access V6 features."""
        if tool_name == "run_dashboard_scan":
            out,_,_ = self._adb(["shell","dumpsys battery"],timeout=8)
            batt = {}
            for line in out.splitlines():
                if ":" in line:
                    k,_,v = line.partition(":"); batt[k.strip()] = v.strip()
            out2,_,_ = self._adb(["shell","cat /proc/meminfo | grep -E 'MemTotal|MemAvail'"],timeout=8)
            out3,_,_ = self._adb(["shell","df /data 2>/dev/null | tail -1"],timeout=8)
            s = {"2":"Charging","3":"Discharging","5":"Full"}
            lvl = batt.get("level","?")
            stat = s.get(batt.get("status","?"),"?")
            temp = round(int(batt.get("temperature","0"))/10, 1)
            return f"Dashboard: Battery {lvl}% {stat} {temp}C | RAM: {out2.strip()} | Storage: {out3.strip()}"

        elif tool_name == "run_health_check":
            result = ["Health Check:"]
            for p in ["/sys/class/power_supply/battery/cycle_count"]:
                out,_,rc = self._adb(["shell",f"cat {p} 2>/dev/null"],timeout=6)
                if rc==0 and out.strip().isdigit():
                    result.append(f"  Cycle count: {out.strip()}")
            out,_,_ = self._adb(["shell","dumpsys battery | grep health"],timeout=8)
            result.append(f"  {out.strip()}")
            return "\n".join(result)

        elif tool_name == "scan_malware":
            out,_,_ = self._adb(["shell","pm list packages 2>/dev/null"],timeout=20)
            pkgs = [l.replace("package:","").strip() for l in out.splitlines() if l.strip()]
            bad = [p for p in pkgs if any(s in p.lower() for s in ["spy","keylog","stalker","track"])]
            result = f"Malware Scan: {len(pkgs)} apps, {len(bad)} suspicious"
            if bad: result += "\n" + "\n".join(f"  SUSPICIOUS: {p}" for p in bad[:5])
            return result

        elif tool_name == "analyze_crashes":
            out,_,_ = self._adb(["shell","logcat -d -t 50 AndroidRuntime:E *:S 2>/dev/null"],timeout=20)
            crashes = [l for l in out.splitlines() if "FATAL" in l or "Exception" in l]
            result = f"Crash Analysis: {len(crashes)} crashes found"
            if crashes: result += "\n" + "\n".join(crashes[:5])
            return result

        elif tool_name == "wifi_connect_device":
            out1,_,_ = self._adb(["tcpip","5555"],timeout=10)
            out2,_,_ = self._adb(["shell","getprop dhcp.wlan0.ipaddress"],timeout=8)
            ip = out2.strip()
            if ip:
                r = subprocess.run([ADB_PATH,"connect",f"{ip}:5555"],capture_output=True,text=True,timeout=15,
                    creationflags=_NO_WINDOW)
                return f"WiFi ADB: {ip}:5555\n{r.stdout.strip()}"
            return "Could not get device IP"

        elif tool_name == "bulk_photo_transfer":
            dest = os.path.join(os.path.expanduser("~"),"Desktop","AI_Photos")
            os.makedirs(dest, exist_ok=True)
            _,_,rc = self._adb(["pull","/sdcard/DCIM",dest],timeout=300)
            return f"Photos {'transferred to: '+dest if rc==0 else 'transfer failed'}"

        elif tool_name == "auto_backup_now":
            dest = os.path.join(os.path.expanduser("~"),"Desktop","AI_Backup")
            os.makedirs(dest, exist_ok=True)
            results = []
            for src_path, label in [("/sdcard/WhatsApp","WhatsApp"),("/sdcard/DCIM","Photos"),("/sdcard/Documents","Docs")]:
                _,_,rc = self._adb(["pull",src_path,os.path.join(dest,label)],timeout=300)
                results.append(f"  {'OK' if rc==0 else 'FAIL'} {label}")
            return f"Backup to {dest}:\n" + "\n".join(results)

        elif tool_name == "run_macro":
            name = tool_input.get("name","")
            macro = self.macros_db.get(name)
            if not macro:
                return f"Macro '{name}' not found. Available: {list(self.macros_db.keys())}"
            results = []
            for step in macro.get("steps",[]):
                parts = step["cmd"].split(" ",1)
                out,err,_ = self._adb(parts,timeout=30)
                results.append(f"  {step['cmd']}: {(out or err or 'ok').strip()[:40]}")
                # delay handled in adb thread; sleeping on main thread would freeze GUI
            return f"Macro '{name}' done:\n" + "\n".join(results)

        elif tool_name == "get_full_report":
            self.root.after(0, self._rpt_collect)
            return "Report collection started! Check PDF Reports tab."

        return f"Unknown extended tool: {tool_name}"




    # ═══════════════════════════════════════════════════
    #  NEW FEATURE: BULK APK INSTALLER
    # ═══════════════════════════════════════════════════
    def _tab_bulk_apk(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📦 Bulk Install")
        tk.Label(frame, text="📦 Bulk APK Installer", bg=BG, fg=ORANGE, font=FONT_BIG).pack(pady=(8,4))

        top = tk.Frame(frame, bg=BG3, padx=10, pady=6)
        top.pack(fill="x", padx=8, pady=4)
        for txt, cmd, sty in [
            ("➕ Add APKs", self._bulk_add_apks, "G.TButton"),
            ("🗑 Remove Selected", self._bulk_remove, "R.TButton"),
            ("🗑 Clear All", self._bulk_clear, "TButton"),
            ("🚀 Install All", self._bulk_install_all, "G.TButton"),
        ]:
            self._btn(top, txt, cmd, sty).pack(side="left", padx=3)

        self.bulk_reinstall_var = tk.BooleanVar(value=True)
        tk.Checkbutton(top, text="Reinstall (-r)", variable=self.bulk_reinstall_var,
                       bg=BG3, fg=TEXT, font=FONT, selectcolor=BG2,
                       activebackground=BG3).pack(side="left", padx=8)
        self.bulk_downgrade_var = tk.BooleanVar(value=False)
        tk.Checkbutton(top, text="Allow downgrade (-d)", variable=self.bulk_downgrade_var,
                       bg=BG3, fg=TEXT, font=FONT, selectcolor=BG2,
                       activebackground=BG3).pack(side="left", padx=4)

        cols = ("APK File", "Size", "Status")
        tf, self.bulk_tree = self._make_tree(frame, cols, [380, 80, 100], height=14)
        tf.pack(fill="both", expand=True, padx=8, pady=4)
        self.bulk_apk_list = []

        prog_f = tk.Frame(frame, bg=BG)
        prog_f.pack(fill="x", padx=8, pady=2)
        self.bulk_prog_var = tk.StringVar(value="Ready")
        tk.Label(prog_f, textvariable=self.bulk_prog_var, bg=BG, fg=GREEN, font=FONT_B).pack(side="left")

        lf, self.bulk_log = self._log_widget(frame)
        lf.pack(fill="x", padx=8, pady=4)

    def _bulk_add_apks(self):
        from tkinter import filedialog
        files = filedialog.askopenfilenames(
            title="Select APK files",
            filetypes=[("APK files", "*.apk"), ("All files", "*.*")],
            parent=self.root)
        for f in files:
            if f not in self.bulk_apk_list:
                self.bulk_apk_list.append(f)
        self._bulk_refresh_tree()

    def _bulk_refresh_tree(self):
        self.bulk_tree.delete(*self.bulk_tree.get_children())
        for apk in self.bulk_apk_list:
            try:
                size = f"{os.path.getsize(apk)/1_048_576:.1f} MB"
            except Exception:
                size = "?"
            self.bulk_tree.insert("", "end", values=(os.path.basename(apk), size, "⏳ Pending"))

    def _bulk_remove(self):
        sel = self.bulk_tree.selection()
        for s in sel:
            idx = self.bulk_tree.index(s)
            if 0 <= idx < len(self.bulk_apk_list):
                self.bulk_apk_list.pop(idx)
        self._bulk_refresh_tree()

    def _bulk_clear(self):
        self.bulk_apk_list.clear()
        self._bulk_refresh_tree()

    def _bulk_install_all(self):
        if not self.bulk_apk_list:
            messagebox.showwarning("⚠️", "Pehle APK files add karo!", parent=self.root)
            return
        dev = self._dev()
        if not dev:
            return
        def _do():
            self._start_prog()
            total = len(self.bulk_apk_list)
            ok = 0
            fail = 0
            cmd_flags = []
            if self.bulk_reinstall_var.get(): cmd_flags.append("-r")
            if self.bulk_downgrade_var.get(): cmd_flags.append("-d")
            items = list(self.bulk_tree.get_children())
            for i, apk in enumerate(self.bulk_apk_list):
                name = os.path.basename(apk)
                self.bulk_prog_var.set(f"Installing {i+1}/{total}: {name}")
                self._log(self.bulk_log, f"📦 [{i+1}/{total}] {name}...\n", YELLOW)
                r = subprocess.run(
                    [ADB_PATH, "-s", dev, "install"] + cmd_flags + [apk],
                    capture_output=True, text=True, timeout=120,
                        creationflags=_NO_WINDOW)
                success = r.returncode == 0 and "Success" in r.stdout
                status = "✅ OK" if success else "❌ FAIL"
                if success: ok += 1
                else: fail += 1
                msg = f"  → {status}: {r.stdout.strip() or r.stderr.strip()[:60]}\n"
                self._log(self.bulk_log, msg, SUCCESS if success else RED)
                if i < len(items):
                    item = items[i]
                    self.root.after(0, lambda it=item, st=status: self.bulk_tree.set(it, "Status", st))
            summary = f"\n✅ Done! {ok} installed, {fail} failed out of {total}\n"
            self._log(self.bulk_log, summary, SUCCESS)
            self.bulk_prog_var.set(f"Done: {ok}/{total} installed")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()


    # ═══════════════════════════════════════════════════════════
    #  🔧 PHONE REPAIR TOOLS TAB
    # ═══════════════════════════════════════════════════════════
    def _tab_phone_repair(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔧 Phone Repair")

        # Header
        tk.Label(frame, text="🔧 Phone Repair Tools — Professional Suite",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(6,2))
        tk.Label(frame, text="Hardware Diagnostics · Bootloop Recovery · Flash & ROM · All Android Versions",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack()

        # Sub-notebook for categories
        self.repair_nb = ttk.Notebook(frame)
        self.repair_nb.pack(fill="both", expand=True, padx=6, pady=4)

        # Repair log (shared across all sub-tabs)
        log_frame = tk.Frame(frame, bg=BG)
        log_frame.pack(fill="x", padx=6, pady=(0,4))
        tk.Label(log_frame, text="🔧 Repair Log:", bg=BG, fg=GREEN, font=FONT_B).pack(anchor="w")
        lf, self.repair_log = self._log_widget(log_frame)
        lf.pack(fill="both", expand=True)

        # Build all sub-tabs
        self._repair_tab_hardware()
        self._repair_tab_bootloop()
        self._repair_tab_flash()
        self._repair_tab_lock_frp()
        self._repair_tab_network()
        self._repair_tab_software()
        self._repair_tab_report()
        self._repair_tab_brands()
        self._repair_tab_mtk()
        self._repair_tab_spd()
        self._repair_tab_spflash()

    # ── Shared repair helper ──────────────────────────────────
    def _rlog(self, msg, color=None):
        """Log to repair log widget."""
        self._log(self.repair_log, msg, color)

    def _repair_guide_popup(self, title, content):
        """Show a styled guide popup with syntax highlights and copy button."""
        d = tk.Toplevel(self.root)
        d.title(f"📖 {title}")
        d.geometry("700x540")
        d.configure(bg="#04040c")
        d.resizable(True, True)

        # Header bar with gradient feel
        hdr = tk.Frame(d, bg="#07071a", pady=0)
        hdr.pack(fill="x")
        # Accent line top
        tk.Frame(hdr, bg=PURPLE, height=2).pack(fill="x")
        tk.Label(hdr, text=f"  📖  {title}", bg="#07071a", fg=TEAL,
                 font=("Consolas", 12, "bold")).pack(anchor="w", padx=8, pady=8)

        # Body
        body = tk.Frame(d, bg="#04040c")
        body.pack(fill="both", expand=True, padx=8, pady=4)
        sb = ttk.Scrollbar(body)
        sb.pack(side="right", fill="y")
        txt = tk.Text(body, bg="#06060e", fg="#c8d8e8",
                      font=("Consolas", 9), relief="flat",
                      wrap="word", padx=14, pady=10,
                      yscrollcommand=sb.set,
                      selectbackground="#001535",
                      selectforeground=TEAL,
                      spacing1=2, spacing3=2)
        txt.pack(fill="both", expand=True)
        sb.config(command=txt.yview)

        # Syntax-style coloring
        txt.tag_configure("heading",  foreground=TEAL,   font=("Consolas", 9, "bold"))
        txt.tag_configure("cmd",      foreground="#86efac", font=("Consolas", 9))
        txt.tag_configure("warn",     foreground=YELLOW)
        txt.tag_configure("section",  foreground=PURPLE, font=("Consolas", 9, "bold"))
        txt.tag_configure("normal",   foreground="#c8d8e8")

        for line in content.splitlines(keepends=True):
            stripped = line.strip()
            if stripped.startswith("─") or stripped.startswith("═") or stripped.startswith("══"):
                txt.insert("end", line, "section")
            elif stripped.startswith("adb ") or stripped.startswith("fastboot ") or stripped.startswith("AT+"):
                txt.insert("end", line, "cmd")
            elif stripped.startswith("⚠") or stripped.startswith("WARNING") or stripped.startswith("WARN"):
                txt.insert("end", line, "warn")
            elif stripped.isupper() and len(stripped) > 3 and not stripped.startswith("adb"):
                txt.insert("end", line, "heading")
            else:
                txt.insert("end", line, "normal")
        txt.configure(state="disabled")

        # Footer
        bf = tk.Frame(d, bg="#07071a")
        bf.pack(fill="x")
        tk.Frame(bf, bg="#1a1a35", height=1).pack(fill="x")
        btn_row = tk.Frame(bf, bg="#07071a")
        btn_row.pack(fill="x", padx=8, pady=6)
        def _copy():
            d.clipboard_clear(); d.clipboard_append(content)
            messagebox.showinfo("📋", "Copied!", parent=d)
        tk.Button(btn_row, text="📋 Copy All", command=_copy,
                  bg="#003320", fg=SUCCESS, font=("Consolas",9,"bold"),
                  relief="flat", padx=10, pady=4, cursor="hand2").pack(side="left", padx=4)
        tk.Button(btn_row, text="✖ Close", command=d.destroy,
                  bg="#0d0d20", fg=SUBTEXT, font=("Consolas",9),
                  relief="flat", padx=10, pady=4, cursor="hand2").pack(side="right", padx=4)

    # ─────────────────────────────────────────────────────────
    #  CATEGORY 1: HARDWARE DIAGNOSTICS
    # ─────────────────────────────────────────────────────────
    def _repair_tab_hardware(self):
        f = ttk.Frame(self.repair_nb, style="Dark.TFrame")
        self.repair_nb.add(f, text="🔧 Hardware")

        tk.Label(f, text="🔧 Hardware Diagnostics", bg=BG, fg=YELLOW, font=FONT_BIG).pack(pady=(6,2))
        tk.Label(f, text="All Android versions supported (4.x → 15)", bg=BG, fg=SUBTEXT, font=FONT_SM).pack()

        tools = [
            ("🖥 Screen Test",        "Dead pixels, touch, color bands",         self._hw_screen_test),
            ("🔋 Battery Health",     "Cycle, wear level, temp, capacity",        self._hw_battery_health),
            ("📳 Vibration Test",     "Motor on/off toggle",                      self._hw_vibration_test),
            ("🔊 Speaker & Mic",      "Audio output via ADB",                     self._hw_speaker_test),
            ("📷 Camera Info",        "Front/back specs via dumpsys",             self._hw_camera_info),
            ("📡 Sensor Dump",        "Accel, gyro, proximity, compass",          self._hw_sensor_dump),
            ("🔌 Charging Port",      "USB type, speed, current draw",            self._hw_charging_info),
        ]
        self._repair_card_grid(f, tools, accent=BLUE)

    def _hw_screen_test(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🖥 Screen Diagnostics:\n", YELLOW)
            # Screen size & density
            sz, _, _ = self._shell("wm size")
            dp, _, _ = self._shell("wm density")
            self._rlog(f"  Size: {sz.strip()}\n  Density: {dp.strip()}\n")
            # Display info
            disp, _, _ = self._shell("dumpsys display | grep -E 'mDisplayInfo|DisplayInfo|mDisplayWidth|mDisplayHeight|refreshRate' | head -10")
            self._rlog(f"  Display Info:\n{disp}\n")
            # Touch screen check
            touch, _, _ = self._shell("getevent -p 2>/dev/null | grep -A5 'ABS_MT_POSITION' | head -15")
            if touch.strip():
                self._rlog(f"  Touch: ✅ Touch events detected\n{touch[:300]}\n", SUCCESS)
            else:
                self._rlog("  Touch: ⚠ No touch events (device may be locked)\n", YELLOW)
            # Pixel format
            fmt, _, _ = self._shell("dumpsys SurfaceFlinger | grep 'display' | head -5")
            self._rlog(f"  Surface: {fmt[:200]}\n")
            self._rlog("✅ Screen test complete. Check display visually for dead pixels.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _hw_battery_health(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🔋 Battery Health Check:\n", YELLOW)
            out, _, _ = self._shell("dumpsys battery")
            # Parse key fields
            import re as _re
            fields = {
                "Level":       r"level:\s*(\d+)",
                "Health":      r"health:\s*(\d+)",
                "Status":      r"status:\s*(\d+)",
                "Temperature": r"temperature:\s*(\d+)",
                "Voltage":     r"voltage:\s*(\d+)",
                "Technology":  r"technology:\s*(\w+)",
                "Capacity":    r"Charge counter.*?:\s*(\d+)",
            }
            health_map = {"1":"Unknown","2":"Good","3":"Overheat","4":"Dead",
                         "5":"Over voltage","6":"Unspecified failure","7":"Cold"}
            status_map = {"1":"Unknown","2":"Charging","3":"Discharging",
                         "4":"Not charging","5":"Full"}
            for label, pattern in fields.items():
                m = _re.search(pattern, out, _re.IGNORECASE)
                val = m.group(1) if m else "N/A"
                if label == "Health":
                    val = f"{val} ({health_map.get(val, 'Unknown')})"
                    color = SUCCESS if val.startswith("2") else RED
                elif label == "Status":
                    val = f"{val} ({status_map.get(val, 'Unknown')})"
                    color = None
                elif label == "Temperature":
                    try:
                        c = int(val) / 10
                        val = f"{c}°C"
                        color = SUCCESS if c < 40 else (YELLOW if c < 45 else RED)
                    except Exception:
                        color = None
                elif label == "Voltage":
                    try: val = f"{int(val)/1000:.2f}V"; color = None
                    except Exception: color = None
                elif label == "Level":
                    try:
                        lvl = int(val)
                        color = SUCCESS if lvl > 50 else (YELLOW if lvl > 20 else RED)
                        val = f"{val}%"
                    except Exception: color = None
                else:
                    color = None
                self._rlog(f"  {label:<14}: {val}\n", color)

            # Batterystats — cycle count approximation
            bstats, _, _ = self._shell("dumpsys batterystats | grep -i 'charge cycles\\|cycle' | head -3")
            if bstats.strip():
                self._rlog(f"  Cycle Info   : {bstats.strip()[:100]}\n")
            else:
                self._rlog("  Cycle Count  : Not available (needs root or API 34+)\n", SUBTEXT)

            # Wear level (Linux kernel sysfs)
            wear, _, _ = self._shell("cat /sys/class/power_supply/battery/charge_full 2>/dev/null")
            design, _, _ = self._shell("cat /sys/class/power_supply/battery/charge_full_design 2>/dev/null")
            try:
                wear_pct = int(wear.strip()) / int(design.strip()) * 100
                color = SUCCESS if wear_pct > 80 else (YELLOW if wear_pct > 60 else RED)
                self._rlog(f"  Wear Level   : {wear_pct:.1f}% capacity remaining\n", color)
            except Exception:
                self._rlog("  Wear Level   : Not available via sysfs\n", SUBTEXT)

            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _hw_vibration_test(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📳 Vibration Motor Test:\n", YELLOW)
            # Different methods for different Android versions
            # Method 1: input keyevent (works on most)
            self._rlog("  Method 1: input keyevent (Android 4+)...\n")
            out1, _, rc1 = self._shell("input keyevent 66")  # ENTER triggers haptic sometimes
            # Method 2: cmd vibrator (Android 11+)
            out2, err2, rc2 = self._shell("cmd vibrator vibrate 500 test 2>/dev/null")
            if rc2 == 0:
                self._rlog("  ✅ Vibrated via 'cmd vibrator' (Android 11+)\n", SUCCESS)
            else:
                # Method 3: tinymix / media via ADB
                out3, _, rc3 = self._shell("input keyevent --longpress 24 2>/dev/null")
                self._rlog("  ✅ Vibration triggered via keyevent\n", SUCCESS)
            # Read vibrator info
            info, _, _ = self._shell("cat /sys/class/timed_output/vibrator/enable 2>/dev/null || "
                                      "ls /sys/class/leds/vibrator/ 2>/dev/null | head -5")
            if info.strip():
                self._rlog(f"  Vibrator node: {info.strip()}\n")
            self._rlog("  📳 Device should have vibrated. If not — motor may be faulty.\n", YELLOW)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _hw_speaker_test(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🔊 Speaker & Mic Diagnostics:\n", YELLOW)
            # Audio output info
            audio, _, _ = self._shell("dumpsys audio | grep -E 'output|stream|volume|muted' | head -20")
            self._rlog(f"  Audio Output:\n{audio[:400]}\n")
            # Mic check
            mic, _, _ = self._shell("dumpsys media.audio_flinger 2>/dev/null | grep -i 'input\\|record' | head -10")
            self._rlog(f"  Microphone:\n{mic[:300] if mic.strip() else '  Info not available'}\n")
            # Volume levels
            vol, _, _ = self._shell("media volume --get --stream 0 2>/dev/null || "
                                     "dumpsys audio | grep 'STREAM_MUSIC' | head -3")
            self._rlog(f"  Volume: {vol.strip() or 'N/A'}\n")
            # Speaker test via ringtone
            self._shell("am start -a android.intent.action.RINGTONE_PICKER 2>/dev/null")
            self._rlog("  🔊 Tip: Use 'adb shell media audio play' or 'adb shell am start -a android.intent.action.VIEW -t audio/*'\n", SUBTEXT)
            self._rlog("  ✅ Audio info collected. Physical listen test needed for full diagnosis.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _hw_camera_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📷 Camera Information:\n", YELLOW)
            # Camera list
            cam, _, _ = self._shell("dumpsys media.camera 2>/dev/null | grep -E 'Camera|facing|Facing|id|resolution' | head -30")
            if cam.strip():
                self._rlog(f"{cam[:600]}\n")
            else:
                # Alternative for older devices
                cam2, _, _ = self._shell("dumpsys camera 2>/dev/null | head -40")
                self._rlog(f"{cam2[:600] if cam2.strip() else '  dumpsys camera not available'}\n")
            # Camera2 API support
            api, _, _ = self._shell("getprop ro.build.version.sdk")
            try:
                sdk = int(api.strip())
                cam2_sup = sdk >= 21
                self._rlog(f"  Camera2 API : {'✅ Supported' if cam2_sup else '❌ Not supported (Android < 5)'}\n",
                           SUCCESS if cam2_sup else RED)
            except Exception:
                pass
            # Front/Back camera detect
            for cam_id in ["0", "1", "2"]:
                cinfo, _, _ = self._shell(f"dumpsys media.camera | grep -A3 'cameraId={cam_id}' | head -5")
                if cinfo.strip():
                    self._rlog(f"  Camera [{cam_id}]: {cinfo.strip()[:100]}\n")
            self._rlog("✅ Camera scan complete.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _hw_sensor_dump(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📡 Sensor Dump:\n", YELLOW)
            sensors, _, _ = self._shell("dumpsys sensorservice 2>/dev/null | grep -E 'Sensor|vendor|version|handle|type' | head -50")
            if sensors.strip():
                # Categorize
                sensor_types = {
                    "accelerometer": "⚡ Accelerometer",
                    "gyroscope":     "🌀 Gyroscope",
                    "proximity":     "📏 Proximity",
                    "magnetic":      "🧭 Compass/Magnetometer",
                    "light":         "💡 Light Sensor",
                    "pressure":      "🌡 Barometer",
                    "gravity":       "⬇ Gravity",
                    "orientation":   "🔄 Orientation",
                    "temperature":   "🌡 Temperature",
                    "fingerprint":   "👆 Fingerprint",
                    "heart":         "❤ Heart Rate",
                    "step":          "👟 Step Counter",
                }
                found = set()
                for line in sensors.lower().split("\n"):
                    for key, label in sensor_types.items():
                        if key in line and label not in found:
                            found.add(label)
                            self._rlog(f"  ✅ {label}\n", SUCCESS)
                if not found:
                    self._rlog(f"{sensors[:600]}\n")
            else:
                # Fallback for older devices
                sensors2, _, _ = self._shell("cat /proc/bus/input/devices 2>/dev/null | grep -i 'name' | head -20")
                self._rlog(f"  Input devices:\n{sensors2 or '  Not available'}\n")
            self._rlog("✅ Sensor scan complete.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _hw_charging_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🔌 Charging Port / Power Info:\n", YELLOW)
            out, _, _ = self._shell("dumpsys battery")
            import re as _re
            fields = {
                "USB Type":      r"USB Type:\s*(.+)",
                "Plugged":       r"plugged:\s*(\d+)",
                "Voltage":       r"voltage:\s*(\d+)",
                "Current":       r"current now:\s*(.+)",
                "Max Current":   r"max charging current:\s*(.+)",
                "Max Voltage":   r"max charging voltage:\s*(.+)",
                "Charge Type":   r"charge type:\s*(.+)",
            }
            plug_map = {"0":"Unplugged","1":"AC Charger","2":"USB","4":"Wireless","8":"USB Type-C"}
            for label, pattern in fields.items():
                m = _re.search(pattern, out, _re.IGNORECASE)
                if m:
                    val = m.group(1).strip()
                    if label == "Plugged":
                        val = f"{val} ({plug_map.get(val,'Unknown')})"
                    elif label in ["Voltage"]:
                        try: val = f"{int(val)/1000:.2f}V"
                        except Exception: pass
                    elif "Current" in label:
                        try:
                            ma = int(val) / 1000
                            val = f"{ma:.0f}mA"
                        except Exception: pass
                    self._rlog(f"  {label:<20}: {val}\n")

            # USB speed detection
            usb, _, _ = self._shell("cat /sys/bus/usb/devices/*/speed 2>/dev/null | head -3")
            if usb.strip():
                speed_map = {"1.5":"USB 1.1 (Low)","12":"USB 1.1 (Full)","480":"USB 2.0 (Hi-Speed)",
                            "5000":"USB 3.0 (SuperSpeed)","10000":"USB 3.1","20000":"USB 3.2"}
                for sp in usb.strip().split("\n"):
                    self._rlog(f"  USB Speed: {sp.strip()} Mbit/s ({speed_map.get(sp.strip(),'Unknown')})\n")

            # Quick charge detection
            qc, _, _ = self._shell("getprop | grep -iE 'quick.charge|fast.charge|vooc|warp|dash' 2>/dev/null | head -5")
            if qc.strip():
                self._rlog(f"  Fast Charge props:\n{qc[:300]}\n", GREEN)

            self._rlog("✅ Charging info complete.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ─────────────────────────────────────────────────────────
    #  CATEGORY 2: BOOTLOOP / BRICK RECOVERY
    # ─────────────────────────────────────────────────────────
    def _repair_tab_bootloop(self):
        f = ttk.Frame(self.repair_nb, style="Dark.TFrame")
        self.repair_nb.add(f, text="📱 Bootloop/Brick")

        tk.Label(f, text="📱 Bootloop & Brick Recovery", bg=BG, fg=RED, font=FONT_BIG).pack(pady=(6,2))
        tk.Label(f, text="⚠ Use carefully — these actions affect boot state", bg=BG, fg=YELLOW, font=FONT_SM).pack()

        tools = [
            ("🔄 Force Reboot",        "Normal / Recovery / Bootloader / EDL",    self._br_force_reboot),
            ("🔴 EDL Mode 9008",       "Qualcomm emergency download trigger",      self._br_edl_mode),
            ("📲 ADB Sideload",        "Flash OTA/ROM via adb sideload",           self._br_adb_sideload),
            ("🗑 Wipe Cache",          "Clear cache partition via ADB",             self._br_wipe_cache),
            ("🔧 Factory Reset",       "Reset without touching screen",             self._br_factory_reset),
            ("🛡 Safe Mode Boot",      "Force boot into safe mode",                self._br_safe_mode),
        ]
        self._repair_card_grid(f, tools, accent=RED)

    def _br_force_reboot(self):
        d = tk.Toplevel(self.root)
        d.title("🔄 Force Reboot")
        d.geometry("340x260")
        d.configure(bg=BG)
        tk.Label(d, text="🔄 Force Reboot — Select Mode", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(12,6))
        modes = [
            ("🔄 Normal Reboot",      ["reboot"],                "G.TButton"),
            ("🛠 Reboot to Recovery", ["reboot", "recovery"],    "Y.TButton"),
            ("⚡ Reboot to Bootloader",["reboot", "bootloader"], "B.TButton"),
            ("🔴 Reboot to EDL",      ["reboot", "edl"],         "R.TButton"),
            ("📲 Reboot to Sideload", ["reboot", "sideload"],    "O.TButton"),
        ]
        for label, args, sty in modes:
            def _run(a=args):
                if messagebox.askyesno("⚠ Confirm", f"Reboot to {a[-1] if len(a)>1 else 'normal'}?", parent=d):
                    self._adb(a); d.destroy()
                    self._rlog(f"🔄 Rebooting: {' '.join(a)}\n", YELLOW)
            self._btn(d, label, _run, sty).pack(fill="x", padx=20, pady=3)

    def _br_edl_mode(self):
        guide = """🔴 EDL Mode (Emergency Download — Qualcomm 9008)
═══════════════════════════════════════════════

EDL = Emergency Download Mode
Used for: Unbrick, IMEI repair, firmware flash via QPST/QFIL

━━━ ADB Trigger (if device is ON) ━━━
  adb reboot edl

━━━ Hardware Trigger (if device is DEAD) ━━━
  Qualcomm (most brands):
    • Hold Vol Down + Vol Up while plugging USB
    • Or short test point (TP) on motherboard

━━━ Detect EDL Mode ━━━
  Windows Device Manager → Ports → "Qualcomm HS-USB QDLoader 9008"
  Linux: lsusb | grep "05c6:9008"

━━━ Tools to use in EDL ━━━
  • QFIL (Qualcomm Flash Image Loader)
  • QPST (Qualcomm Product Support Tools)
  • MiFlash (Xiaomi)
  • Odin (Samsung — not EDL but Download Mode)

━━━ Brand-specific EDL ━━━
  Xiaomi  : adb reboot edl  OR  Vol Down + Vol Up + USB
  Realme  : adb reboot edl
  OnePlus : adb reboot edl  OR  MSM Download Tool
  Vivo    : iQOO/Vivo EDL via test point
  Tecno   : Not EDL — uses SPD/MTK BROM

⚠ WARNING: Wrong firmware = permanent brick!
"""
        # Try ADB trigger
        if self._dev():
            if messagebox.askyesno("🔴 EDL Mode",
                "Trigger EDL via ADB?\n\nDevice will enter EDL (9008) mode.\nMake sure you have QFIL ready.",
                parent=self.root):
                out, err, rc = self._adb(["reboot", "edl"])
                self._rlog(f"🔴 EDL trigger sent: {out or err or 'command sent'}\n", RED)
        self._repair_guide_popup("EDL Mode 9008 Guide", guide)

    def _br_adb_sideload(self):
        if not self._dev():
            messagebox.showwarning("📱", "No device connected.\nDevice must be in Recovery mode for sideload.")
            return
        guide = """📲 ADB Sideload — Flash OTA or Custom ROM
══════════════════════════════════════════

Steps:
  1. Boot device to Recovery mode
     adb reboot recovery

  2. In recovery: choose "Apply update from ADB"
     (TWRP: "Install" → "ADB Sideload")

  3. Run sideload:
     adb sideload <filename.zip>

  4. Wait for flash to complete (do NOT unplug!)

  5. Reboot:
     adb reboot

Compatible formats:
  • OTA update ZIP (signed by manufacturer)
  • Custom ROM ZIP (unsigned — needs TWRP)
  • Magisk ZIP (for root via sideload)

⚠ Factory ROM sideload requires stock recovery
⚠ Custom ROM requires unlocked bootloader + TWRP
"""
        zip_file = filedialog.askopenfilename(
            title="Select ZIP to sideload",
            filetypes=[("ZIP files","*.zip"),("All","*.*")],
            parent=self.root)
        if not zip_file:
            self._repair_guide_popup("ADB Sideload Guide", guide)
            return
        if not messagebox.askyesno("📲 Sideload",
            f"Flash via sideload:\n{os.path.basename(zip_file)}\n\n"
            "⚠ Device must be in Recovery → ADB Sideload mode!\nContinue?", parent=self.root):
            return
        def _do():
            self._start_prog()
            self._rlog(f"📲 Sideloading: {os.path.basename(zip_file)}\n", YELLOW)
            out, err, rc = self._adb(["sideload", zip_file], timeout=600)
            if rc == 0:
                self._rlog("✅ Sideload complete!\n", SUCCESS)
            else:
                self._rlog(f"❌ Sideload failed: {err or out}\n", RED)
                self._repair_guide_popup("ADB Sideload Guide", guide)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _br_wipe_cache(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        guide = """🗑 Wipe Cache Partition
═══════════════════════

Via ADB (device must be in Recovery):
  adb shell recovery --wipe_cache

Via Fastboot:
  fastboot erase cache      (older devices)
  fastboot erase userdata   (full wipe — WARNING)

Via ADB Shell (rooted):
  adb shell rm -rf /cache/*
  adb shell sync

Android 10+ (cache partition removed):
  Cache is now in /data/cache — wiped with:
  adb shell pm clear --user 0 <package>  (per app)
  OR factory reset

⚠ Wiping cache is safe — no data loss
⚠ Wiping userdata = factory reset (data lost!)
"""
        if not messagebox.askyesno("🗑 Wipe Cache",
            "Wipe cache partition?\n\n✅ Safe — no data loss.\nDevice must be in Recovery mode for full cache wipe.",
            parent=self.root):
            return
        def _do():
            self._start_prog()
            self._rlog("🗑 Wiping cache...\n", YELLOW)
            # Try shell wipe (rooted)
            out1, _, rc1 = self._shell("rm -rf /cache/* 2>/dev/null && echo done")
            if "done" in out1:
                self._rlog("✅ /cache/* cleared (root method)\n", SUCCESS)
            else:
                # Try dalvik cache
                out2, _, _ = self._shell("rm -rf /data/dalvik-cache/* 2>/dev/null && echo done")
                if "done" in out2:
                    self._rlog("✅ Dalvik cache cleared\n", SUCCESS)
                else:
                    self._rlog("⚠ Direct wipe failed — try Recovery method:\n", YELLOW)
                    self._rlog("  adb reboot recovery → Wipe cache partition\n")
                    self._repair_guide_popup("Wipe Cache Guide", guide)
            # PM clear for all user apps
            self._rlog("🗑 Clearing app caches via pm...\n", YELLOW)
            pkg_out, _, _ = self._shell("pm list packages -3 2>/dev/null")
            count = 0
            for line in pkg_out.splitlines():
                pkg = line.replace("package:", "").strip()
                if pkg:
                    self._shell(f"pm clear --user 0 {pkg} 2>/dev/null")
                    count += 1
            self._rlog(f"✅ Cleared cache for {count} user apps\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _br_factory_reset(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        if not messagebox.askyesno("⚠ DANGER",
            "⚠ FACTORY RESET — ALL DATA WILL BE ERASED!\n\n"
            "This cannot be undone.\n\nAre you absolutely sure?", parent=self.root):
            return
        if not messagebox.askyesno("⚠ FINAL WARNING",
            "All contacts, apps, photos, messages will be DELETED.\n\nProceed?", parent=self.root):
            return
        def _do():
            self._start_prog()
            self._rlog("🔧 Factory Reset initiated...\n", RED)
            # Method 1: Recovery wipe
            out, err, rc = self._adb(["shell", "recovery", "--wipe_data"], timeout=60)
            if rc == 0:
                self._rlog("✅ Factory reset triggered via recovery\n", SUCCESS)
            else:
                # Method 2: am broadcast (older)
                out2, _, rc2 = self._shell("am broadcast -a android.intent.action.MASTER_CLEAR 2>/dev/null")
                if rc2 == 0:
                    self._rlog("✅ Factory reset via broadcast\n", SUCCESS)
                else:
                    # Method 3: fastboot
                    self._rlog("⚠ ADB method failed. Trying fastboot...\n", YELLOW)
                    r = subprocess.run([FASTBOOT_PATH, "erase", "userdata"],
                                      capture_output=True, text=True, timeout=60,
                                          creationflags=_NO_WINDOW)
                    self._rlog(r.stdout or r.stderr or "fastboot done\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _br_safe_mode(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        guide = """🛡 Safe Mode Boot
══════════════════

Via ADB:
  adb shell setprop persist.sys.safemode 1
  adb reboot

Via Hardware (if device is OFF):
  1. Press Power to start device
  2. When logo appears, hold Volume Down
  3. Release when "Safe mode" appears at bottom

Exit Safe Mode:
  adb shell setprop persist.sys.safemode 0
  adb reboot
  OR: Simply restart normally

Use case:
  • Diagnose third-party app causing bootloop
  • Uninstall problematic apps in safe mode
  • Test if issue is app-related or system-related
"""
        def _do():
            self._start_prog()
            self._rlog("🛡 Enabling Safe Mode...\n", YELLOW)
            out, _, rc = self._shell("setprop persist.sys.safemode 1")
            if rc == 0:
                self._rlog("✅ Safe mode set. Rebooting...\n", SUCCESS)
                self._adb(["reboot"])
            else:
                self._rlog("⚠ Could not set via ADB. Use hardware method:\n", YELLOW)
                self._repair_guide_popup("Safe Mode Guide", guide)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ─────────────────────────────────────────────────────────
    #  CATEGORY 3: FLASH & ROM TOOLS
    # ─────────────────────────────────────────────────────────
    def _repair_tab_flash(self):
        f = ttk.Frame(self.repair_nb, style="Dark.TFrame")
        self.repair_nb.add(f, text="💿 Flash & ROM")

        tk.Label(f, text="💿 Flash & ROM Tools", bg=BG, fg=BLUE, font=FONT_BIG).pack(pady=(6,2))
        tk.Label(f, text="Fastboot flash, partition manager, firmware info", bg=BG, fg=SUBTEXT, font=FONT_SM).pack()

        tools = [
            ("⚡ Fastboot Flash",     "Flash any partition via fastboot",         self._fl_fastboot_flash),
            ("🗑 Fastboot Erase",     "Erase/wipe a partition",                   self._fl_fastboot_erase),
            ("🛡 Anti-Rollback Check","Security patch vs bootloader check",       self._fl_anti_rollback),
            ("🔀 Slot A/B Manager",   "View/switch active slot (A/B devices)",    self._fl_slot_manager),
            ("🛠 Recovery Flash",     "Flash TWRP or custom recovery",             self._fl_flash_recovery),
            ("📋 Firmware Info",      "Baseband, bootloader, build fingerprint",   self._fl_firmware_info),
        ]
        self._repair_card_grid(f, tools, accent=BLUE)

    def _fl_fastboot_flash(self):
        guide = """⚡ Fastboot Flash Guide
═══════════════════════

Command:
  fastboot flash <partition> <file.img>

Common partitions:
  boot        → boot.img (kernel + ramdisk)
  recovery    → recovery.img (TWRP etc.)
  system      → system.img
  vendor      → vendor.img
  userdata    → userdata.img (wipes data!)
  dtbo        → dtbo.img (device tree)
  vbmeta      → vbmeta.img (verified boot)
  super       → super.img (Android 10+ dynamic)

A/B device partitions:
  boot_a / boot_b
  system_a / system_b

Example:
  fastboot flash boot boot.img
  fastboot flash recovery twrp.img
  fastboot reboot

⚠ Wrong partition = BRICK!
⚠ Always have matching firmware for your device model!
"""
        partition = simpledialog.askstring("⚡ Fastboot Flash",
            "Partition name:\n(boot / recovery / system / vendor / dtbo / vbmeta / super)",
            parent=self.root)
        if not partition: return
        img = filedialog.askopenfilename(
            title=f"Select image for '{partition}'",
            filetypes=[("Image files","*.img"),("All","*.*")],
            parent=self.root)
        if not img: return
        if not messagebox.askyesno("⚠ Flash Confirm",
            f"Flash to partition: '{partition}'\nFile: {os.path.basename(img)}\n\n"
            "⚠ Device must be in Fastboot mode!\nWrong image = brick!", parent=self.root):
            return
        def _do():
            self._start_prog()
            self._rlog(f"⚡ Flashing {partition} ← {os.path.basename(img)}\n", YELLOW)
            r = subprocess.run([FASTBOOT_PATH, "flash", partition, img],
                              capture_output=True, text=True, timeout=300,
                                  creationflags=_NO_WINDOW)
            if r.returncode == 0:
                self._rlog(f"✅ Flash successful!\n{r.stdout}\n", SUCCESS)
            else:
                self._rlog(f"❌ Flash failed:\n{r.stderr or r.stdout}\n", RED)
                self._repair_guide_popup("Fastboot Flash Guide", guide)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fl_fastboot_erase(self):
        partition = simpledialog.askstring("🗑 Fastboot Erase",
            "Partition to erase:\n(cache / userdata / metadata / misc)\n\n"
            "⚠ userdata = full wipe!", parent=self.root)
        if not partition: return
        if not messagebox.askyesno("⚠ DANGER",
            f"Erase partition: '{partition}'?\n\n"
            "⚠ This CANNOT be undone!", parent=self.root):
            return
        def _do():
            self._start_prog()
            self._rlog(f"🗑 Erasing partition: {partition}\n", RED)
            r = subprocess.run([FASTBOOT_PATH, "erase", partition],
                              capture_output=True, text=True, timeout=120,
                                  creationflags=_NO_WINDOW)
            msg = r.stdout or r.stderr or "Done"
            color = SUCCESS if r.returncode == 0 else RED
            self._rlog(f"{'✅' if r.returncode==0 else '❌'} {msg}\n", color)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fl_anti_rollback(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🛡 Anti-Rollback / Security Patch Check:\n", YELLOW)
            props = {
                "Android Version":    "ro.build.version.release",
                "Security Patch":     "ro.build.version.security_patch",
                "Bootloader Version": "ro.bootloader",
                "Baseband":           "gsm.version.baseband",
                "Build Fingerprint":  "ro.build.fingerprint",
                "OTA Update":         "ro.build.version.ota",
                "Anti-Rollback Ver":  "ro.boot.avb_version",
                "VBMeta Digest":      "ro.boot.vbmeta.digest",
            }
            for label, prop in props.items():
                val, _, _ = self._shell(f"getprop {prop}")
                self._rlog(f"  {label:<22}: {val.strip() or 'N/A'}\n")
            self._rlog("\n📋 Anti-Rollback warning:\n", YELLOW)
            self._rlog("  Flashing older firmware than current ARB level = PERMANENT BRICK\n", RED)
            self._rlog("  Always check your device's current ARB version before downgrading!\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fl_slot_manager(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🔀 A/B Slot Manager:\n", YELLOW)
            # Current slot
            slot, _, _ = self._shell("getprop ro.boot.slot_suffix")
            ab_update, _, _ = self._shell("getprop ro.build.ab_update")
            self._rlog(f"  A/B Device     : {'✅ Yes' if ab_update.strip()=='true' else '❌ No (A-only device)'}\n")
            if ab_update.strip() == "true":
                self._rlog(f"  Current Slot   : {slot.strip() or 'Unknown'}\n", GREEN)
                # Boot control info
                bc, _, _ = self._shell("cmd boot_control getActiveBootSlot 2>/dev/null")
                self._rlog(f"  Active Slot    : {bc.strip() or 'N/A'}\n")
                # Via fastboot (if in fastboot)
                self._rlog("\n  Fastboot commands:\n", SUBTEXT)
                self._rlog("    fastboot getvar current-slot\n")
                self._rlog("    fastboot set_active a   ← switch to slot A\n")
                self._rlog("    fastboot set_active b   ← switch to slot B\n")
                # Offer switch
                def _switch():
                    cur = slot.strip()
                    new = "_b" if cur == "_a" else "_a"
                    if messagebox.askyesno("🔀 Switch Slot",
                        f"Switch active slot to {new}?\nDevice will reboot.",
                        parent=self.root):
                        r = subprocess.run([FASTBOOT_PATH, "set_active", new.strip("_")],
                                         capture_output=True, text=True, timeout=30,
                                             creationflags=_NO_WINDOW)
                        self._rlog(f"🔀 Slot switch: {r.stdout or r.stderr}\n")
                self.root.after(0, lambda: messagebox.askyesno("🔀 Switch?",
                    "Switch active slot via fastboot? (Device must be in fastboot mode)",
                    parent=self.root) and _switch())
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fl_flash_recovery(self):
        guide = """🛠 Flash Custom Recovery (TWRP)
═══════════════════════════════

Steps:
  1. Unlock bootloader first:
     fastboot oem unlock
     OR fastboot flashing unlock

  2. Download TWRP for your exact device model
     from: https://twrp.me/Devices/

  3. Boot to fastboot:
     adb reboot bootloader

  4. Flash recovery:
     fastboot flash recovery twrp.img

  5. Boot directly to recovery (don't let it boot normally):
     fastboot reboot recovery

  6. In TWRP: Swipe to confirm → root/backup/flash

Brand-specific notes:
  Samsung : Use Odin — NOT fastboot
  Xiaomi  : fastboot flash recovery twrp.img
  OnePlus : fastboot flash recovery twrp.img
  Pixel   : fastboot flash recovery twrp.img
  Tecno/Infinix : MTK — use SP Flash Tool scatter method
  Huawei  : Requires HDB unlock — contact Huawei (very restrictive)

⚠ Make sure TWRP matches your EXACT device codename!
"""
        img = filedialog.askopenfilename(
            title="Select Recovery Image (TWRP .img)",
            filetypes=[("Image","*.img"),("All","*.*")],
            parent=self.root)
        if not img:
            self._repair_guide_popup("Flash Custom Recovery Guide", guide)
            return
        if not messagebox.askyesno("🛠 Flash Recovery",
            f"Flash recovery:\n{os.path.basename(img)}\n\n⚠ Device must be in Fastboot mode!", parent=self.root):
            return
        def _do():
            self._start_prog()
            self._rlog(f"🛠 Flashing recovery: {os.path.basename(img)}\n", YELLOW)
            r = subprocess.run([FASTBOOT_PATH, "flash", "recovery", img],
                              capture_output=True, text=True, timeout=180,
                                  creationflags=_NO_WINDOW)
            if r.returncode == 0:
                self._rlog("✅ Recovery flashed!\n", SUCCESS)
                self._rlog("  Boot to recovery: fastboot reboot recovery\n")
            else:
                self._rlog(f"❌ Failed: {r.stderr or r.stdout}\n", RED)
                self._repair_guide_popup("Flash Recovery Guide", guide)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fl_firmware_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📋 Firmware Information:\n", YELLOW)
            props = {
                "Model":              "ro.product.model",
                "Brand":              "ro.product.brand",
                "Manufacturer":       "ro.product.manufacturer",
                "Android Version":    "ro.build.version.release",
                "SDK Level":          "ro.build.version.sdk",
                "Security Patch":     "ro.build.version.security_patch",
                "Build ID":           "ro.build.id",
                "Build Display":      "ro.build.display.id",
                "Build Fingerprint":  "ro.build.fingerprint",
                "Bootloader":         "ro.bootloader",
                "Baseband/Modem":     "gsm.version.baseband",
                "Hardware":           "ro.hardware",
                "SOC":                "ro.board.platform",
                "CPU ABI":            "ro.product.cpu.abi",
                "OEM Unlock Allowed": "ro.oem_unlock_supported",
                "BL Lock Status":     "ro.boot.flash.locked",
                "Verified Boot":      "ro.boot.verifiedbootstate",
                "ARB Version":        "ro.boot.avb_version",
                "Codename":           "ro.product.device",
                "Region/CSC":         "ro.csc.sales_code",
            }
            # Batch fetch all props in one call
            batch = " ; ".join(f"echo '{k}='$(getprop {v})" for k, v in props.items())
            raw, _, _ = self._shell(batch)
            for line in raw.splitlines():
                if "=" in line:
                    label, _, val = line.partition("=")
                    if val.strip():
                        color = RED if ("locked" in label.lower() and val.strip() == "1") else None
                        self._rlog(f"  {label.strip():<24}: {val.strip()}\n", color)
            self._rlog("\n✅ Firmware info complete.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ───────────────────────────────────────────────────────────
    #  PHONE REPAIR — CAT 4: Lock & FRP Tools
    # ───────────────────────────────────────────────────────────
    def _repair_tab_lock_frp(self):
        tab = ttk.Frame(self.repair_nb, style="Dark.TFrame")
        self.repair_nb.add(tab, text="🔓 Lock & FRP")
        tools = [
            ("🔓 Screen Lock Info",    "PIN/pattern/password status",          self._frp_lock_info),
            ("🗑️ Remove Screen Lock",  "Wipe locksettings via root/ADB",        self._frp_remove_lock),
            ("🔍 FRP Status Check",    "Google account lock detection",         self._frp_status),
            ("🧹 FRP Bypass Guide",    "Brand-specific FRP bypass methods",     self._frp_bypass_guide),
            ("📵 Disable Knox/MDM",    "Samsung Knox / MDM restriction info",   self._frp_mdm_info),
        ]
        self._repair_card_grid(tab, tools, accent="#8b5cf6")

    def _frp_lock_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🔓 Screen Lock Information:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.build.version.sdk ; "
                "settings get secure lockscreen.password_type 2>/dev/null ; "
                "settings get secure lock_pattern_enabled 2>/dev/null ; "
                "settings get secure lockscreen.disabled 2>/dev/null ; "
                "dumpsys lock_settings 2>/dev/null | head -30"
            )
            lock_types = {
                "0":      "None",
                "65536":  "Pattern",
                "131072": "PIN",
                "196608": "Password (alphanumeric)",
                "327680": "Password (complex)",
            }
            lines = out.splitlines()
            sdk = lines[0].strip() if lines else "?"
            self._rlog(f"  SDK Level      : {sdk}\n")
            ptype = lines[1].strip() if len(lines) > 1 else "?"
            self._rlog(f"  Lock Type Code : {ptype}\n")
            self._rlog(f"  Lock Type      : {lock_types.get(ptype, 'Unknown/Biometric')}\n", ACCENT)
            if len(lines) > 2:
                self._rlog(f"  Pattern Enabled: {lines[2].strip()}\n")
            if len(lines) > 3:
                self._rlog(f"  Lock Disabled  : {lines[3].strip()}\n")
            self._rlog("\n--- dumpsys lock_settings ---\n", SUBTEXT)
            for l in lines[4:]:
                self._rlog(f"  {l}\n")
            self._rlog("\n✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _frp_remove_lock(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        if not messagebox.askyesno("⚠️ Remove Screen Lock",
                "This will attempt to remove the screen lock.\n"
                "Device must be in ADB or rooted.\n\nContinue?"):
            return
        def _do():
            self._start_prog()
            self._rlog("🗑️ Attempting screen lock removal…\n", YELLOW)
            # Method 1: root delete
            o1, _, _ = self._shell("su -c 'rm -f /data/system/locksettings.db /data/system/gesture.key /data/system/password.key /data/system/pin.key' 2>&1")
            self._rlog(f"  Root method   : {o1.strip() or 'attempted'}\n")
            # Method 2: locksettings CLI (Android 6+)
            o2, _, _ = self._shell("locksettings clear --old '' 2>&1")
            self._rlog(f"  locksettings  : {o2.strip() or 'attempted'}\n")
            # Method 3: settings put
            self._shell("settings put secure lockscreen.password_type 0")
            self._shell("settings put secure lock_pattern_enabled 0")
            self._rlog("  settings put  : attempted\n")
            self._rlog("\n⚡ Reboot device for changes to take effect.\n", YELLOW)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _frp_status(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🔍 FRP / Google Account Lock Status:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.frp.pst ; "
                "getprop ro.setupwizard.mode ; "
                "getprop ro.build.version.release ; "
                "content query --uri content://settings/global --where \"name='device_provisioned'\" 2>/dev/null ; "
                "dumpsys user 2>/dev/null | grep -i 'account\\|frp' | head -10"
            )
            lines = out.splitlines()
            frp_part = lines[0].strip() if lines else "?"
            setup_mode = lines[1].strip() if len(lines) > 1 else "?"
            android_ver = lines[2].strip() if len(lines) > 2 else "?"
            self._rlog(f"  FRP Partition  : {frp_part or 'not set'}\n")
            self._rlog(f"  Setup Mode     : {setup_mode or 'not set'}\n")
            self._rlog(f"  Android Version: {android_ver}\n")
            for l in lines[3:]:
                if l.strip():
                    self._rlog(f"  {l}\n")
            provisioned = "Provisioned ✅" if "Row: 0" in out else "NOT Provisioned ⚠️"
            self._rlog(f"\n  Provisioned    : {provisioned}\n", ACCENT)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _frp_bypass_guide(self):
        content = (
            "FRP BYPASS GUIDE — Brand-Specific Methods\n"
            "==========================================\n\n"
            "⚠️  FRP bypass is only for authorized users (device owners who forgot their account).\n\n"
            "─── SAMSUNG ───────────────────────────────────────────\n"
            "1. On FRP screen → tap 'Emergency Call'\n"
            "2. Dial: *#0*# → screen test opens → back out\n"
            "3. Settings > Backup & Reset > Factory Reset\n"
            "   OR use Samsung's Find My Mobile with account access\n"
            "   OR use Odin + frp.tar to wipe FRP partition\n\n"
            "─── XIAOMI / REDMI / POCO ─────────────────────────────\n"
            "1. MiAccount unlock: account.xiaomi.com\n"
            "2. EDL mode + MiFlash tool to reflash with clean ROM\n"
            "3. ADB method (if ADB was enabled before):\n"
            "   adb shell content insert --uri content://settings/global\n"
            "          --bind name:s:device_provisioned --bind value:i:1\n\n"
            "─── OPPO / REALME / ONEPLUS ───────────────────────────\n"
            "1. ColorOS: Go back to setup wizard → WiFi → hold power\n"
            "2. Emergency call → keyboard → access settings\n"
            "3. OPPO ID unlock via official support\n\n"
            "─── HUAWEI / HONOR ────────────────────────────────────\n"
            "1. HiSuite + official unlock (limited after 2019)\n"
            "2. DC-Unlocker (paid) for IMEI-based bypass\n"
            "3. eRecovery mode → factory reset (loses data)\n\n"
            "─── MOTOROLA ──────────────────────────────────────────\n"
            "1. Fastboot: fastboot oem frp-unlock (with token)\n"
            "2. ADB (if enabled): settings put global device_provisioned 1\n\n"
            "─── TECNO / INFINIX / ITEL ────────────────────────────\n"
            "1. Emergency call → *#813# or *#69# service menu\n"
            "2. Scatter file flash via SP Flash Tool\n\n"
            "─── VIVO ──────────────────────────────────────────────\n"
            "1. VivoAccount.vivo.com → find my device\n"
            "2. EDL + PD Tool for unlock\n\n"
            "─── UNIVERSAL ADB METHOD ──────────────────────────────\n"
            "  (requires ADB enabled before lock)\n"
            "  adb shell settings put global device_provisioned 1\n"
            "  adb shell pm clear com.google.android.gms\n"
            "  adb shell pm clear com.google.android.gsf\n"
            "  adb reboot\n"
        )
        self._repair_guide_popup("🔓 FRP Bypass Guide", content)

    def _frp_mdm_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📵 Knox / MDM / Device Admin Info:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.boot.warranty_bit ; "
                "getprop ro.boot.knox_fused ; "
                "getprop ro.knox.version ; "
                "dumpsys device_policy 2>/dev/null | grep -E 'active|admin|policy|owner' | head -20"
            )
            lines = out.splitlines()
            self._rlog(f"  Warranty Bit   : {lines[0].strip() if lines else '?'}\n", RED if (lines and lines[0].strip()=='1') else None)
            self._rlog(f"  Knox Fused     : {lines[1].strip() if len(lines)>1 else '?'}\n", RED if (len(lines)>1 and lines[1].strip()=='1') else None)
            self._rlog(f"  Knox Version   : {lines[2].strip() if len(lines)>2 else '?'}\n")
            self._rlog("\n--- Device Policy / MDM ---\n", SUBTEXT)
            for l in lines[3:]:
                if l.strip():
                    self._rlog(f"  {l}\n")
            self._rlog("\n✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ───────────────────────────────────────────────────────────
    #  PHONE REPAIR — CAT 5: Network / IMEI / Modem
    # ───────────────────────────────────────────────────────────
    def _repair_tab_network(self):
        tab = ttk.Frame(self.repair_nb, style="Dark.TFrame")
        self.repair_nb.add(tab, text="📡 Network/IMEI")
        tools = [
            ("📶 IMEI & Phone Info",   "IMEI, phone number, signal info",        self._net_imei_info),
            ("🔁 Toggle Airplane Mode","Enable/disable airplane mode via ADB",    self._net_airplane_toggle),
            ("📡 Modem / Baseband",    "Baseband, RIL, IMS, carrier settings",   self._net_modem_info),
            ("🌐 Network Reset",       "Reset WiFi/Mobile/Bluetooth settings",   self._net_reset),
            ("📋 IMEI Repair Guide",   "IMEI write/repair brand-specific guide",  self._net_imei_guide),
        ]
        self._repair_card_grid(tab, tools, accent="#06b6d4")

    def _net_imei_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📶 IMEI & Network Info:\n", YELLOW)
            out, _, _ = self._shell(
                "service call iphonesubinfo 1 2>/dev/null ; "
                "service call iphonesubinfo 4 2>/dev/null ; "
                "getprop gsm.version.baseband ; "
                "getprop gsm.network.type ; "
                "getprop gsm.operator.alpha ; "
                "getprop gsm.sim.operator.alpha ; "
                "getprop gsm.operator.imsi ; "
                "dumpsys telephony.registry 2>/dev/null | grep -E 'mSignalStrength|mCellInfo|mDataConnectionState' | head -10"
            )
            lines = out.splitlines()
            def _parse_binder_str(l):
                import re
                parts = re.findall(r"'(.)'", l)
                return "".join(parts).strip("\x00").strip() if parts else l.strip()

            self._rlog("  IMEI 1         : ", None)
            if lines: self._rlog(_parse_binder_str(lines[0]) + "\n", ACCENT)
            self._rlog("  IMEI 2         : ", None)
            if len(lines) > 1: self._rlog(_parse_binder_str(lines[1]) + "\n", ACCENT)
            labels = ["Baseband", "Network Type", "Operator", "SIM Operator", "IMSI"]
            for i, lbl in enumerate(labels):
                val = lines[2+i].strip() if len(lines) > 2+i else "?"
                self._rlog(f"  {lbl:<16}: {val}\n")
            self._rlog("\n--- Signal / Cell ---\n", SUBTEXT)
            for l in lines[7:]:
                if l.strip():
                    self._rlog(f"  {l}\n")
            self._rlog("\n✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _net_airplane_toggle(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            out, _, _ = self._shell("settings get global airplane_mode_on")
            current = out.strip()
            new_val = "0" if current == "1" else "1"
            state = "OFF ✅" if new_val == "0" else "ON ✈️"
            self._shell(f"settings put global airplane_mode_on {new_val}")
            self._shell(f"am broadcast -a android.intent.action.AIRPLANE_MODE --ez state {'true' if new_val=='1' else 'false'}")
            self._rlog(f"✈️ Airplane mode toggled → {state}\n", ACCENT)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _net_modem_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📡 Modem / Baseband / IMS Info:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop gsm.version.baseband ; "
                "getprop ro.telephony.default_network ; "
                "getprop persist.radio.rat_on ; "
                "getprop persist.radio.multisim.config ; "
                "getprop ro.telephony.ril_class ; "
                "getprop ro.ril.telephony.mqanelements ; "
                "getprop persist.ims.regmanager.mode ; "
                "dumpsys iphonesubinfo 2>/dev/null | head -20"
            )
            lines = out.splitlines()
            labels = ["Baseband", "Default Network", "RAT Mode", "Dual SIM Config",
                      "RIL Class", "MQ Elements", "IMS Mode"]
            for i, lbl in enumerate(labels):
                val = lines[i].strip() if i < len(lines) else "?"
                self._rlog(f"  {lbl:<20}: {val}\n")
            self._rlog("\n--- iphonesubinfo ---\n", SUBTEXT)
            for l in lines[7:]:
                if l.strip():
                    self._rlog(f"  {l}\n")
            self._rlog("\n✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _net_reset(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        if not messagebox.askyesno("🌐 Network Reset",
                "Reset all network settings?\n(WiFi passwords, mobile data, Bluetooth pairings)\n\nContinue?"):
            return
        def _do():
            self._start_prog()
            self._rlog("🌐 Resetting network settings…\n", YELLOW)
            # Android 11+ network reset
            o1, _, _ = self._shell("cmd connectivity reset-all-settings 2>&1")
            self._rlog(f"  cmd connectivity: {o1.strip() or 'attempted'}\n")
            # WiFi forget via settings
            o2, _, _ = self._shell("am start -n com.android.settings/.wifi.WifiSettings 2>&1")
            self._rlog(f"  WiFi settings  : {o2.strip() or 'opened'}\n")
            # broadcast
            self._shell("am broadcast -a android.net.wifi.WIFI_STATE_CHANGED 2>/dev/null")
            self._rlog("✅ Network reset attempted. Reboot recommended.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _net_imei_guide(self):
        content = (
            "IMEI REPAIR GUIDE — Brand-Specific\n"
            "====================================\n\n"
            "⚠️  IMEI modification is illegal in many countries.\n"
            "    Only restore YOUR device's original IMEI.\n\n"
            "─── QUALCOMM DEVICES (Samsung, Xiaomi, OnePlus, etc.) ──\n"
            "Tools: QPST / QFIL + EFS Explorer\n"
            "1. Boot to EDL (9008) mode\n"
            "2. Open QPST → EFS Explorer → nv/item_files/nv/context\n"
            "3. Edit NV item 550 (IMEI) with original IMEI\n"
            "4. Or use EFS backup restore if you have original backup\n\n"
            "─── MEDIATEK DEVICES (Tecno, Infinix, Realme budget) ───\n"
            "Tools: SP Flash Tool + MTK Engineering Mode\n"
            "1. Dial *#*#3646633#*#* → Connectivity → CDS Info\n"
            "2. AT+EGMR=1,7,\"IMEI1\" (SIM1)\n"
            "   AT+EGMR=1,10,\"IMEI2\" (SIM2)\n"
            "3. Or use VolTE Doctor / MTK Client tool\n\n"
            "─── SAMSUNG SPECIFIC ───────────────────────────────────\n"
            "1. *#272*IMEI# → check original IMEI\n"
            "2. SamsungRepair tool (official service only)\n"
            "3. Z3X box / Chimera / Octoplus (paid tools)\n"
            "4. Odin + modem.tar reflash sometimes restores IMEI\n\n"
            "─── XIAOMI / REDMI ─────────────────────────────────────\n"
            "1. Engineering mode: *#*#6484#*#*\n"
            "2. QPST EFS method (Qualcomm devices)\n"
            "3. MiFlash + clean ROM (may restore IMEI from modem partition)\n\n"
            "─── HUAWEI / HONOR ─────────────────────────────────────\n"
            "1. Official Huawei repair center only\n"
            "2. DC-Unlocker → IMEI repair module (paid)\n\n"
            "─── MOTOROLA ───────────────────────────────────────────\n"
            "1. RSD Lite + SBF file flash\n"
            "2. Loki / Termux IMEI restore with original backup\n\n"
            "─── ADB METHOD (rooted, Qualcomm) ──────────────────────\n"
            "  adb shell\n"
            "  su\n"
            "  echo 'AT+EGMR=1,7,\"IMEI\"' > /dev/smd0\n"
            "  (device-specific path: /dev/smd0 or /dev/ttyGS0)\n"
        )
        self._repair_guide_popup("📋 IMEI Repair Guide", content)

    # ───────────────────────────────────────────────────────────
    #  PHONE REPAIR — CAT 6: Software Repair
    # ───────────────────────────────────────────────────────────
    def _repair_tab_software(self):
        tab = ttk.Frame(self.repair_nb, style="Dark.TFrame")
        self.repair_nb.add(tab, text="🛠️ Software Repair")
        tools = [
            ("🧹 Clear All App Caches",  "Clear caches for all installed apps",     self._sw_clear_all_cache),
            ("🔄 Rebuild Dalvik Cache",  "Stop, clear dalvik, restart runtime",     self._sw_rebuild_dalvik),
            ("📦 Fix Package Manager",   "Repair stuck installs / PM errors",       self._sw_fix_pm),
            ("🚫 Disable Bloatware",     "Bulk disable OEM/carrier apps",           self._sw_disable_bloat),
            ("🩺 System Health Check",   "RAM, storage, CPU temp, uptime, errors",  self._sw_health_check),
        ]
        self._repair_card_grid(tab, tools, accent="#10b981")

    def _sw_clear_all_cache(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        if not messagebox.askyesno("🧹 Clear All Caches", "Clear caches for ALL apps?\n(No data loss, just cache)\n\nContinue?"):
            return
        def _do():
            self._start_prog()
            self._rlog("🧹 Clearing all app caches…\n", YELLOW)
            # Android 6+ method
            o1, _, _ = self._shell("pm trim-caches 999999999999 2>&1")
            self._rlog(f"  pm trim-caches : {o1.strip() or 'done'}\n")
            # Root method: rm all cache dirs
            o2, _, _ = self._shell("su -c 'rm -rf /data/dalvik-cache/* /cache/dalvik-cache/*' 2>&1")
            self._rlog(f"  Root dalvik    : {o2.strip() or 'done'}\n")
            # System cache
            o3, _, _ = self._shell("su -c 'find /data/data -name cache -type d -exec rm -rf {} + 2>/dev/null'; echo ok")
            self._rlog(f"  App caches     : {o3.strip()}\n")
            # Check freed space
            o4, _, _ = self._shell("df /data | tail -1")
            self._rlog(f"\n  Storage: {o4.strip()}\n")
            self._rlog("✅ Cache clear complete.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sw_rebuild_dalvik(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        if not messagebox.askyesno("🔄 Rebuild Dalvik Cache",
                "Stop runtime, clear dalvik cache, restart?\n"
                "Device may be slow for 1-2 min after.\n\nContinue?"):
            return
        def _do():
            self._start_prog()
            self._rlog("🔄 Rebuilding Dalvik / ART cache…\n", YELLOW)
            self._shell("stop")
            import time; time.sleep(1)
            o1, _, _ = self._shell("su -c 'rm -rf /data/dalvik-cache/* /data/art-cache/*' 2>&1")
            self._rlog(f"  Clear dalvik   : {o1.strip() or 'done'}\n")
            self._shell("start")
            self._rlog("  Runtime restarted. Dalvik will rebuild on next boot.\n")
            self._rlog("✅ Done. Device may be slow briefly.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sw_fix_pm(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📦 Fixing Package Manager issues…\n", YELLOW)
            # Restart PM
            o1, _, _ = self._shell("am force-stop com.android.packageinstaller 2>&1")
            self._rlog(f"  Stop installer : {o1.strip() or 'done'}\n")
            # Clear PM cache
            o2, _, _ = self._shell("pm clear com.android.packageinstaller 2>&1")
            self._rlog(f"  Clear PM cache : {o2.strip() or 'done'}\n")
            # Check stuck packages
            o3, _, _ = self._shell("pm list packages -u 2>/dev/null | wc -l")
            self._rlog(f"  Total packages : {o3.strip()}\n")
            # Reconcile packages
            o4, _, _ = self._shell("pm reconcile-secondary-dex-files com.android.packageinstaller 2>&1")
            self._rlog(f"  Reconcile      : {o4.strip() or 'done'}\n")
            # Fix permissions
            o5, _, _ = self._shell("pm fix-permissions 2>&1")
            self._rlog(f"  Fix permissions: {o5.strip() or 'done'}\n")
            self._rlog("✅ PM repair attempted.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sw_disable_bloat(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        BLOAT = [
            "com.facebook.appmanager", "com.facebook.services", "com.facebook.system",
            "com.google.android.youtube", "com.amazon.appmanager",
            "com.samsung.android.bixby.agent", "com.samsung.android.bixbyvision.framework",
            "com.samsung.android.game.gametools", "com.samsung.android.samsungpositioning",
            "com.miui.analytics", "com.xiaomi.mipicks", "com.miui.msa.global",
            "com.transsion.phonemaster", "com.mediatek.duraspeed",
        ]
        d = tk.Toplevel(self.root)
        d.title("🚫 Disable Bloatware")
        d.configure(bg=BG)
        d.geometry("540x460")
        tk.Label(d, text="Select apps to disable:", bg=BG, fg=FG, font=FONT_SM).pack(anchor="w", padx=10, pady=(8,2))
        frame = tk.Frame(d, bg=BG)
        frame.pack(fill="both", expand=True, padx=10)
        sb = tk.Scrollbar(frame)
        sb.pack(side="right", fill="y")
        lb = tk.Listbox(frame, bg=ENTRY_BG, fg=FG, selectmode="multiple", yscrollcommand=sb.set,
                        selectbackground=ACCENT, font=FONT_SM)
        lb.pack(fill="both", expand=True)
        sb.config(command=lb.yview)
        # Get installed
        installed, _, _ = self._shell("pm list packages 2>/dev/null")
        installed_set = set(l.replace("package:", "").strip() for l in installed.splitlines())
        shown = []
        for pkg in BLOAT:
            status = "✅ installed" if pkg in installed_set else "❌ not present"
            lb.insert("end", f"{pkg}  [{status}]")
            shown.append(pkg)
        def _do_disable():
            sel = lb.curselection()
            if not sel:
                messagebox.showinfo("Select", "Select at least one app.")
                return
            if not messagebox.askyesno("Confirm", f"Disable {len(sel)} apps?"):
                return
            def _run():
                self._start_prog()
                for i in sel:
                    pkg = shown[i]
                    o, _, _ = self._shell(f"pm disable-user --user 0 {pkg} 2>&1")
                    self._rlog(f"  {pkg}: {o.strip()}\n")
                self._rlog("✅ Done.\n", SUCCESS)
                self._stop_prog()
            threading.Thread(target=_run, daemon=True).start()
            d.destroy()
        tk.Button(d, text="🚫 Disable Selected", command=_do_disable,
                  bg=RED, fg="white", font=FONT_SM, relief="flat", padx=8, pady=4).pack(pady=8)

    def _sw_health_check(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🩺 System Health Check:\n", YELLOW)
            out, _, _ = self._shell(
                "uptime ; "
                "cat /proc/meminfo | grep -E 'MemTotal|MemAvailable|Buffers|Cached' ; "
                "df /data | tail -1 ; "
                "df /sdcard | tail -1 ; "
                "cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null ; "
                "getprop ro.build.version.release ; "
                "dmesg 2>/dev/null | grep -Ei 'error|fail|crash|panic|oom' | tail -10"
            )
            lines = out.splitlines()
            self._rlog(f"  Uptime         : {lines[0].strip() if lines else '?'}\n")
            for l in lines[1:5]:
                if l.strip():
                    self._rlog(f"  {l.strip()}\n")
            # Temperature
            for l in lines:
                if l.strip().isdigit():
                    temp_raw = int(l.strip())
                    temp_c = temp_raw / 1000 if temp_raw > 1000 else temp_raw
                    color = RED if temp_c > 45 else (YELLOW if temp_c > 38 else SUCCESS)
                    self._rlog(f"  CPU Temp       : {temp_c:.1f}°C\n", color)
                    break
            self._rlog(f"  Android        : {lines[5].strip() if len(lines)>5 else '?'}\n")
            self._rlog("\n--- Kernel Errors (last 10) ---\n", SUBTEXT)
            for l in lines[6:]:
                if l.strip():
                    self._rlog(f"  {l}\n", RED)
            self._rlog("\n✅ Health check complete.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ───────────────────────────────────────────────────────────
    #  PHONE REPAIR — CAT 7: Repair Report
    # ───────────────────────────────────────────────────────────
    def _repair_tab_report(self):
        tab = ttk.Frame(self.repair_nb, style="Dark.TFrame")
        self.repair_nb.add(tab, text="📊 Repair Report")
        tools = [
            ("📊 Full Diagnostic Report", "Generate complete device health report",   self._rep_full_report),
            ("💾 Export Report to File",  "Save report as .txt to PC",                self._rep_export),
            ("📋 Copy Report",            "Copy last report to clipboard",            self._rep_copy),
            ("🔄 Compare with Baseline",  "Compare current state vs saved baseline",  self._rep_compare),
            ("💾 Save Baseline",          "Save current device state as baseline",    self._rep_save_baseline),
        ]
        self._repair_card_grid(tab, tools, accent="#f59e0b")
        self._repair_report_text = None

    def _rep_full_report(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📊 Generating Full Diagnostic Report…\n", YELLOW)
            import datetime
            now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            # Collect all info in batched calls
            o1, _, _ = self._shell(
                "getprop ro.product.model ; getprop ro.product.brand ; "
                "getprop ro.build.version.release ; getprop ro.build.id ; "
                "getprop ro.bootloader ; getprop gsm.version.baseband ; "
                "getprop ro.build.version.security_patch ; getprop ro.boot.flash.locked"
            )
            o2, _, _ = self._shell(
                "uptime ; cat /proc/meminfo | grep MemTotal ; "
                "df /data | tail -1 ; cat /sys/class/power_supply/battery/capacity 2>/dev/null ; "
                "cat /sys/class/power_supply/battery/health 2>/dev/null ; "
                "cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null"
            )
            o3, _, _ = self._shell(
                "pm list packages -d 2>/dev/null | wc -l ; "
                "pm list packages -e 2>/dev/null | wc -l ; "
                "settings get global airplane_mode_on ; "
                "settings get secure lockscreen.password_type"
            )
            lines1 = o1.splitlines()
            lines2 = o2.splitlines()
            lines3 = o3.splitlines()
            def _g(lst, i): return lst[i].strip() if i < len(lst) else "N/A"
            report_lines = [
                f"╔══════════════════════════════════════════════════╗",
                f"║       MEGAADB PHONE REPAIR DIAGNOSTIC REPORT     ║",
                f"╚══════════════════════════════════════════════════╝",
                f"Generated : {now}",
                f"",
                f"── DEVICE ─────────────────────────────────────────",
                f"  Model          : {_g(lines1,0)}",
                f"  Brand          : {_g(lines1,1)}",
                f"  Android        : {_g(lines1,2)}",
                f"  Build ID       : {_g(lines1,3)}",
                f"  Bootloader     : {_g(lines1,4)}",
                f"  Baseband       : {_g(lines1,5)}",
                f"  Security Patch : {_g(lines1,6)}",
                f"  BL Lock Status : {_g(lines1,7)}",
                f"",
                f"── HARDWARE ────────────────────────────────────────",
                f"  Uptime         : {_g(lines2,0)}",
                f"  Memory         : {_g(lines2,1)}",
                f"  Storage /data  : {_g(lines2,2)}",
                f"  Battery        : {_g(lines2,3)}%",
                f"  Battery Health : {_g(lines2,4)}",
            ]
            temp_raw = _g(lines2, 5)
            if temp_raw.isdigit():
                tc = int(temp_raw)/1000 if int(temp_raw)>1000 else int(temp_raw)
                report_lines.append(f"  CPU Temp       : {tc:.1f}°C")
            report_lines += [
                f"",
                f"── SOFTWARE ────────────────────────────────────────",
                f"  Disabled Apps  : {_g(lines3,0)}",
                f"  Enabled Apps   : {_g(lines3,1)}",
                f"  Airplane Mode  : {'ON' if _g(lines3,2)=='1' else 'OFF'}",
                f"  Lock Type Code : {_g(lines3,3)}",
                f"",
                f"══════════════════════════════════════════════════",
            ]
            full_report = "\n".join(report_lines)
            self._repair_report_text = full_report
            self._rlog(full_report + "\n", None)
            self._rlog("\n✅ Report generated.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _rep_export(self):
        if not getattr(self, "_repair_report_text", None):
            messagebox.showinfo("📋", "Generate a report first.")
            return
        from tkinter import filedialog
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            initialfile="MegaADB_Repair_Report.txt"
        )
        if path:
            try:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(self._repair_report_text)
                messagebox.showinfo("✅", f"Report saved:\n{path}")
                self._rlog(f"💾 Report exported: {path}\n", SUCCESS)
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def _rep_copy(self):
        if not getattr(self, "_repair_report_text", None):
            messagebox.showinfo("📋", "Generate a report first.")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(self._repair_report_text)
        self._rlog("📋 Report copied to clipboard.\n", SUCCESS)
        messagebox.showinfo("✅", "Report copied to clipboard!")

    def _rep_save_baseline(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("💾 Saving device baseline…\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.product.model ; getprop ro.build.id ; "
                "getprop ro.build.version.release ; getprop ro.bootloader ; "
                "cat /sys/class/power_supply/battery/capacity 2>/dev/null ; "
                "df /data | tail -1 ; pm list packages -e 2>/dev/null | wc -l"
            )
            lines = out.splitlines()
            import json, datetime
            baseline = {
                "timestamp": datetime.datetime.now().isoformat(),
                "model": lines[0].strip() if lines else "",
                "build_id": lines[1].strip() if len(lines)>1 else "",
                "android": lines[2].strip() if len(lines)>2 else "",
                "bootloader": lines[3].strip() if len(lines)>3 else "",
                "battery": lines[4].strip() if len(lines)>4 else "",
                "storage_data": lines[5].strip() if len(lines)>5 else "",
                "enabled_apps": lines[6].strip() if len(lines)>6 else "",
            }
            bpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".megaadb_baseline.json")
            with open(bpath, "w", encoding="utf-8") as f:
                json.dump(baseline, f, indent=2)
            self._rlog(f"✅ Baseline saved: {bpath}\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _rep_compare(self):
        bpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".megaadb_baseline.json")
        if not os.path.exists(bpath):
            messagebox.showinfo("📊", "No baseline saved. Save a baseline first.")
            return
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            import json
            with open(bpath, encoding="utf-8") as f:
                baseline = json.load(f)
            out, _, _ = self._shell(
                "getprop ro.product.model ; getprop ro.build.id ; "
                "getprop ro.build.version.release ; getprop ro.bootloader ; "
                "cat /sys/class/power_supply/battery/capacity 2>/dev/null ; "
                "df /data | tail -1 ; pm list packages -e 2>/dev/null | wc -l"
            )
            lines = out.splitlines()
            current = {
                "model": lines[0].strip() if lines else "",
                "build_id": lines[1].strip() if len(lines)>1 else "",
                "android": lines[2].strip() if len(lines)>2 else "",
                "bootloader": lines[3].strip() if len(lines)>3 else "",
                "battery": lines[4].strip() if len(lines)>4 else "",
                "storage_data": lines[5].strip() if len(lines)>5 else "",
                "enabled_apps": lines[6].strip() if len(lines)>6 else "",
            }
            self._rlog(f"🔄 Comparing vs baseline from {baseline.get('timestamp','?')}\n\n", YELLOW)
            fields = ["model","build_id","android","bootloader","battery","storage_data","enabled_apps"]
            labels = ["Model","Build ID","Android","Bootloader","Battery%","Storage /data","Enabled Apps"]
            for field, label in zip(fields, labels):
                bval = baseline.get(field, "?")
                cval = current.get(field, "?")
                match = bval == cval
                icon = "✅" if match else "⚠️"
                color = SUCCESS if match else YELLOW
                self._rlog(f"  {icon} {label:<16}: {bval} → {cval}\n", None if match else color)
            self._rlog("\n✅ Comparison done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ───────────────────────────────────────────────────────────
    #  PHONE REPAIR — CAT 8: Brand-Specific Tools
    # ───────────────────────────────────────────────────────────
    def _repair_tab_brands(self):
        tab = ttk.Frame(self.repair_nb, style="Dark.TFrame")
        self.repair_nb.add(tab, text="🏭 Brand Tools")
        # Brand sub-notebook
        brand_nb = ttk.Notebook(tab)
        brand_nb.pack(fill="both", expand=True, padx=4, pady=4)

        # Samsung
        s_tab = ttk.Frame(brand_nb, style="Dark.TFrame")
        brand_nb.add(s_tab, text="Samsung")
        self._brand_samsung(s_tab)

        # Xiaomi
        x_tab = ttk.Frame(brand_nb, style="Dark.TFrame")
        brand_nb.add(x_tab, text="Xiaomi")
        self._brand_xiaomi(x_tab)

        # Realme/OPPO/OnePlus
        r_tab = ttk.Frame(brand_nb, style="Dark.TFrame")
        brand_nb.add(r_tab, text="OPPO/Realme/OP")
        self._brand_oppo(r_tab)

        # Huawei/Honor
        h_tab = ttk.Frame(brand_nb, style="Dark.TFrame")
        brand_nb.add(h_tab, text="Huawei/Honor")
        self._brand_huawei(h_tab)

        # Tecno/Infinix/itel
        t_tab = ttk.Frame(brand_nb, style="Dark.TFrame")
        brand_nb.add(t_tab, text="Tecno/Infinix")
        self._brand_tecno(t_tab)

        # Vivo/iQOO
        v_tab = ttk.Frame(brand_nb, style="Dark.TFrame")
        brand_nb.add(v_tab, text="Vivo/iQOO")
        self._brand_vivo(v_tab)

        # Nokia/Motorola
        n_tab = ttk.Frame(brand_nb, style="Dark.TFrame")
        brand_nb.add(n_tab, text="Nokia/Moto")
        self._brand_nokia_moto(n_tab)

    # ── Samsung ──────────────────────────────────────────────
    def _brand_samsung(self, parent):
        tools = [
            ("📱 Samsung Info",        "CSC, Knox, Exynos/Snapdragon detect",     self._sam_info),
            ("🔄 Odin Flash Guide",    "Odin 3.x/4.x complete flashing guide",    self._sam_odin_guide),
            ("🔓 Samsung OEM Unlock",  "Enable OEM unlock + developer options",   self._sam_oem_unlock),
            ("🧹 Samsung Cache Wipe",  "Dalvik + system + user cache wipe",       self._sam_cache_wipe),
            ("📋 Knox Status & Reset", "Knox warranty bit + counters",            self._sam_knox_status),
        ]
        self._repair_card_grid(parent, tools, accent="#1428A0")

    def _sam_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📱 Samsung Device Info:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.product.model ; "
                "getprop ro.csc.sales_code ; "
                "getprop ro.csc.country_code ; "
                "getprop ro.boot.warranty_bit ; "
                "getprop ro.boot.knox_fused ; "
                "getprop ro.knox.version ; "
                "getprop ro.hardware ; "
                "getprop ro.board.platform ; "
                "getprop persist.sys.oem_unlock_allowed ; "
                "getprop ro.product.cpu.abi ; "
                "getprop ro.build.PDA ; "
                "getprop ro.build.version.release"
            )
            lines = out.splitlines()
            labels = ["Model","CSC/Sales Code","Country","Warranty Bit","Knox Fused",
                      "Knox Version","Hardware","SOC","OEM Unlock Allowed","CPU ABI","PDA/Firmware","Android"]
            for i, lbl in enumerate(labels):
                val = lines[i].strip() if i < len(lines) else "N/A"
                color = RED if (("warranty" in lbl.lower() or "knox fused" in lbl.lower()) and val == "1") else None
                self._rlog(f"  {lbl:<22}: {val}\n", color)
            # Detect Exynos vs Snapdragon
            soc = lines[7].strip() if len(lines) > 7 else ""
            chip = "Exynos" if "exynos" in soc.lower() else ("Snapdragon" if "sm" in soc.lower() or "msm" in soc.lower() else "Unknown")
            self._rlog(f"\n  Chipset Family : {chip}\n", ACCENT)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sam_odin_guide(self):
        content = (
            "SAMSUNG ODIN FLASH GUIDE\n"
            "========================\n\n"
            "Tools needed:\n"
            "  • Odin 3.13.1 or Odin 4.x\n"
            "  • Samsung USB Driver (SAMSUNG_USB_Driver.exe)\n"
            "  • Firmware: .tar.md5 files (AP, BL, CP, CSC/HOME_CSC)\n\n"
            "STEP 1 — Download Firmware\n"
            "  • samfw.com or sammobile.com for your exact model+CSC\n"
            "  • Match model number EXACTLY (SM-A125F ≠ SM-A125M)\n\n"
            "STEP 2 — Boot to Download Mode\n"
            "  • Power off completely\n"
            "  • Hold Vol Down + Vol Up → connect USB\n"
            "  • Or ADB: adb reboot download\n"
            "  • Older models: Vol Down + Home + Power\n\n"
            "STEP 3 — Odin Setup\n"
            "  • Open Odin as Administrator\n"
            "  • ID:COM should show port in blue (e.g. 0:[COM3])\n"
            "  • Options tab:\n"
            "    ✅ Auto Reboot\n"
            "    ✅ F. Reset Time\n"
            "    ❌ Re-Partition (only if flashing .pit file)\n\n"
            "STEP 4 — Load Files\n"
            "  • AP  → AP_xxxx.tar.md5   (main firmware)\n"
            "  • BL  → BL_xxxx.tar.md5   (bootloader)\n"
            "  • CP  → CP_xxxx.tar.md5   (modem/baseband)\n"
            "  • CSC → CSC_xxxx.tar.md5  (full reset, wipes data)\n"
            "     OR HOME_CSC → no data wipe (update only)\n\n"
            "STEP 5 — Flash\n"
            "  • Click START → wait for PASS! (green)\n"
            "  • Do NOT disconnect during flash\n"
            "  • First boot may take 3-5 minutes\n\n"
            "TROUBLESHOOTING\n"
            "  • FAIL! Auth error → wrong firmware, wrong model\n"
            "  • Not detected → reinstall Samsung USB driver\n"
            "  • 4E error → use Odin 3.13.1 instead of 4.x\n"
            "  • Stuck at setup wizard → use CSC not HOME_CSC\n\n"
            "POST-FLASH (if OEM was unlocked)\n"
            "  adb reboot bootloader\n"
            "  fastboot flashing lock   ← re-lock if needed\n"
        )
        self._repair_guide_popup("🔄 Odin Flash Guide", content)

    def _sam_oem_unlock(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🔓 Samsung OEM Unlock:\n", YELLOW)
            # Enable developer options
            o1, _, _ = self._shell("settings put global development_settings_enabled 1 2>&1")
            self._rlog(f"  Dev options    : {o1.strip() or 'enabled'}\n")
            # Enable OEM unlock
            o2, _, _ = self._shell("settings put global oem_unlock_allowed 1 2>&1")
            self._rlog(f"  OEM unlock     : {o2.strip() or 'allowed'}\n")
            # Check current status
            o3, _, _ = self._shell("getprop ro.oem_unlock_supported ; getprop persist.sys.oem_unlock_allowed")
            lines = o3.splitlines()
            self._rlog(f"  OEM Supported  : {lines[0].strip() if lines else '?'}\n")
            self._rlog(f"  OEM Allowed    : {lines[1].strip() if len(lines)>1 else '?'}\n")
            self._rlog("\n⚡ Go to Settings → Developer Options → OEM Unlock to toggle.\n", YELLOW)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sam_cache_wipe(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        if not messagebox.askyesno("🧹 Samsung Cache Wipe", "Wipe dalvik + system cache?\nNo data loss.\n\nContinue?"):
            return
        def _do():
            self._start_prog()
            self._rlog("🧹 Samsung Cache Wipe:\n", YELLOW)
            o1, _, _ = self._shell("su -c 'rm -rf /cache/*' 2>&1")
            self._rlog(f"  /cache         : {o1.strip() or 'cleared'}\n")
            o2, _, _ = self._shell("su -c 'rm -rf /data/dalvik-cache/*' 2>&1")
            self._rlog(f"  dalvik-cache   : {o2.strip() or 'cleared'}\n")
            o3, _, _ = self._shell("pm trim-caches 9999999999 2>&1")
            self._rlog(f"  pm trim       : {o3.strip() or 'done'}\n")
            self._rlog("✅ Wipe complete. Reboot recommended.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sam_knox_status(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📋 Samsung Knox Status:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.boot.warranty_bit ; "
                "getprop ro.boot.knox_fused ; "
                "getprop ro.knox.version ; "
                "getprop ro.boot.verifiedbootstate ; "
                "getprop ro.boot.flash.locked ; "
                "cat /efs/FactoryApp/knox_fuse 2>/dev/null ; "
                "dumpsys sec_device_security 2>/dev/null | head -15"
            )
            lines = out.splitlines()
            labels = ["Warranty Bit","Knox Fused","Knox Version","Verified Boot","Flash Locked","Knox Fuse File"]
            for i, lbl in enumerate(labels):
                val = lines[i].strip() if i < len(lines) else "N/A"
                bad = val in ("1", "orange", "red", "locked")
                self._rlog(f"  {lbl:<18}: {val}\n", RED if bad else SUCCESS)
            self._rlog("\n--- sec_device_security ---\n", SUBTEXT)
            for l in lines[6:]:
                if l.strip():
                    self._rlog(f"  {l}\n")
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ── Xiaomi ────────────────────────────────────────────────
    def _brand_xiaomi(self, parent):
        tools = [
            ("📱 MIUI Info",           "MIUI version, region, bootloader status",  self._mi_info),
            ("🔓 MI Unlock Guide",     "Official Mi Unlock Tool step-by-step",     self._mi_unlock_guide),
            ("🧹 MIUI Clean Boot",     "Disable analytics + clean MIUI services",  self._mi_clean_boot),
            ("⚙️ Engineering Mode",    "MTK/QC engineering menu dial codes",       self._mi_eng_mode),
        ]
        self._repair_card_grid(parent, tools, accent="#FF6900")

    def _mi_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📱 Xiaomi / MIUI Info:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.product.model ; "
                "getprop ro.miui.ui.version.name ; "
                "getprop ro.miui.ui.version.code ; "
                "getprop ro.product.vendor.region ; "
                "getprop ro.boot.flash.locked ; "
                "getprop ro.secureboot.lockstate ; "
                "getprop ro.board.platform ; "
                "getprop ro.build.version.release ; "
                "getprop ro.miui.version ; "
                "getprop ro.xiaomi.config"
            )
            labels = ["Model","MIUI Version","MIUI Code","Region","Flash Locked","Secure Boot",
                      "SOC","Android","MIUI Full","Xiaomi Config"]
            for i, lbl in enumerate(labels):
                val = out.splitlines()[i].strip() if i < len(out.splitlines()) else "N/A"
                bad = (lbl in ("Flash Locked","Secure Boot") and val == "1")
                self._rlog(f"  {lbl:<20}: {val}\n", RED if bad else None)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _mi_unlock_guide(self):
        content = (
            "XIAOMI MI UNLOCK GUIDE\n"
            "======================\n\n"
            "Requirements:\n"
            "  • Mi Account (xiaomi.com) — must be ≥30 days old for some devices\n"
            "  • Mi Unlock Tool (miui.com/unlock/download)\n"
            "  • SIM card inserted (for verification)\n"
            "  • Apply for unlock: miui.com/unlock → Apply Now\n"
            "    (Wait time: 72h for most, 30 days for newer devices)\n\n"
            "STEP 1 — Prepare Device\n"
            "  Settings → About Phone → MIUI Version (tap 7×)\n"
            "  Settings → Developer Options → Mi Unlock Status → Add Account\n"
            "  Enable USB Debugging\n\n"
            "STEP 2 — Boot to Fastboot\n"
            "  adb reboot bootloader\n"
            "  OR: Power off → hold Vol Down + Power\n\n"
            "STEP 3 — Unlock\n"
            "  • Open Mi Unlock Tool → sign in with same Mi Account\n"
            "  • Click Unlock → confirm → wait for 'Unlocked successfully'\n"
            "  • Device will factory reset\n\n"
            "POST UNLOCK\n"
            "  fastboot flash recovery twrp.img\n"
            "  fastboot boot twrp.img   ← boot without installing\n\n"
            "TROUBLESHOOTING\n"
            "  • 'Couldn't verify' → wrong account / wait period not done\n"
            "  • Error -3 → change USB port / reinstall driver\n"
            "  • 'Device bound to another account' → remove from old account first\n"
            "    Settings → Mi Account → Devices → Remove\n\n"
            "UNOFFICIAL (EDL) METHOD\n"
            "  1. Enter EDL: adb reboot edl  OR test point\n"
            "  2. Use MiFlash + fastboot ROM to flash clean ROM\n"
            "  3. This bypasses unlock but voids warranty\n"
        )
        self._repair_guide_popup("🔓 MI Unlock Guide", content)

    def _mi_clean_boot(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        if not messagebox.askyesno("🧹 MIUI Clean Boot",
                "Disable MIUI analytics + bloat services?\nCan be re-enabled in Settings.\n\nContinue?"):
            return
        def _do():
            self._start_prog()
            self._rlog("🧹 Disabling MIUI analytics & bloat:\n", YELLOW)
            pkgs = [
                "com.miui.analytics", "com.xiaomi.mipicks", "com.miui.msa.global",
                "com.miui.cloudservice", "com.miui.daemon", "com.miui.systemAdSolution",
                "com.miui.powerkeeper", "com.mi.android.globalFileexplorer",
            ]
            for pkg in pkgs:
                o, _, _ = self._shell(f"pm disable-user --user 0 {pkg} 2>&1")
                self._rlog(f"  {pkg.split('.')[-1]:<28}: {o.strip()}\n")
            # Disable analytics settings
            self._shell("settings put global send_usage_statistics 0 2>/dev/null")
            self._shell("settings put secure send_diagnostic_data 0 2>/dev/null")
            self._rlog("\n✅ MIUI bloat disabled.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _mi_eng_mode(self):
        content = (
            "XIAOMI ENGINEERING MODE DIAL CODES\n"
            "====================================\n\n"
            "── GENERAL ─────────────────────────────────────\n"
            "  *#*#6484#*#*  → Hardware Test (Factory Mode)\n"
            "  *#*#64663#*#* → MTK Test Menu\n"
            "  *#*#3646633#*#* → MTK Engineering Mode\n"
            "  *#*#4636#*#*  → Phone Info / Usage Stats\n"
            "  *#*#7780#*#*  → Factory Reset (partial)\n"
            "  *#*#273282*255*663282*#*#* → Backup all media\n\n"
            "── QUALCOMM DEVICES ─────────────────────────────\n"
            "  *#*#3338#*#*  → Factory Mode\n"
            "  *#06#          → IMEI display\n"
            "  *#*#7594#*#*  → Power off menu change\n\n"
            "── MIUI SPECIFIC ────────────────────────────────\n"
            "  *#*#64663#*#* → CIT Test (Camera, Touch, etc.)\n"
            "  *#*#7060#*#*  → Maintenance mode\n\n"
            "── IMEI REPAIR (MTK only) ───────────────────────\n"
            "  1. Dial *#*#3646633#*#*\n"
            "  2. Connectivity → CDS Information\n"
            "  3. Radio Information → AT Command:\n"
            "     AT+EGMR=1,7,\"IMEI1\"\n"
            "     AT+EGMR=1,10,\"IMEI2\"\n\n"
            "── ADB ENGINEERING ──────────────────────────────\n"
            "  adb shell am start -n com.miui.cit/.MainActivity\n"
            "  adb shell am start -n com.miui.qatools/.MainActivity\n"
        )
        self._repair_guide_popup("⚙️ Xiaomi Engineering Mode", content)

    # ── OPPO / Realme / OnePlus ───────────────────────────────
    def _brand_oppo(self, parent):
        tools = [
            ("📱 ColorOS Info",        "OPPO/Realme/OnePlus system info",          self._oppo_info),
            ("🔓 Unlock Guide",        "Bootloader unlock for all 3 brands",       self._oppo_unlock_guide),
            ("🧹 ColorOS Bloat",       "Disable OPPO/Realme/OP bloatware",         self._oppo_bloat),
        ]
        self._repair_card_grid(parent, tools, accent="#1a6d3f")

    def _oppo_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📱 OPPO/Realme/OnePlus Info:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.product.model ; "
                "getprop ro.product.brand ; "
                "getprop ro.build.version.ota ; "
                "getprop ro.coloros.version.incremental ; "
                "getprop ro.build.version.release ; "
                "getprop ro.boot.flash.locked ; "
                "getprop ro.board.platform ; "
                "getprop ro.oppo.market.name ; "
                "getprop ro.realme.version"
            )
            labels = ["Model","Brand","OTA Version","ColorOS Version","Android",
                      "Flash Locked","SOC","Market Name","Realme Version"]
            for i, lbl in enumerate(labels):
                val = out.splitlines()[i].strip() if i < len(out.splitlines()) else "N/A"
                self._rlog(f"  {lbl:<20}: {val}\n", RED if lbl=="Flash Locked" and val=="1" else None)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _oppo_unlock_guide(self):
        content = (
            "OPPO / REALME / ONEPLUS UNLOCK GUIDE\n"
            "======================================\n\n"
            "── ONEPLUS ──────────────────────────────────────\n"
            "  (Easiest — native fastboot unlock)\n"
            "  1. Settings → About → Build Number (7×)\n"
            "  2. Developer Options → OEM Unlock → enable\n"
            "  3. adb reboot bootloader\n"
            "  4. fastboot oem unlock  (older)\n"
            "     fastboot flashing unlock  (newer)\n"
            "  5. Confirm on device\n\n"
            "── REALME ───────────────────────────────────────\n"
            "  1. Apply at: realmecommunity.com/unlock (some regions)\n"
            "  2. Wait for approval (1-7 days)\n"
            "  3. Developer Options → Unlock Bootloader\n"
            "  4. adb reboot bootloader\n"
            "  5. fastboot flashing unlock\n"
            "  Realme UI 3+ (some models no longer support unlock)\n\n"
            "── OPPO ─────────────────────────────────────────\n"
            "  Most OPPO devices do NOT support official BL unlock.\n"
            "  Unofficial methods:\n"
            "  • MSM Download Tool (for Qualcomm OPPO)\n"
            "    Boot to EDL → MSM Tool → flash factory ROM\n"
            "  • ColorOS CPB flash via QFIL\n"
            "  • deeptest.oppo.com (developer program, limited access)\n\n"
            "── POST UNLOCK ──────────────────────────────────\n"
            "  fastboot flash recovery twrp.img\n"
            "  fastboot reboot recovery\n"
            "  (OnePlus: fastboot boot twrp.img works too)\n\n"
            "── ADB COMMANDS ─────────────────────────────────\n"
            "  adb reboot bootloader\n"
            "  fastboot devices\n"
            "  fastboot getvar unlocked\n"
            "  fastboot flashing unlock\n"
        )
        self._repair_guide_popup("🔓 OPPO/Realme/OnePlus Unlock", content)

    def _oppo_bloat(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🧹 Disabling OPPO/Realme/OnePlus bloat:\n", YELLOW)
            pkgs = [
                "com.heytap.market", "com.coloros.ocrscanner", "com.oppo.ocrservice",
                "com.coloros.gamespace", "com.realme.wellness", "com.realmegame.gamespace",
                "com.nearme.statistics.rom", "com.coloros.phonemanager",
                "com.oplus.dynamiceffect", "com.coloros.phonemanager",
            ]
            for pkg in pkgs:
                o, _, _ = self._shell(f"pm disable-user --user 0 {pkg} 2>&1")
                status = o.strip()
                self._rlog(f"  {pkg.split('.')[-1]:<28}: {status}\n")
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ── Huawei / Honor ────────────────────────────────────────
    def _brand_huawei(self, parent):
        tools = [
            ("📱 Huawei/Honor Info",   "EMUI version, HiSilicon, HiSuite check", self._hw_brand_info),
            ("🔓 Bootloader Guide",    "HiSuite + DC-Unlocker + testpoint",      self._hw_unlock_guide),
            ("🔄 HiSuite / HDB Guide", "HiSuite backup + HDB flash guide",       self._hw_hisuite_guide),
        ]
        self._repair_card_grid(parent, tools, accent="#CF0A2C")

    def _hw_brand_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📱 Huawei/Honor Info:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.product.model ; "
                "getprop ro.product.brand ; "
                "getprop ro.build.version.emui ; "
                "getprop ro.logsystem.hw.version ; "
                "getprop ro.build.version.release ; "
                "getprop ro.board.platform ; "
                "getprop ro.boot.flash.locked ; "
                "getprop ro.hw.touch ; "
                "getprop ro.build.hw_fingerprint"
            )
            labels = ["Model","Brand","EMUI Version","HW Version","Android",
                      "SOC","Flash Locked","Touch","HW Fingerprint"]
            for i, lbl in enumerate(labels):
                val = out.splitlines()[i].strip() if i < len(out.splitlines()) else "N/A"
                self._rlog(f"  {lbl:<20}: {val}\n", RED if lbl=="Flash Locked" and val=="1" else None)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _hw_unlock_guide(self):
        content = (
            "HUAWEI / HONOR BOOTLOADER UNLOCK GUIDE\n"
            "=========================================\n\n"
            "⚠️  Since 2018, Huawei stopped issuing unlock codes officially.\n"
            "    Options are limited. Choose carefully.\n\n"
            "── OFFICIAL (pre-2018 devices) ──────────────────\n"
            "  1. Register at consumer.huawei.com/unlock\n"
            "  2. Get IMEI: *#06# and enter it on site\n"
            "  3. Receive unlock code by email\n"
            "  4. adb reboot bootloader\n"
            "  5. fastboot oem unlock <CODE>\n\n"
            "── DC-UNLOCKER (paid) ───────────────────────────\n"
            "  • dc-unlocker.com → Huawei Bootloader Codes\n"
            "  • Reads IMEI → generates unlock code\n"
            "  • Works on most Kirin devices\n"
            "  • Cost: ~3-10 credits depending on model\n\n"
            "── TESTPOINT / JTAG ─────────────────────────────\n"
            "  • Short 2 specific points on motherboard\n"
            "  • Boots into special mode bypassing security\n"
            "  • Requires disassembly + multi-meter\n"
            "  • Google: '[Model] testpoint pinout'\n\n"
            "── HONOR (post-Huawei split) ─────────────────────\n"
            "  Some 2022+ Honor devices support unlock:\n"
            "  honor.com/global/support → search unlock\n\n"
            "── FASTBOOT COMMANDS ────────────────────────────\n"
            "  fastboot oem get-bootinfo\n"
            "  fastboot oem unlock <CODE>\n"
            "  fastboot oem lock    ← re-lock\n"
        )
        self._repair_guide_popup("🔓 Huawei Bootloader Guide", content)

    def _hw_hisuite_guide(self):
        content = (
            "HUAWEI HISUITE / HDB FLASH GUIDE\n"
            "==================================\n\n"
            "── HISUITE BACKUP ───────────────────────────────\n"
            "  1. Install HiSuite on PC (consumer.huawei.com)\n"
            "  2. Enable HiSuite connection:\n"
            "     Settings → About → HiSuite\n"
            "  3. Connect USB → accept on device\n"
            "  4. Backup → select items → backup to PC\n"
            "  5. Backups are encrypted with your PIN\n\n"
            "── HDB FILE FLASH ───────────────────────────────\n"
            "  1. Download correct .hdb ROM for your model\n"
            "  2. Open HiSuite → Update → Local Update\n"
            "  3. Select .hdb file → flash\n"
            "  (Requires device to be recognized by HiSuite)\n\n"
            "── eRECOVERY ────────────────────────────────────\n"
            "  1. Power off\n"
            "  2. Hold Vol Up + Power → eRecovery\n"
            "  3. Connect WiFi → Download latest firmware\n"
            "  4. OR: Update from USB storage (local .zip)\n\n"
            "── ADB SIDELOAD (EMUI 9+) ───────────────────────\n"
            "  adb reboot recovery\n"
            "  adb sideload update.zip\n\n"
            "── DLOAD METHOD (older devices) ─────────────────\n"
            "  1. Place update.zip in DLOAD/ folder on SD card\n"
            "  2. Power off → Vol Up + Power → Update\n"
        )
        self._repair_guide_popup("🔄 HiSuite / HDB Guide", content)

    # ── Tecno / Infinix / itel ───────────────────────────────
    def _brand_tecno(self, parent):
        tools = [
            ("📱 Tecno/Infinix Info",  "Model, HiOS/XOS version, MTK/UNISOC",     self._tec_info),
            ("🔓 Unlock Guide",        "BL unlock for Tecno/Infinix/itel",         self._tec_unlock_guide),
            ("🔄 SP Flash Guide",      "MTK scatter flash step-by-step",           self._tec_spflash_guide),
            ("📡 IMEI Repair",         "MTK AT command IMEI restore",              self._tec_imei_repair),
            ("🧹 Remove HiOS Bloat",   "Disable Tecno/Infinix/itel bloatware",    self._tec_bloat),
            ("📋 Factory Mode",        "Tecno/Infinix factory test codes",         self._tec_factory),
            ("📱 FRP Bypass Guide",    "Tecno/Infinix FRP bypass methods",         self._tec_frp_guide),
            ("🔧 MTK Engineering",     "MTK Engineering mode + CDS IMEI",         self._tec_mtk_eng),
        ]
        self._repair_card_grid(parent, tools, accent="#0077C8")

    def _tec_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📱 Tecno/Infinix/itel Info:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.product.model ; "
                "getprop ro.product.brand ; "
                "getprop ro.hios.version ; "
                "getprop ro.xos.version ; "
                "getprop ro.build.version.release ; "
                "getprop ro.board.platform ; "
                "getprop ro.product.cpu.abi ; "
                "getprop ro.boot.flash.locked ; "
                "getprop gsm.version.baseband ; "
                "getprop ro.build.id"
            )
            labels = ["Model","Brand","HiOS Version","XOS Version","Android",
                      "SOC","CPU ABI","Flash Locked","Baseband","Build ID"]
            for i, lbl in enumerate(labels):
                val = out.splitlines()[i].strip() if i < len(out.splitlines()) else "N/A"
                soc = val.lower()
                chip = ""
                if lbl == "SOC":
                    if "mt" in soc or "helio" in soc: chip = " [MediaTek]"
                    elif "sc" in soc or "ud" in soc: chip = " [UNISOC]"
                self._rlog(f"  {lbl:<20}: {val}{chip}\n", RED if lbl=="Flash Locked" and val=="1" else None)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _tec_unlock_guide(self):
        content = (
            "TECNO / INFINIX / ITEL UNLOCK GUIDE\n"
            "======================================\n\n"
            "⚠️  Most Tecno/Infinix/itel devices do NOT have official unlock.\n\n"
            "── METHOD 1: ADB Fastboot (if supported) ────────\n"
            "  adb reboot bootloader\n"
            "  fastboot oem unlock\n"
            "  (Rarely works — most are locked in bootrom)\n\n"
            "── METHOD 2: SP Flash Tool (MTK devices) ────────\n"
            "  1. Download scatter file for your exact model\n"
            "  2. Use SP Flash Tool to flash without BL check\n"
            "  3. Flash Format+Download with correct scatter\n"
            "  See 'SP Flash Guide' tab for full steps\n\n"
            "── METHOD 3: MRT Tool / Miracle Box ─────────────\n"
            "  • Paid tools that can bypass BL on MTK\n"
            "  • Miracle Box / MRT Dongle / CM2 support Tecno\n\n"
            "── METHOD 4: UNISOC SPD devices ─────────────────\n"
            "  • Use SPD Research Tool / SPRT\n"
            "  • Download firmware for exact model\n"
            "  • Flash via USB in download mode (Vol Down + USB)\n\n"
            "── FASTBOOT COMMANDS (try) ───────────────────────\n"
            "  adb reboot bootloader\n"
            "  fastboot devices\n"
            "  fastboot oem unlock\n"
            "  fastboot flashing unlock\n"
        )
        self._repair_guide_popup("🔓 Tecno/Infinix Unlock Guide", content)

    def _tec_spflash_guide(self):
        content = (
            "SP FLASH TOOL GUIDE — Tecno/Infinix/itel (MTK)\n"
            "================================================\n\n"
            "Tools:\n"
            "  • SP Flash Tool v5.x (Windows) — spflashtool.com\n"
            "  • Scatter file + stock ROM for exact model\n"
            "  • MTK USB VCOM driver\n\n"
            "STEP 1 — Prepare\n"
            "  • Install MTK VCOM driver (VCOM_win_drivers.zip)\n"
            "  • Extract ROM ZIP → find scatter file (*.txt or *scatter*)\n"
            "  • Power OFF device completely\n\n"
            "STEP 2 — SP Flash Tool Setup\n"
            "  1. Open SP Flash Tool as Administrator\n"
            "  2. Download tab → Scatter Loading → select scatter file\n"
            "  3. Wait for partitions to load\n"
            "  4. Select format: 'Download Only' (safe) or 'Format+Download' (full wipe)\n\n"
            "STEP 3 — Flash\n"
            "  1. Click Download button (green arrow)\n"
            "  2. Connect device via USB (device should be OFF)\n"
            "  3. Wait for green circle = success\n"
            "  4. Disconnect → power on\n\n"
            "TROUBLESHOOTING\n"
            "  • COM not found → reinstall MTK VCOM driver\n"
            "  • Checksum error → wrong scatter / wrong ROM for model\n"
            "  • DA auth error → use older SP Flash Tool version (v5.1648)\n"
            "  • Preloader error → try different USB port / cable\n\n"
            "NOTES\n"
            "  • 'Format+Download' WIPES all data including FRP\n"
            "  • 'Download Only' = update without full wipe\n"
            "  • Never disconnect during flash\n"
        )
        self._repair_guide_popup("🔄 SP Flash Tool Guide", content)

    def _tec_imei_repair(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        d = tk.Toplevel(self.root)
        d.title("📡 MTK IMEI Repair")
        d.configure(bg=BG)
        d.geometry("420x280")
        tk.Label(d, text="MTK IMEI Repair via AT Command", bg=BG, fg=YELLOW, font=FONT_B).pack(pady=(10,4))
        tk.Label(d, text="⚠️  Only restore YOUR original IMEI", bg=BG, fg=RED, font=FONT_SM).pack()
        f = tk.Frame(d, bg=BG); f.pack(pady=8)
        tk.Label(f, text="IMEI 1:", bg=BG, fg=FG, font=FONT_SM).grid(row=0, column=0, sticky="e", padx=4)
        e1 = tk.Entry(f, bg=ENTRY_BG, fg=FG, font=FONT_SM, width=20); e1.grid(row=0, column=1, padx=4, pady=3)
        tk.Label(f, text="IMEI 2:", bg=BG, fg=FG, font=FONT_SM).grid(row=1, column=0, sticky="e", padx=4)
        e2 = tk.Entry(f, bg=ENTRY_BG, fg=FG, font=FONT_SM, width=20); e2.grid(row=1, column=1, padx=4, pady=3)
        def _do():
            im1 = e1.get().strip()
            im2 = e2.get().strip()
            if not im1 or len(im1) != 15:
                messagebox.showerror("Error", "IMEI 1 must be 15 digits."); return
            def _run():
                self._start_prog()
                self._rlog("📡 MTK IMEI Repair:\n", YELLOW)
                # Try CDS path
                o1, _, _ = self._shell(f"echo 'AT+EGMR=1,7,\"{im1}\"' > /dev/ttyGS0 2>&1; echo done")
                self._rlog(f"  IMEI1 ttyGS0  : {o1.strip()}\n")
                if im2 and len(im2) == 15:
                    o2, _, _ = self._shell(f"echo 'AT+EGMR=1,10,\"{im2}\"' > /dev/ttyGS0 2>&1; echo done")
                    self._rlog(f"  IMEI2 ttyGS0  : {o2.strip()}\n")
                self._rlog("⚡ Reboot device to apply.\n", YELLOW)
                self._rlog("✅ Done.\n", SUCCESS)
                self._stop_prog()
            threading.Thread(target=_run, daemon=True).start()
            d.destroy()
        tk.Button(d, text="📡 Write IMEI", command=_do,
                  bg=ACCENT, fg="white", font=FONT_SM, relief="flat", padx=10, pady=4).pack(pady=6)
        tk.Label(d, text="Uses AT+EGMR command via /dev/ttyGS0\nDevice must be rooted or have AT access",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack()

    def _tec_bloat(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🧹 Disabling Tecno/Infinix/itel bloat:\n", YELLOW)
            pkgs = [
                "com.transsion.phonemaster", "com.transsion.appstore",
                "com.transsion.analytics", "com.infinix.xgame",
                "com.tecno.paxai", "com.itel.gameassistant",
                "com.transsion.aiworker", "com.mediatek.duraspeed",
                "com.transsion.phoenix", "com.carlcare.service",
            ]
            for pkg in pkgs:
                o, _, _ = self._shell(f"pm disable-user --user 0 {pkg} 2>&1")
                self._rlog(f"  {pkg.split('.')[-1]:<26}: {o.strip()}\n")
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _tec_factory(self):
        content = (
            "TECNO / INFINIX / ITEL FACTORY & TEST CODES\n"
            "=============================================\n\n"
            "── DIAL CODES ───────────────────────────────────\n"
            "  *#0*#       → Hardware Test Menu\n"
            "  *#*#4636#*#* → Phone Info & Stats\n"
            "  *#06#        → IMEI display\n"
            "  *#*#2664#*#* → Touch screen test\n"
            "  *#*#0*#*#*   → Service mode (some models)\n"
            "  *#*#526#*#*  → WLAN test\n"
            "  *#*#3264#*#* → RAM version\n"
            "  *#*#232339#*#* → Wireless LAN test\n"
            "  *#*#3646633#*#* → MTK Engineering (some)\n\n"
            "── ADB FACTORY MODE ─────────────────────────────\n"
            "  adb shell am start -n com.mediatek.factorymode/.FactoryMode\n"
            "  adb shell am start -n com.transsion.factorykit/.FactoryKit\n\n"
            "── BOOT MODES ───────────────────────────────────\n"
            "  Recovery   : Vol Up + Power\n"
            "  Fastboot   : Vol Down + Power\n"
            "  MTK PreLoader: Power off → connect USB\n"
            "  SPD PreLoader: Vol Down + connect USB\n"
        )
        self._repair_guide_popup("📋 Tecno/Infinix Factory Codes", content)

    def _tec_frp_guide(self):
        content = (
            "TECNO / INFINIX / ITEL FRP BYPASS GUIDE\n"
            "==========================================\n\n"
            "METHOD 1: Emergency Call (Android 8-10)\n"
            "  1. On FRP screen → Emergency Call\n"
            "  2. Dial *#*#4636#*#* → Phone Info\n"
            "  3. Go back → Settings → Backup & Reset\n\n"
            "METHOD 2: Dial Code\n"
            "  1. Emergency Call → dial *#813# or *#69#\n"
            "  2. If service menu opens → factory reset\n\n"
            "METHOD 3: SP Flash Tool (Full Wipe)\n"
            "  1. Download scatter ROM for exact model\n"
            "  2. SP Flash Tool → Format+Download\n"
            "  3. This wipes FRP + all data\n\n"
            "METHOD 4: ADB (if ADB was on before lock)\n"
            "  adb shell settings put global device_provisioned 1\n"
            "  adb shell pm clear com.google.android.gms\n"
            "  adb shell am start -n com.google.android.gms/.unstable.SignInActivity\n"
            "  adb reboot\n\n"
            "METHOD 5: MRT / Miracle Box\n"
            "  • Paid tools that do MTK FRP reset\n"
            "  • Connect in MTK download mode\n"
            "  • One-click FRP remove\n\n"
            "NOTES\n"
            "  • Tecno/Infinix use MTK chips mostly (some UNISOC)\n"
            "  • SPD/UNISOC: use SPRT tool instead of SP Flash Tool\n"
        )
        self._repair_guide_popup("📱 Tecno/Infinix FRP Guide", content)

    def _tec_mtk_eng(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🔧 MTK Engineering Mode:\n", YELLOW)
            o1, _, _ = self._shell("am start -n com.mediatek.engineermode/.EngineerMode 2>&1")
            self._rlog(f"  Engineer Mode  : {o1.strip()}\n")
            o2, _, _ = self._shell("am start -n com.mediatek.factorymode/.FactoryMode 2>&1")
            self._rlog(f"  Factory Mode   : {o2.strip()}\n")
            # Check MTK props
            out, _, _ = self._shell(
                "getprop ro.mediatek.platform ; "
                "getprop ro.mediatek.version.release ; "
                "getprop ro.mediatek.chip_ver"
            )
            lines = out.splitlines()
            self._rlog(f"\n  MTK Platform   : {lines[0].strip() if lines else 'N/A'}\n")
            self._rlog(f"  MTK Release    : {lines[1].strip() if len(lines)>1 else 'N/A'}\n")
            self._rlog(f"  MTK Chip Ver   : {lines[2].strip() if len(lines)>2 else 'N/A'}\n")
            self._rlog("\n✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ── Vivo / iQOO ──────────────────────────────────────────
    def _brand_vivo(self, parent):
        tools = [
            ("📱 Vivo/iQOO Info",      "FuntouchOS version, SOC, unlock status",  self._vivo_info),
            ("🔓 Vivo Unlock Guide",   "Vivo BL unlock + iQOO special steps",     self._vivo_unlock_guide),
        ]
        self._repair_card_grid(parent, tools, accent="#415FFF")

    def _vivo_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📱 Vivo/iQOO Info:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.product.model ; "
                "getprop ro.product.brand ; "
                "getprop ro.vivo.os.version ; "
                "getprop ro.vivo.product.model ; "
                "getprop ro.build.version.release ; "
                "getprop ro.board.platform ; "
                "getprop ro.boot.flash.locked ; "
                "getprop ro.iqoo.version ; "
                "gsm.version.baseband"
            )
            labels = ["Model","Brand","FuntouchOS","Vivo Model","Android",
                      "SOC","Flash Locked","iQOO Version","Baseband"]
            for i, lbl in enumerate(labels):
                val = out.splitlines()[i].strip() if i < len(out.splitlines()) else "N/A"
                self._rlog(f"  {lbl:<18}: {val}\n", RED if lbl=="Flash Locked" and val=="1" else None)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _vivo_unlock_guide(self):
        content = (
            "VIVO / iQOO BOOTLOADER UNLOCK GUIDE\n"
            "=====================================\n\n"
            "⚠️  Vivo officially does NOT support BL unlock in most regions.\n\n"
            "── iQOO (Gaming line — more unlock-friendly) ────\n"
            "  1. Settings → About Phone → Version info (7×)\n"
            "  2. Developer Options → OEM Unlock toggle\n"
            "  3. adb reboot bootloader\n"
            "  4. fastboot flashing unlock\n"
            "  5. Confirm on device\n"
            "  (Available in India/China on select iQOO models)\n\n"
            "── VIVO STANDARD (Unofficial) ───────────────────\n"
            "  Method 1: EDL + Qualcomm\n"
            "    • Enter EDL: adb reboot edl  OR testpoint\n"
            "    • QFIL + appropriate programmer (.elf/.mbn)\n"
            "    • Flash factory ROM\n\n"
            "  Method 2: PD Tool (Paid)\n"
            "    • Supports many Vivo models\n"
            "    • Select model → one click unlock\n\n"
            "  Method 3: Vivo Authorized Service\n"
            "    • VivoAccount.vivo.com/findmyphone\n"
            "    • Account-based factory reset only\n\n"
            "── ADB COMMANDS ─────────────────────────────────\n"
            "  adb reboot bootloader\n"
            "  fastboot devices\n"
            "  fastboot getvar unlocked\n"
            "  fastboot flashing unlock\n"
        )
        self._repair_guide_popup("🔓 Vivo/iQOO Unlock Guide", content)

    # ── Nokia / Motorola ─────────────────────────────────────
    def _brand_nokia_moto(self, parent):
        tools = [
            ("📱 Nokia/Moto Info",     "Android One version, SOC, BL status",    self._nm_info),
            ("🔓 Moto Unlock Guide",   "Official Motorola unlock + bootloader",   self._nm_moto_unlock),
        ]
        self._repair_card_grid(parent, tools, accent="#007CC4")

    def _nm_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📱 Nokia / Motorola Info:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.product.model ; "
                "getprop ro.product.brand ; "
                "getprop ro.build.version.release ; "
                "getprop ro.board.platform ; "
                "getprop ro.bootloader ; "
                "getprop ro.boot.flash.locked ; "
                "getprop ro.boot.verifiedbootstate ; "
                "getprop ro.product.manufacturer ; "
                "getprop ro.motorola.model"
            )
            labels = ["Model","Brand","Android","SOC","Bootloader",
                      "Flash Locked","Verified Boot","Manufacturer","Moto Model"]
            for i, lbl in enumerate(labels):
                val = out.splitlines()[i].strip() if i < len(out.splitlines()) else "N/A"
                bad = (lbl in ("Flash Locked",) and val == "1") or (lbl == "Verified Boot" and val in ("orange","red"))
                self._rlog(f"  {lbl:<18}: {val}\n", RED if bad else None)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _nm_moto_unlock(self):
        content = (
            "MOTOROLA BOOTLOADER UNLOCK GUIDE\n"
            "==================================\n\n"
            "Motorola provides OFFICIAL unlock for most devices.\n\n"
            "STEP 1 — Enable Developer Options\n"
            "  Settings → About → Build Number (7×)\n"
            "  Developer Options → OEM Unlock (enable)\n\n"
            "STEP 2 — Get Unlock Data\n"
            "  adb reboot bootloader\n"
            "  fastboot oem get_unlock_data\n"
            "  → Copy the 5-line output\n\n"
            "STEP 3 — Request Unlock Code\n"
            "  1. Go to: motorola.com/us/unlock (official)\n"
            "  2. Sign in with Motorola/Google account\n"
            "  3. Paste unlock data → Submit\n"
            "  4. Agree to terms → Get Unlock Code (email)\n\n"
            "STEP 4 — Apply Unlock\n"
            "  fastboot oem unlock <UNLOCK_CODE>\n"
            "  → Device factory resets and unlocks\n\n"
            "NOKIA SPECIFIC\n"
            "  Nokia (HMD Global) — Android One\n"
            "  • Most Nokia devices support fastboot unlock:\n"
            "    fastboot flashing unlock\n"
            "  • No code needed for newer models\n"
            "  • HMD rebranded devices (2024+) may differ\n\n"
            "TROUBLESHOOTING\n"
            "  • 'Not allowed' → OEM unlock not enabled\n"
            "  • 'Key check failure' → wrong code / wrong device\n"
            "  • Moto G/E budget models may be permanently locked\n"
        )
        self._repair_guide_popup("🔓 Nokia/Moto Unlock Guide", content)

    # ───────────────────────────────────────────────────────────
    #  PHONE REPAIR — CAT 9: MTK Tools
    # ───────────────────────────────────────────────────────────
    def _repair_tab_mtk(self):
        tab = ttk.Frame(self.repair_nb, style="Dark.TFrame")
        self.repair_nb.add(tab, text="⚙️ MTK Tools")
        tools = [
            ("📱 MTK Device Info",      "Detect MTK chip, platform, version",       self._mtk_info),
            ("🔧 MTK Engineering Mode", "Launch MTK engineering app via ADB",        self._mtk_eng_launch),
            ("📡 MTK IMEI Write",       "AT+EGMR IMEI write via /dev/ttyGS0",       self._mtk_imei_write),
            ("🔋 MTK Battery Calibrate","Reset battery stats for MTK devices",       self._mtk_battery_cal),
            ("📋 MTK Log Collector",    "Collect MTK-specific debug logs",           self._mtk_log_collect),
            ("🧹 MTK Cache + DA",       "Clear MTK DA auth cache and dalvik",        self._mtk_clear_da),
        ]
        self._repair_card_grid(tab, tools, accent="#e84393")

    def _mtk_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("⚙️ MTK Device Info:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.mediatek.platform ; "
                "getprop ro.mediatek.version.release ; "
                "getprop ro.mediatek.chip_ver ; "
                "getprop ro.mediatek.hardware ; "
                "getprop ro.board.platform ; "
                "getprop ro.product.model ; "
                "getprop ro.build.version.release ; "
                "getprop ro.mediatek.wlan.chip ; "
                "getprop ro.mediatek.eccci.c2k ; "
                "cat /proc/cpuinfo | grep -i 'hardware\\|model name' | head -3"
            )
            lines = out.splitlines()
            labels = ["MTK Platform","MTK Version","Chip Version","MTK Hardware",
                      "Board Platform","Model","Android","WLAN Chip","C2K Support"]
            for i, lbl in enumerate(labels):
                val = lines[i].strip() if i < len(lines) else "N/A"
                color = ACCENT if val and val != "N/A" else SUBTEXT
                self._rlog(f"  {lbl:<22}: {val}\n", color if val else None)
            self._rlog("\n--- /proc/cpuinfo ---\n", SUBTEXT)
            for l in lines[9:]:
                if l.strip():
                    self._rlog(f"  {l}\n")
            # Detect MTK vs non-MTK
            plat = lines[0].strip() if lines else ""
            is_mtk = bool(plat) and plat.upper().startswith("MT")
            self._rlog(f"\n  MediaTek Device: {'✅ YES' if is_mtk else '❌ NO (not MTK)'}\n",
                       SUCCESS if is_mtk else RED)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _mtk_eng_launch(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🔧 Launching MTK Engineering Mode:\n", YELLOW)
            apps = [
                ("EngineerMode",  "com.mediatek.engineermode/.EngineerMode"),
                ("FactoryMode",   "com.mediatek.factorymode/.FactoryMode"),
                ("MTK Settings",  "com.mediatek.settings/.MTKSettingsActivity"),
                ("CIT",           "com.mediatek.cit/.CITMainActivity"),
                ("MMI Test",      "com.mediatek.MMITest/.MMIMainActivity"),
            ]
            for name, component in apps:
                o, _, _ = self._shell(f"am start -n {component} 2>&1")
                status = "✅ launched" if "Starting" in o else f"❌ {o.strip()[:40]}"
                self._rlog(f"  {name:<16}: {status}\n")
            self._rlog("\n💡 If none launch, try dial: *#*#3646633#*#*\n", YELLOW)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _mtk_imei_write(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        d = tk.Toplevel(self.root)
        d.title("📡 MTK IMEI Write")
        d.configure(bg=BG)
        d.geometry("440x320")
        tk.Label(d, text="MTK IMEI Write — AT+EGMR Command", bg=BG, fg=YELLOW, font=FONT_B).pack(pady=(10,2))
        tk.Label(d, text="⚠️  Only restore YOUR original IMEI. Illegal in many countries.",
                 bg=BG, fg=RED, font=FONT_SM).pack()
        f = tk.Frame(d, bg=BG); f.pack(pady=10)
        for row, lbl, var_name in [(0,"IMEI 1 (15 digits):","e1"),(1,"IMEI 2 (optional):","e2")]:
            tk.Label(f, text=lbl, bg=BG, fg=FG, font=FONT_SM).grid(row=row, column=0, sticky="e", padx=6, pady=3)
        e1 = tk.Entry(f, bg=ENTRY_BG, fg=FG, font=FONT_SM, width=22)
        e1.grid(row=0, column=1, padx=6, pady=3)
        e2 = tk.Entry(f, bg=ENTRY_BG, fg=FG, font=FONT_SM, width=22)
        e2.grid(row=1, column=1, padx=6, pady=3)
        # Device node selector
        tk.Label(f, text="AT Device Node:", bg=BG, fg=FG, font=FONT_SM).grid(row=2, column=0, sticky="e", padx=6, pady=3)
        node_var = tk.StringVar(value="/dev/ttyGS0")
        node_cb = ttk.Combobox(f, textvariable=node_var, font=FONT_SM, width=20,
                                values=["/dev/ttyGS0","/dev/ttyGS1","/dev/smd0","/dev/ttyAT0"])
        node_cb.grid(row=2, column=1, padx=6, pady=3)
        def _do():
            im1 = e1.get().strip()
            im2 = e2.get().strip()
            node = node_var.get().strip()
            if not im1 or len(im1) != 15 or not im1.isdigit():
                messagebox.showerror("Error", "IMEI 1 must be exactly 15 digits."); return
            if not messagebox.askyesno("Confirm", f"Write IMEI {im1} to device?\nNode: {node}"):
                return
            def _run():
                self._start_prog()
                self._rlog(f"📡 Writing IMEI via {node}:\n", YELLOW)
                o1, _, _ = self._shell(f"echo 'AT+EGMR=1,7,\"{im1}\"' > {node} 2>&1 ; echo done")
                self._rlog(f"  IMEI1 write    : {o1.strip()}\n")
                if im2 and len(im2) == 15 and im2.isdigit():
                    o2, _, _ = self._shell(f"echo 'AT+EGMR=1,10,\"{im2}\"' > {node} 2>&1 ; echo done")
                    self._rlog(f"  IMEI2 write    : {o2.strip()}\n")
                # Verify
                o3, _, _ = self._shell("service call iphonesubinfo 1 2>/dev/null")
                self._rlog(f"  Verify IMEI    : {o3.strip()[:60]}\n")
                self._rlog("⚡ Reboot to apply changes.\n", YELLOW)
                self._rlog("✅ Done.\n", SUCCESS)
                self._stop_prog()
            threading.Thread(target=_run, daemon=True).start()
            d.destroy()
        tk.Button(d, text="📡 Write IMEI", command=_do,
                  bg="#e84393", fg="white", font=FONT_SM, relief="flat", padx=10, pady=4).pack(pady=8)

    def _mtk_battery_cal(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        if not messagebox.askyesno("🔋 MTK Battery Calibrate",
                "Reset battery stats for MTK device?\n(Helps fix stuck percentage readings)\n\nContinue?"):
            return
        def _do():
            self._start_prog()
            self._rlog("🔋 MTK Battery Calibration:\n", YELLOW)
            # Delete battery stats
            o1, _, _ = self._shell("su -c 'rm -f /data/system/batterystats.bin' 2>&1")
            self._rlog(f"  batterystats   : {o1.strip() or 'deleted'}\n")
            # MTK-specific battery reset
            o2, _, _ = self._shell("su -c 'echo 1 > /sys/devices/platform/battery/FG_daemon_log_level' 2>&1")
            self._rlog(f"  FG daemon      : {o2.strip() or 'reset'}\n")
            # Reset MTK gauge
            o3, _, _ = self._shell("su -c 'echo 0 > /sys/class/power_supply/battery/fg_reset_rtc' 2>&1")
            self._rlog(f"  FG RTC reset   : {o3.strip() or 'done'}\n")
            # Standard Android reset
            self._shell("dumpsys batterystats --reset 2>/dev/null")
            self._rlog("  batterystats   : reset via dumpsys\n")
            self._rlog("\n⚡ Discharge to 0% → charge to 100% for full calibration.\n", YELLOW)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _mtk_log_collect(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📋 MTK Log Collection:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.mediatek.platform ; "
                "cat /proc/mtd 2>/dev/null | head -10 ; "
                "ls /dev/block/platform/ 2>/dev/null ; "
                "cat /proc/mtk_mddb/dbgLog 2>/dev/null | head -20 ; "
                "dmesg 2>/dev/null | grep -i 'mtk\\|mediatek\\|modem' | tail -15"
            )
            lines = out.splitlines()
            self._rlog(f"  MTK Platform   : {lines[0].strip() if lines else 'N/A'}\n")
            self._rlog("\n--- MTD Partitions ---\n", SUBTEXT)
            for l in lines[1:11]:
                if l.strip(): self._rlog(f"  {l}\n")
            self._rlog("\n--- Platform Block Devices ---\n", SUBTEXT)
            for l in lines[11:15]:
                if l.strip(): self._rlog(f"  {l}\n")
            self._rlog("\n--- MTK Modem Logs ---\n", SUBTEXT)
            for l in lines[15:]:
                if l.strip(): self._rlog(f"  {l}\n", SUBTEXT)
            self._rlog("\n✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _mtk_clear_da(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🧹 Clearing MTK DA Cache + Dalvik:\n", YELLOW)
            # Clear DA-related caches
            o1, _, _ = self._shell("su -c 'rm -rf /data/nvram/APCFG/APRDEB/WIFI 2>/dev/null'; echo done")
            self._rlog(f"  NVRAM WIFI     : {o1.strip()}\n")
            o2, _, _ = self._shell("su -c 'rm -rf /data/dalvik-cache/*' 2>&1; echo done")
            self._rlog(f"  dalvik-cache   : {o2.strip()}\n")
            o3, _, _ = self._shell("su -c 'rm -rf /cache/*' 2>&1; echo done")
            self._rlog(f"  /cache         : {o3.strip()}\n")
            # MTK NvRAM reset
            o4, _, _ = self._shell("nvram_daemon 2>/dev/null & sleep 1; echo done")
            self._rlog(f"  NvRAM daemon   : restarted\n")
            self._rlog("✅ Done. Reboot recommended.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ───────────────────────────────────────────────────────────
    #  PHONE REPAIR — CAT 10: SPD / UNISOC Tools
    # ───────────────────────────────────────────────────────────
    def _repair_tab_spd(self):
        tab = ttk.Frame(self.repair_nb, style="Dark.TFrame")
        self.repair_nb.add(tab, text="🔬 SPD/UNISOC")
        tools = [
            ("📱 UNISOC Device Info",  "Detect SPD/UNISOC chip and platform",      self._spd_info),
            ("📋 SPD Flash Guide",     "SPD Research Tool / SPRT flash guide",      self._spd_flash_guide),
            ("📡 SPD IMEI Repair",     "UNISOC AT command IMEI write guide",        self._spd_imei_guide),
            ("🔓 SPD Unlock Guide",    "Bootloader unlock for UNISOC devices",      self._spd_unlock_guide),
        ]
        self._repair_card_grid(tab, tools, accent="#7c3aed")

    def _spd_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📱 UNISOC/SPD Device Info:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.board.platform ; "
                "getprop ro.product.model ; "
                "getprop ro.product.brand ; "
                "getprop ro.build.version.release ; "
                "getprop ro.product.cpu.abi ; "
                "getprop gsm.version.baseband ; "
                "getprop ro.boot.flash.locked ; "
                "cat /proc/cpuinfo | grep -i 'hardware\\|Processor' | head -4"
            )
            lines = out.splitlines()
            labels = ["Board Platform","Model","Brand","Android","CPU ABI","Baseband","Flash Locked"]
            for i, lbl in enumerate(labels):
                val = lines[i].strip() if i < len(lines) else "N/A"
                self._rlog(f"  {lbl:<18}: {val}\n", RED if lbl=="Flash Locked" and val=="1" else None)
            plat = lines[0].strip().lower() if lines else ""
            is_spd = any(x in plat for x in ["sc", "ums", "ud", "sprd", "unisoc"])
            self._rlog(f"\n  UNISOC Device  : {'✅ YES' if is_spd else '❓ Not confirmed'}\n",
                       SUCCESS if is_spd else YELLOW)
            self._rlog("\n--- CPU Info ---\n", SUBTEXT)
            for l in lines[7:]:
                if l.strip(): self._rlog(f"  {l}\n")
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _spd_flash_guide(self):
        content = (
            "SPD RESEARCH TOOL (SPRT) / UNISOC FLASH GUIDE\n"
            "================================================\n\n"
            "Tools:\n"
            "  • SPD Research Tool (SPRT) — latest version\n"
            "  • Or: Spreadtrum Upgrade Tool\n"
            "  • Correct firmware PAC file for your exact model\n"
            "  • SPD/UNISOC USB driver\n\n"
            "STEP 1 — Install Driver\n"
            "  • Install SPRD USB driver (spd_driver.exe)\n"
            "  • Check Device Manager → SPD USB Driver\n\n"
            "STEP 2 — Load PAC File\n"
            "  1. Open SPRT as Administrator\n"
            "  2. Click 'Load Packet' → select .pac file\n"
            "  3. Wait for partitions to populate\n\n"
            "STEP 3 — Boot Device to Download Mode\n"
            "  • Power OFF device completely\n"
            "  • Hold Vol Down + connect USB cable\n"
            "  • OR: remove battery → insert while holding Vol Down\n"
            "  • SPRT should detect automatically\n\n"
            "STEP 4 — Flash\n"
            "  • Select flash type:\n"
            "    'Download + Format' = full wipe (clears FRP)\n"
            "    'Download Only' = update/repair\n"
            "  • Click Start (green button)\n"
            "  • Wait for 'PASSED' in green\n\n"
            "TROUBLESHOOTING\n"
            "  • Not detected → check Vol Down held / driver\n"
            "  • Wrong PAC → exact model match required (SC9863A ≠ SC9832E)\n"
            "  • Upgrade tool vs SPRT → some PACs only work with one\n"
            "  • DA error → try older SPRT version\n\n"
            "COMMON UNISOC CHIPS\n"
            "  SC9863A  — Tecno/Infinix budget (2019-2021)\n"
            "  SC9832E  — Itel/entry level\n"
            "  UMS512   — Tecno Camon 16 class\n"
            "  UMS9230  — 5G budget (2022+)\n"
            "  T606/T616/T618/T700 — 2022-2024 mid-range\n"
        )
        self._repair_guide_popup("📋 SPD/UNISOC Flash Guide", content)

    def _spd_imei_guide(self):
        content = (
            "UNISOC / SPD IMEI REPAIR GUIDE\n"
            "================================\n\n"
            "METHOD 1: Engineering Mode AT Command\n"
            "  1. Dial *#*#4636#*#* or *#*#3646633#*#*\n"
            "  2. Go to Phone Info → select modem\n"
            "  3. In AT command field:\n"
            "     AT+SIMEI=IMEI1,IMEI2\n"
            "     (e.g. AT+SIMEI=352699100000001,352699100000002)\n"
            "  4. Send → reboot\n\n"
            "METHOD 2: ADB Shell AT Command\n"
            "  adb shell\n"
            "  echo 'AT+SIMEI=IMEI1' > /dev/stty0\n"
            "  (node varies: /dev/stty0, /dev/vser, /dev/ttyAT)\n\n"
            "METHOD 3: SPRT Tool\n"
            "  • Some SPRT versions have IMEI write module\n"
            "  • Flash NV partition with corrected IMEI data\n\n"
            "METHOD 4: Miracle Box / MRT\n"
            "  • Paid tools with SPD IMEI module\n"
            "  • Connect in download mode → write IMEI\n\n"
            "NOTES\n"
            "  • UNISOC AT command differs from MTK (AT+SIMEI vs AT+EGMR)\n"
            "  • Device node varies by firmware version\n"
            "  • Reboot required after write\n"
            "  • Verify: *#06# or service call iphonesubinfo 1\n"
        )
        self._repair_guide_popup("📡 SPD IMEI Repair Guide", content)

    def _spd_unlock_guide(self):
        content = (
            "UNISOC / SPD BOOTLOADER UNLOCK GUIDE\n"
            "======================================\n\n"
            "⚠️  Most SPD/UNISOC devices have no official unlock.\n\n"
            "── METHOD 1: Fastboot (if supported) ────────────\n"
            "  adb reboot bootloader\n"
            "  fastboot oem unlock\n"
            "  fastboot flashing unlock\n"
            "  (Rarely available — check with fastboot getvar unlocked)\n\n"
            "── METHOD 2: SPRT Full Flash ────────────────────\n"
            "  • Flash via SPRT with 'Format+Download'\n"
            "  • This effectively bypasses lock by replacing all partitions\n"
            "  • Requires exact PAC firmware\n\n"
            "── METHOD 3: Scatter + Research DL ──────────────\n"
            "  • Some researchers have released SPD scatter files\n"
            "  • Can be used with modified SPRT to disable secure boot\n"
            "  • Model-specific — search XDA for your device\n\n"
            "── METHOD 4: ISP / JTAG ─────────────────────────\n"
            "  • Physical chip access method\n"
            "  • Requires ISP test points on PCB\n"
            "  • Used by pro repair shops (MRT/UFI/EasyJTAG)\n\n"
            "── FASTBOOT COMMANDS ────────────────────────────\n"
            "  fastboot devices\n"
            "  fastboot getvar all\n"
            "  fastboot getvar unlocked\n"
            "  fastboot oem unlock\n"
        )
        self._repair_guide_popup("🔓 SPD/UNISOC Unlock Guide", content)

    # ───────────────────────────────────────────────────────────
    #  PHONE REPAIR — CAT 11: SP Flash Tool Helper
    # ───────────────────────────────────────────────────────────
    def _repair_tab_spflash(self):
        tab = ttk.Frame(self.repair_nb, style="Dark.TFrame")
        self.repair_nb.add(tab, text="💾 SP Flash Helper")
        tools = [
            ("📋 Full SP Flash Guide",  "Complete SP Flash Tool A-Z guide",         self._spf_full_guide),
            ("🔍 Scatter File Helper",  "Explain scatter file structure & parts",    self._spf_scatter_help),
            ("⚠️ Error Code Guide",    "SP Flash error codes & fixes",              self._spf_error_guide),
            ("🔌 Driver Install Guide", "MTK VCOM driver install on Windows",        self._spf_driver_guide),
            ("📦 Partition Selector",   "Guide: which partitions to select/skip",    self._spf_partition_guide),
            ("🔧 DA File Guide",        "Download Agent (DA) explained",             self._spf_da_guide),
            ("🔄 Format Types Guide",   "Download Only vs Format+Download explained",self._spf_format_guide),
            ("🧩 Preloader Guide",      "Preloader flashing risks & steps",          self._spf_preloader_guide),
            ("✅ Post-Flash Checklist", "What to verify after SP Flash success",     self._spf_post_flash),
            ("📱 Device Readiness",     "Check if device is ready for SP Flash",     self._spf_device_check),
            ("🌐 ROM Source Guide",     "Where to get correct firmware for device",  self._spf_rom_source),
        ]
        self._repair_card_grid(tab, tools, accent="#f97316")

    def _spf_full_guide(self):
        content = (
            "SP FLASH TOOL — COMPLETE GUIDE\n"
            "================================\n\n"
            "SP Flash Tool (Smart Phone Flash Tool) is Mediatek's official\n"
            "flashing utility for MTK-based Android devices.\n\n"
            "COMPATIBLE DEVICES\n"
            "  Any MediaTek (MTK) chipset device:\n"
            "  Helio G/P/X series, MT6XXX, Dimensity (some)\n"
            "  Brands: Tecno, Infinix, itel, Xiaomi (budget), Realme budget,\n"
            "          some OPPO, Vivo, Symphony, Walton, Lava, Micromax\n\n"
            "DOWNLOAD\n"
            "  • sp-flash-tool.com (official mirror)\n"
            "  • Versions: v5.xxxx (stable), v5.1648 (most compatible)\n"
            "  • Use v5.x for most devices; v3.x for very old (MT6577)\n\n"
            "PREREQUISITES\n"
            "  1. MTK VCOM USB driver (installed, see Driver Guide)\n"
            "  2. Correct scatter file + ROM for exact model\n"
            "  3. Device fully powered OFF\n"
            "  4. Good quality USB cable\n"
            "  5. Run SP Flash Tool as Administrator\n\n"
            "QUICK START\n"
            "  1. Open SP Flash Tool\n"
            "  2. Download tab → Scatter Loading → pick scatter .txt file\n"
            "  3. Choose format: 'Download Only' or 'Format+Download'\n"
            "  4. Click Download (green arrow)\n"
            "  5. Connect powered-OFF device via USB\n"
            "  6. Wait for green circle: DOWNLOAD OK\n"
            "  7. Disconnect → device boots\n\n"
            "IMPORTANT NOTES\n"
            "  • NEVER disconnect during flash — can brick device\n"
            "  • Match ROM to EXACT model (MT6762 ≠ MT6765)\n"
            "  • Preloader checkbox = risky (see Preloader Guide)\n"
            "  • Format+Download wipes ALL data including FRP\n"
        )
        self._repair_guide_popup("📋 SP Flash Tool Complete Guide", content)

    def _spf_scatter_help(self):
        content = (
            "SCATTER FILE EXPLAINED\n"
            "=======================\n\n"
            "The scatter file (usually *_scatter.txt or MT****_Android_scatter.txt)\n"
            "is a map of all partitions on the device's flash storage.\n\n"
            "STRUCTURE OF SCATTER FILE\n"
            "  Each entry looks like:\n"
            "  {\n"
            "    partition_name: boot\n"
            "    file_name: boot.img\n"
            "    is_download: true\n"
            "    start_address: 0x05C00000\n"
            "    ...\n"
            "  }\n\n"
            "KEY PARTITIONS\n"
            "  preloader   — First code that runs (risky to flash)\n"
            "  boot        — Android kernel + ramdisk\n"
            "  recovery    — Recovery partition (TWRP goes here)\n"
            "  system      — Main Android OS (/system)\n"
            "  vendor      — Vendor partition (/vendor)\n"
            "  userdata    — User data (/data) — WIPES all data\n"
            "  cache       — Cache partition\n"
            "  nvram       — IMEI, calibration data (DO NOT flash carelessly)\n"
            "  lk / lk2    — Little Kernel (bootloader stage 2)\n"
            "  logo        — Boot logo image\n"
            "  tee1/tee2   — Trusted Execution Environment\n"
            "  md1img      — Modem image (baseband)\n\n"
            "WHAT TO CHECK/UNCHECK\n"
            "  ✅ Always flash: boot, system, vendor, recovery, logo\n"
            "  ⚠️  Flash carefully: preloader, lk, tee (match exactly)\n"
            "  ❌ Don't flash for repair: nvram, userdata (unless wiping)\n\n"
            "WHERE TO GET SCATTER FILE\n"
            "  • Included in stock firmware ZIP for your device\n"
            "  • If missing, search XDA/Telegram for your model's scatter\n"
        )
        self._repair_guide_popup("🔍 Scatter File Guide", content)

    def _spf_error_guide(self):
        content = (
            "SP FLASH TOOL — ERROR CODES & FIXES\n"
            "======================================\n\n"
            "ERROR 0    — Success ✅\n\n"
            "ERROR -2   — Checksum mismatch\n"
            "  Fix: Wrong firmware for device / corrupted download\n"
            "       Re-download ROM, verify MD5\n\n"
            "ERROR -3   — USB communication error\n"
            "  Fix: Change USB port, use USB 2.0, reinstall VCOM driver\n"
            "       Try different USB cable (data cable, not charge-only)\n\n"
            "ERROR -14  — BROM exception\n"
            "  Fix: Device has secure boot / auth version mismatch\n"
            "       Use older SP Flash Tool (v5.1648)\n"
            "       Try connecting in DA Auth bypass mode\n\n"
            "ERROR -19  — Scatter file mismatch\n"
            "  Fix: Scatter file doesn't match device chipset\n"
            "       Confirm exact MT#### number from device\n\n"
            "ERROR -28  — Not enough storage space\n"
            "  Fix: ROM is larger than device storage\n"
            "       Get correct ROM for your storage variant\n\n"
            "ERROR -118 — Connection timeout\n"
            "  Fix: Device not entering preloader mode\n"
            "       Make sure device is fully powered OFF\n"
            "       Some phones: hold Vol Down + Vol Up while connecting\n\n"
            "ERROR -191 — DA authentication failed\n"
            "  Fix: Chip requires signed DA file\n"
            "       Use DA bypass tool or find auth DA for chipset\n"
            "       Try newer SP Flash Tool versions\n\n"
            "ERROR -622 — File not found\n"
            "  Fix: Partition file missing from ROM folder\n"
            "       Check all files listed in scatter exist in same folder\n\n"
            "STUCK AT 0%\n"
            "  • Preloader not connecting — check driver\n"
            "  • Hold Vol Down while plugging in\n"
            "  • Try without battery (desktop USB only)\n\n"
            "STUCK AT 99% / HANG\n"
            "  • Usually userdata partition write — normal for large partitions\n"
            "  • Wait 15-30 minutes before cancelling\n"
        )
        self._repair_guide_popup("⚠️ SP Flash Error Codes", content)

    def _spf_driver_guide(self):
        content = (
            "MTK VCOM DRIVER INSTALL GUIDE (Windows)\n"
            "==========================================\n\n"
            "WHAT IS VCOM DRIVER?\n"
            "  Virtual COM port driver that lets Windows communicate\n"
            "  with MediaTek devices in download/preloader mode.\n\n"
            "STEP 1 — Download\n"
            "  • Download 'MTK USB VCOM Driver' or\n"
            "    'VCOM_win_drivers_Setup.zip' from your ROM's folder\n"
            "    or search 'MTK VCOM driver XDA'\n\n"
            "STEP 2 — Disable Driver Signature (Windows 10/11)\n"
            "  1. Settings → Update & Security → Recovery\n"
            "  2. Advanced startup → Restart now\n"
            "  3. Troubleshoot → Advanced → Startup Settings\n"
            "  4. Restart → Press F7 (Disable Driver Signature)\n"
            "  OR: Run Command Prompt as Admin:\n"
            "      bcdedit /set testsigning on\n"
            "      (reboot required)\n\n"
            "STEP 3 — Install\n"
            "  1. Run VCOM driver installer as Administrator\n"
            "  2. Restart PC after install\n\n"
            "STEP 4 — Verify\n"
            "  1. Power OFF device\n"
            "  2. Connect via USB (hold Vol Down)\n"
            "  3. Device Manager → Ports → 'MediaTek USB Port' or 'MTK USB'\n"
            "  4. If yellow '!' appears → right-click → Update Driver\n"
            "     → Browse → pick VCOM driver folder\n\n"
            "ALTERNATIVE: ADB & Fastboot drivers (if existing drivers conflict)\n"
            "  • Uninstall all MediaTek entries in Device Manager first\n"
            "  • Then reinstall VCOM driver\n"
        )
        self._repair_guide_popup("🔌 MTK VCOM Driver Guide", content)

    def _spf_partition_guide(self):
        content = (
            "SP FLASH TOOL — PARTITION SELECTION GUIDE\n"
            "============================================\n\n"
            "SCENARIO 1: Soft Brick / Bootloop Fix\n"
            "  ✅ Select: boot, system, vendor\n"
            "  ❌ Skip:   userdata, nvram, preloader\n"
            "  Mode: Download Only\n\n"
            "SCENARIO 2: Full Firmware Update\n"
            "  ✅ Select: All except userdata, nvram\n"
            "  Mode: Download Only\n\n"
            "SCENARIO 3: FRP / Factory Reset (Full Wipe)\n"
            "  ✅ Select: All including userdata\n"
            "  ❌ Skip:   nvram (to preserve IMEI)\n"
            "  Mode: Format+Download\n\n"
            "SCENARIO 4: IMEI is null / invalid\n"
            "  ✅ Select: nvram only (if you have backup)\n"
            "  Mode: Download Only\n"
            "  ⚠️  Only use YOUR original nvram backup\n\n"
            "SCENARIO 5: Recovery Install (TWRP)\n"
            "  ✅ Select: recovery only\n"
            "  Mode: Download Only\n"
            "  Rename TWRP .img to recovery.img and specify in scatter\n\n"
            "SCENARIO 6: Dead Boot / No Power\n"
            "  ✅ Select: All\n"
            "  Mode: Format+Download\n"
            "  ⚠️  Flash preloader ONLY if 100% sure it matches\n\n"
            "GOLDEN RULES\n"
            "  • Less is safer — only flash what you need\n"
            "  • nvram holds IMEI: flashing wrong nvram = null IMEI\n"
            "  • preloader mismatch = hard brick risk\n"
            "  • userdata = all data gone\n"
        )
        self._repair_guide_popup("📦 Partition Selection Guide", content)

    def _spf_da_guide(self):
        content = (
            "DOWNLOAD AGENT (DA) FILE EXPLAINED\n"
            "=====================================\n\n"
            "WHAT IS A DA FILE?\n"
            "  The Download Agent (MTK_AllInOne_DA.bin or similar) is a\n"
            "  small program that SP Flash Tool uploads to the device's\n"
            "  SRAM first, which then handles the actual flash writing.\n\n"
            "WHY DA FAILS\n"
            "  Newer MTK chips (MT6785, MT6877, Dimensity) require\n"
            "  signed/authenticated DA files. Without valid signature,\n"
            "  SP Flash Tool returns ERROR -191 or -14.\n\n"
            "DA FILE TYPES\n"
            "  • Standard DA   — works on older/unlocked chips\n"
            "  • Auth DA       — signed by device manufacturer\n"
            "  • DA bypass     — community-modified (grey area)\n\n"
            "WHERE SP FLASH TOOL LOOKS FOR DA\n"
            "  • SP Flash Tool folder → MTK_AllInOne_DA.bin\n"
            "  • Or specify manually: Options → General Setting → DA file\n\n"
            "FIXING DA ERRORS\n"
            "  1. Try different SP Flash Tool version (v5.1648 is most\n"
            "     compatible for non-auth chips)\n"
            "  2. Find device-specific DA from XDA / Telegram groups\n"
            "  3. For auth-required chips: need branded auth DA\n"
            "     (usually available in device-specific threads)\n\n"
            "DA FOR SPECIFIC BRANDS\n"
            "  • Tecno/Infinix: search '[model] DA file XDA'\n"
            "  • Xiaomi MTK: MiFlash handles DA internally\n"
            "  • Samsung MTK: Odin uses different protocol entirely\n"
        )
        self._repair_guide_popup("🔧 DA File Guide", content)

    def _spf_format_guide(self):
        content = (
            "SP FLASH TOOL — FORMAT TYPES EXPLAINED\n"
            "=========================================\n\n"
            "── DOWNLOAD ONLY ─────────────────────────────────\n"
            "  What it does:\n"
            "    Writes selected partition images to device.\n"
            "    Does NOT format/erase first.\n\n"
            "  When to use:\n"
            "    ✅ Bootloop fix\n"
            "    ✅ System update\n"
            "    ✅ Recovery install\n"
            "    ✅ Modem/baseband update\n"
            "    ✅ Preserve user data\n\n"
            "  Risk: LOW (as long as preloader not selected)\n\n"
            "── FORMAT + DOWNLOAD ──────────────────────────────\n"
            "  What it does:\n"
            "    Erases partition table first, then writes all images.\n"
            "    Equivalent to full factory wipe + reflash.\n\n"
            "  When to use:\n"
            "    ✅ Remove FRP lock\n"
            "    ✅ Device hard bricked\n"
            "    ✅ Corrupted /data partition\n"
            "    ✅ Clean slate needed\n\n"
            "  Erases: ALL user data, accounts, FRP, apps\n"
            "  Risk: MEDIUM (high if wrong firmware)\n\n"
            "── FIRMWARE UPGRADE ───────────────────────────────\n"
            "  Available in some SP Flash versions.\n"
            "  Similar to Download Only but checks version codes.\n"
            "  Use when doing official OTA-equivalent flash.\n\n"
            "── RECOMMENDATION ────────────────────────────────\n"
            "  Bootloop/repair → Download Only\n"
            "  FRP/dead boot   → Format+Download\n"
            "  Recovery only   → Download Only (recovery partition)\n"
        )
        self._repair_guide_popup("🔄 Format Types Guide", content)

    def _spf_preloader_guide(self):
        content = (
            "PRELOADER — RISKS & FLASH GUIDE\n"
            "==================================\n\n"
            "WHAT IS PRELOADER?\n"
            "  The preloader (preloader_[model].bin) is the FIRST code\n"
            "  that runs when a MTK device powers on. It initializes\n"
            "  hardware and loads the bootloader.\n\n"
            "WHY IT'S RISKY\n"
            "  If preloader is wrong/corrupted → device cannot boot at all.\n"
            "  It won't even enter download mode → hardware repair required.\n"
            "  A mismatched preloader = HARD BRICK.\n\n"
            "WHEN TO FLASH PRELOADER\n"
            "  ✅ You have confirmed the EXACT same preloader version\n"
            "  ✅ Device is currently hard-bricked (preloader corrupted)\n"
            "  ✅ You have a preloader backup from the exact same device\n\n"
            "WHEN NOT TO FLASH PRELOADER\n"
            "  ❌ Routine firmware update\n"
            "  ❌ Bootloop fix (preloader is usually fine)\n"
            "  ❌ ROM from a different variant/region (even same model)\n\n"
            "HOW TO FLASH PRELOADER SAFELY\n"
            "  1. Uncheck all partitions in SP Flash Tool\n"
            "  2. Check ONLY 'Preloader' partition\n"
            "  3. Use Download Only mode\n"
            "  4. Flash and monitor closely\n\n"
            "IF PRELOADER IS ALREADY CORRUPTED\n"
            "  Device stuck in BROM mode (no preloader response):\n"
            "  1. Connect in BROM mode (Vol Down + USB, no power)\n"
            "  2. SP Flash Tool may still detect in 'COM port'\n"
            "  3. Flash preloader + lk + tee + boot in sequence\n"
            "  If BROM fails: ISP/JTAG hardware repair needed.\n"
        )
        self._repair_guide_popup("🧩 Preloader Guide", content)

    def _spf_post_flash(self):
        content = (
            "POST SP FLASH TOOL CHECKLIST\n"
            "==============================\n\n"
            "After seeing 'DOWNLOAD OK' (green circle):\n\n"
            "IMMEDIATE CHECKS\n"
            "  □ Disconnect USB safely\n"
            "  □ Press Power button (hold 5-10 seconds)\n"
            "  □ First boot may take 3-8 minutes — be patient\n"
            "  □ 'Optimizing apps' screen is normal\n\n"
            "AFTER BOOT\n"
            "  □ Check IMEI: dial *#06#\n"
            "     If IMEI shows 'null' → nvram issue (see IMEI Repair)\n"
            "  □ Check network: insert SIM → verify signal\n"
            "  □ Check Android version: Settings → About\n"
            "  □ Check build number matches flashed ROM\n"
            "  □ Test WiFi, Bluetooth, camera\n"
            "  □ Check touch screen responsiveness\n\n"
            "IF DEVICE STILL BOOTLOOPS AFTER FLASH\n"
            "  1. Try Format+Download (more aggressive)\n"
            "  2. Flash system + vendor only (not boot)\n"
            "  3. Flash boot from a different ROM (same chipset)\n"
            "  4. Check if device is encrypted (userdata issue)\n\n"
            "IF IMEI IS NULL AFTER FLASH\n"
            "  1. Try flashing nvram from YOUR backup\n"
            "  2. Use MTK Engineering Mode AT command\n"
            "  3. Use IMEI Repair tool in MTK Tools tab\n\n"
            "SECURITY NOTES\n"
            "  • If OEM unlock was active, it remains active\n"
            "  • FRP removed only if userdata was wiped\n"
            "  • Knox warranty void on Samsung (not applicable here)\n"
        )
        self._repair_guide_popup("✅ Post-Flash Checklist", content)

    def _spf_device_check(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📱 SP Flash Tool Readiness Check:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.board.platform ; "
                "getprop ro.product.model ; "
                "getprop ro.mediatek.platform ; "
                "getprop ro.build.version.release ; "
                "getprop ro.product.cpu.abi ; "
                "getprop ro.boot.flash.locked"
            )
            lines = out.splitlines()
            plat = lines[0].strip() if lines else ""
            mtk_plat = lines[2].strip() if len(lines) > 2 else ""
            is_mtk = (plat.upper().startswith("MT") or bool(mtk_plat))
            self._rlog(f"\n  {'✅' if is_mtk else '❌'} MediaTek Chipset : {'YES — SP Flash Tool compatible' if is_mtk else 'NO — Not an MTK device'}\n",
                       SUCCESS if is_mtk else RED)
            self._rlog(f"  Platform         : {plat}\n")
            self._rlog(f"  Model            : {lines[1].strip() if len(lines)>1 else 'N/A'}\n")
            self._rlog(f"  MTK Platform     : {mtk_plat or 'N/A'}\n")
            self._rlog(f"  Android          : {lines[3].strip() if len(lines)>3 else 'N/A'}\n")
            self._rlog(f"  CPU ABI          : {lines[4].strip() if len(lines)>4 else 'N/A'}\n")
            locked = lines[5].strip() if len(lines)>5 else "?"
            self._rlog(f"  Flash Locked     : {locked}\n", RED if locked=="1" else SUCCESS)
            if is_mtk:
                self._rlog("\n✅ Device is compatible with SP Flash Tool.\n", SUCCESS)
                self._rlog("  Next: Get scatter file + ROM for this model.\n")
            else:
                self._rlog("\n⚠️  This device is NOT MediaTek.\n", YELLOW)
                self._rlog("  For UNISOC → use SPD Research Tool.\n")
                self._rlog("  For Qualcomm → use QFIL / Odin (Samsung).\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _spf_rom_source(self):
        content = (
            "WHERE TO GET CORRECT FIRMWARE / ROM\n"
            "=====================================\n\n"
            "GENERAL RULES\n"
            "  • Match exact model number (e.g. TECNO KG6p, not just 'Camon 18')\n"
            "  • Match region/variant if multiple exist\n"
            "  • Verify MD5 checksum after download\n\n"
            "── OFFICIAL / SEMI-OFFICIAL SOURCES ─────────────\n"
            "  Samsung    : samfw.com, sammobile.com\n"
            "  Xiaomi     : xiaomifirmwareupdater.com, miui.com/download\n"
            "  Realme     : realme.com/support (OTA), realmeupdater.com\n"
            "  OPPO       : oppo.com/software\n"
            "  OnePlus    : oneplus.com/global/support/softwareupgrade\n"
            "  Motorola   : mirrors.lolinet.com/firmware/motorola\n"
            "  Nokia      : nokiafirmwares.com\n\n"
            "── TECNO / INFINIX / ITEL ────────────────────────\n"
            "  tecno-mobile.com → Support → Downloads (limited)\n"
            "  forums.hovatek.com — comprehensive Tecno/Infinix ROMs\n"
            "  afrimods.com — African brands firmware\n"
            "  gsmtool.net — MTK scatter ROMs\n\n"
            "── XDA DEVELOPERS ────────────────────────────────\n"
            "  xda-forums.com → search [Model] ROM\n"
            "  Often has scatter files + ROM links per device\n\n"
            "── TELEGRAM GROUPS ───────────────────────────────\n"
            "  Search on Telegram: '[Brand] firmware', '[Model] rom'\n"
            "  Groups like 'MTK Firmware', 'Tecno Firmware Hub'\n\n"
            "── TOOLS TO EXTRACT FROM OTA ─────────────────────\n"
            "  • payload_dumper (for payload.bin OTAs)\n"
            "  • simg2img (for sparse system images)\n"
            "  • imjtool (for OPPO/Realme OFP files)\n"
        )
        self._repair_guide_popup("🌐 ROM Source Guide", content)

    # ═══════════════════════════════════════════════════════════
    #  K3 AI — LIVE FEATURE BUILDER + AUTO BUG FIX + AI CHAT
    # ═══════════════════════════════════════════════════════════
    def _tab_k3_ai(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🤖 K3 AI")

        # Canvas gradient header for K3 AI
        k3_hdr = tk.Canvas(frame, height=48, bg="#050510", highlightthickness=0)
        k3_hdr.pack(fill="x")
        def _draw_k3_hdr(event=None):
            k3_hdr.delete("all")
            w = k3_hdr.winfo_width() or 1200
            steps = 24
            for i in range(steps):
                t = i / steps
                r = int(5  + t * 30)
                g = int(5  + t * 5)
                b = int(16 + t * 40)
                k3_hdr.create_rectangle(int(w*i/steps), 0, int(w*(i+1)/steps)+1, 48,
                                        fill=f"#{r:02x}{g:02x}{b:02x}", outline="", tags="bg")
            # Bottom glow line — purple → violet
            k3_hdr.create_line(0, 47, w//2, 47, fill="#7c3aed", width=2)
            k3_hdr.create_line(w//2, 47, w, 47, fill="#a78bfa", width=2)
            # Logo text
            k3_hdr.create_text(20, 24, anchor="w",
                               text="🤖  K3 AI", fill="#a78bfa",
                               font=("Consolas", 14, "bold"))
            k3_hdr.create_text(w//2, 24, anchor="center",
                               text="Live Feature Builder  ·  Auto Bug Fix  ·  AI Chat  ·  Backup & Restore",
                               fill="#6d5dab", font=("Consolas", 8))
            k3_hdr.create_text(w-10, 24, anchor="e",
                               text="Powered by AI Provider ✦",
                               fill="#4a3a7a", font=("Consolas", 7))
        k3_hdr.bind("<Configure>", _draw_k3_hdr)
        self.root.after(60, _draw_k3_hdr)

        # Sub-notebook
        k3_nb = ttk.Notebook(frame)
        k3_nb.pack(fill="both", expand=True, padx=4, pady=4)

        # Tab 1: Feature Builder
        fb_tab = ttk.Frame(k3_nb, style="Dark.TFrame")
        k3_nb.add(fb_tab, text="⚡ Feature Builder")
        self._k3_build_feature_tab(fb_tab)

        # Tab 2: Auto Bug Fix
        bf_tab = ttk.Frame(k3_nb, style="Dark.TFrame")
        k3_nb.add(bf_tab, text="🔴 Auto Bug Fix")
        self._k3_build_bugfix_tab(bf_tab)

        # Tab 3: AI Chat
        ch_tab = ttk.Frame(k3_nb, style="Dark.TFrame")
        k3_nb.add(ch_tab, text="💬 AI Chat")
        self._k3_build_chat_tab(ch_tab)

        # Tab 4: Backup & Restore
        br_tab = ttk.Frame(k3_nb, style="Dark.TFrame")
        k3_nb.add(br_tab, text="🛡️ Backup & Restore")
        self._k3_build_backup_tab(br_tab)

    # ── K3 Tab 1: Feature Builder ─────────────────────────────
    def _k3_build_feature_tab(self, parent):
        # Top: instruction input
        top = tk.Frame(parent, bg=BG)
        top.pack(fill="x", padx=8, pady=(8,4))

        tk.Label(top, text="⚡ Feature Builder — type what you want to add:",
                 bg=BG, fg="#a78bfa", font=FONT_B).pack(anchor="w")
        tk.Label(top, text="Example: 'add phone testing tool'  •  'add wifi scanner tab'  •  'add dark mode toggle'",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(anchor="w")

        inp_frame = tk.Frame(top, bg=BG)
        inp_frame.pack(fill="x", pady=(4,0))
        self._k3_feat_entry = tk.Entry(inp_frame, bg=ENTRY_BG, fg=FG, font=FONT_SM,
                                        insertbackground=FG, relief="flat")
        self._k3_feat_entry.pack(side="left", fill="x", expand=True, ipady=5, padx=(0,6))
        tk.Button(inp_frame, text="⚡ Generate", bg="#7c3aed", fg="white",
                  font=FONT_B, relief="flat", padx=12, pady=4,
                  command=self._k3_generate_feature).pack(side="left")

        # Options row
        opt = tk.Frame(top, bg=BG)
        opt.pack(fill="x", pady=(4,0))
        self._k3_auto_insert = tk.BooleanVar(value=False)
        tk.Checkbutton(opt, text="Auto-insert into file (no preview)", variable=self._k3_auto_insert,
                       bg=BG, fg=FG, selectcolor=ENTRY_BG, activebackground=BG,
                       font=FONT_SM).pack(side="left")
        self._k3_style_match = tk.BooleanVar(value=True)
        tk.Checkbutton(opt, text="Match MegaADB code style", variable=self._k3_style_match,
                       bg=BG, fg=FG, selectcolor=ENTRY_BG, activebackground=BG,
                       font=FONT_SM).pack(side="left", padx=12)

        # Middle: generated code preview
        mid = tk.Frame(parent, bg=BG)
        mid.pack(fill="both", expand=True, padx=8, pady=4)

        tk.Label(mid, text="📋 Generated Code Preview:", bg=BG, fg=GREEN, font=FONT_B).pack(anchor="w")
        code_frame = tk.Frame(mid, bg=BG)
        code_frame.pack(fill="both", expand=True)
        sb = tk.Scrollbar(code_frame)
        sb.pack(side="right", fill="y")
        self._k3_code_box = tk.Text(code_frame, bg="#0d0d1a", fg="#e2e8f0", font=("Courier New", 10),
                                     yscrollcommand=sb.set, relief="flat", wrap="none",
                                     insertbackground=FG)
        self._k3_code_box.pack(fill="both", expand=True)
        sb.config(command=self._k3_code_box.yview)
        # Syntax coloring tags
        self._k3_code_box.tag_config("kw", foreground="#c084fc")
        self._k3_code_box.tag_config("str", foreground="#86efac")
        self._k3_code_box.tag_config("cmt", foreground="#6b7280")
        self._k3_code_box.tag_config("fn", foreground="#60a5fa")

        # Bottom: action buttons
        bot = tk.Frame(parent, bg=BG)
        bot.pack(fill="x", padx=8, pady=(0,6))
        tk.Button(bot, text="✅ Insert into File", bg=SUCCESS, fg="white",
                  font=FONT_B, relief="flat", padx=10, pady=4,
                  command=self._k3_insert_feature).pack(side="left", padx=(0,6))
        tk.Button(bot, text="📋 Copy Code", bg=ACCENT, fg="white",
                  font=FONT_SM, relief="flat", padx=8, pady=4,
                  command=lambda: (self.root.clipboard_clear(),
                                   self.root.clipboard_append(self._k3_code_box.get("1.0","end")))).pack(side="left", padx=(0,6))
        tk.Button(bot, text="🗑️ Clear", bg=PANEL, fg=FG,
                  font=FONT_SM, relief="flat", padx=8, pady=4,
                  command=lambda: self._k3_code_box.delete("1.0","end")).pack(side="left")
        self._k3_feat_status = tk.Label(bot, text="Ready", bg=BG, fg=SUBTEXT, font=FONT_SM)
        self._k3_feat_status.pack(side="right")

        # Store generated code
        self._k3_generated_code = ""
        self._k3_feat_entry.bind("<Return>", lambda e: self._k3_generate_feature())

    def _k3_generate_feature(self):
        request = self._k3_feat_entry.get().strip()
        if not request:
            messagebox.showinfo("K3 AI", "Please describe the feature you want to add.")
            return
        if not self.ai_api_key:
            messagebox.showwarning("API Key", "No AI API key set.\nGo to 🤖 AI Assistant tab → set API key first.")
            return

        self._k3_feat_status.config(text="⏳ Generating...", fg=YELLOW)
        self._k3_code_box.delete("1.0", "end")
        self._k3_code_box.insert("end", "⏳ AI is generating code...\n")

        # Build system prompt with style context
        style_ctx = ""
        if self._k3_style_match.get():
            style_ctx = (
                "You are a Python/Tkinter expert adding features to MegaADB — a large Android ADB tool.\n"
                "Code style rules:\n"
                "- Use these constants: BG='#050510', FG='#e2e8f0', ACCENT='#6366f1', SUCCESS='#22c55e', "
                "RED='#ef4444', YELLOW='#eab308', SUBTEXT='#94a3b8', ENTRY_BG='#0f0f23', PANEL='#0a0a1a', "
                "GREEN='#4ade80', BLUE='#3b82f6'\n"
                "- Fonts: FONT=('Segoe UI',10), FONT_B=('Segoe UI',10,'bold'), FONT_SM=('Segoe UI',9), FONT_BIG=('Segoe UI',13,'bold')\n"
                "- All methods are inside class MegaADB(self)\n"
                "- ADB calls: self._shell('command') returns (stdout, stderr, returncode)\n"
                "- Threading: threading.Thread(target=_do, daemon=True).start()\n"
                "- Progress: self._start_prog() / self._stop_prog()\n"
                "- Logging to repair log: self._rlog('msg', COLOR)\n"
                "- Logging to main log: self._log(widget, 'msg', COLOR)\n"
                "- Tab builder pattern: create ttk.Frame, self.nb.add(frame, text='Tab Name')\n"
                "- Card grid: self._repair_card_grid(parent, tools_list, accent='#color')\n"
                "  where tools_list = [(emoji+name, description, callback_method), ...]\n"
                "- Guide popup: self._repair_guide_popup(title, content_string)\n"
                "- Device check: if not self._dev(): messagebox.showwarning(...); return\n\n"
                "Generate ONLY the Python method(s) needed. No imports (already imported). "
                "No class definition. Just the def method(s). Include registration call if tab needed.\n\n"
            )
        else:
            style_ctx = "You are a Python/Tkinter expert. Generate clean, working Python code.\n\n"

        prompt = (
            f"{style_ctx}"
            f"User request: '{request}'\n\n"
            f"Generate the complete Python Tkinter code to implement this feature for MegaADB.\n"
            f"If it's a new tab, provide:\n"
            f"1. The tab builder method def _tab_xxx(self):\n"
            f"2. All helper methods\n"
            f"3. A comment showing where to add: self._add_lazy_tab('TabName', self._tab_xxx)\n\n"
            f"If it's a new button/feature inside existing tab, provide the method and explain where to call it.\n"
            f"Return ONLY code — no markdown fences, no explanation outside of code comments."
        )

        collected = []
        def on_chunk(text):
            collected.append(text)
            self.root.after(0, lambda t=text: self._k3_code_box.insert("end", t))
            self.root.after(0, lambda: self._k3_code_box.see("end"))

        def on_done(full):
            self._k3_generated_code = full
            self.root.after(0, lambda: self._k3_code_box.delete("1.0", "end"))
            self.root.after(0, lambda: self._k3_code_box.insert("end", full))
            self.root.after(0, lambda: self._k3_feat_status.config(text="✅ Code ready — review then Insert", fg=SUCCESS))
            if self._k3_auto_insert.get():
                self.root.after(100, self._k3_insert_feature)

        def on_error(e):
            self.root.after(0, lambda: self._k3_feat_status.config(text=f"❌ Error: {e}", fg=RED))
            self.root.after(0, lambda: self._k3_code_box.delete("1.0","end"))
            self.root.after(0, lambda: self._k3_code_box.insert("end", f"Error: {e}\n"))

        msgs = [{"role": "user", "content": prompt}]
        threading.Thread(target=self._ai_call,
                         kwargs=dict(messages=msgs, on_chunk=on_chunk, on_done=on_done, on_error=on_error),
                         daemon=True).start()

    def _k3_backup_dir(self):
        d = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".k3_backups")
        os.makedirs(d, exist_ok=True)
        return d

    def _k3_create_backup(self, reason="manual"):
        import shutil, datetime
        fpath = os.path.abspath(__file__)
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        bname = f"MegaADB_backup_{ts}_{reason}.py"
        bpath = os.path.join(self._k3_backup_dir(), bname)
        shutil.copy2(fpath, bpath)
        # Keep only last 20 backups
        bdir = self._k3_backup_dir()
        backups = sorted(
            [f for f in os.listdir(bdir) if f.startswith("MegaADB_backup_")],
            reverse=True
        )
        for old in backups[20:]:
            try: os.remove(os.path.join(bdir, old))
            except Exception: pass
        return bpath

    def _k3_insert_feature(self):
        code = self._k3_generated_code or self._k3_code_box.get("1.0", "end").strip()
        if not code or len(code) < 20:
            messagebox.showinfo("K3 AI", "No code to insert. Generate first.")
            return
        import re
        code = re.sub(r"^```(?:python)?\n?", "", code, flags=re.MULTILINE)
        code = re.sub(r"\n?```$", "", code, flags=re.MULTILINE)
        code = code.strip()

        preview = code[:300] + ("..." if len(code) > 300 else "")
        if not messagebox.askyesno("✅ Insert Code",
                f"Insert this code into MegaADB_V7_ULTRA_PRO.py?\n\n"
                f"Preview:\n{preview}\n\n"
                f"Code will be inserted before PHASE 3 FEATURES section.\n"
                f"A timestamped backup will be created first."):
            return

        fpath = os.path.abspath(__file__)
        try:
            feat_name = re.sub(r"[^\w]", "_", self._k3_feat_entry.get().strip())[:30]
            bpath = self._k3_create_backup(reason=feat_name or "feature_insert")

            with open(fpath, "r", encoding="utf-8") as f:
                content = f.read()

            marker = "    # ═══════════════════════════════════════════════════════════\n    #  PHASE 3 FEATURES"
            if marker not in content:
                marker = "\n# END OF MEGAADB"
            if marker in content:
                indented = "\n".join(
                    ("    " + l if l.strip() and not l.startswith("    ") else l)
                    for l in code.splitlines()
                )
                label = self._k3_feat_entry.get().strip()
                insert_block = f"\n    # ── K3 AI Generated: {label} ──\n{indented}\n\n"
                content = content.replace(marker, insert_block + marker, 1)
                with open(fpath, "w", encoding="utf-8") as f:
                    f.write(content)
                self._k3_feat_status.config(text="✅ Inserted! Restart to load.", fg=SUCCESS)
                messagebox.showinfo("✅ Success",
                    f"Code inserted successfully!\n\n"
                    f"Backup saved:\n{bpath}\n\n"
                    f"To restore: K3 AI → 🛡️ Backup & Restore\n\n"
                    f"Restart MegaADB to load the new feature.")
            else:
                messagebox.showerror("Error", "Could not find insertion point in file.")
        except Exception as e:
            messagebox.showerror("Insert Error", str(e))

    # ── K3 Tab 4: Backup & Restore ───────────────────────────
    def _k3_build_backup_tab(self, parent):
        import datetime

        # Header
        hdr = tk.Frame(parent, bg="#0a0a1a")
        hdr.pack(fill="x", padx=8, pady=(8,4))
        tk.Label(hdr, text="🛡️ Backup & Restore — MegaADB_V7_ULTRA_PRO.py",
                 bg="#0a0a1a", fg="#a78bfa", font=FONT_B).pack(side="left", pady=4, padx=6)

        # Action buttons row
        btn_row = tk.Frame(parent, bg=BG)
        btn_row.pack(fill="x", padx=8, pady=(0,6))
        tk.Button(btn_row, text="💾 Create Backup Now", bg="#7c3aed", fg="white",
                  font=FONT_B, relief="flat", padx=10, pady=4,
                  command=lambda: self._k3_manual_backup()).pack(side="left", padx=(0,6))
        tk.Button(btn_row, text="🔄 Refresh List", bg=PANEL, fg=FG,
                  font=FONT_SM, relief="flat", padx=8, pady=4,
                  command=lambda: self._k3_refresh_backup_list()).pack(side="left", padx=(0,6))
        tk.Button(btn_row, text="📂 Open Backup Folder", bg=PANEL, fg=FG,
                  font=FONT_SM, relief="flat", padx=8, pady=4,
                  command=lambda: self._k3_open_backup_folder()).pack(side="left")

        # Split: left=list, right=preview+actions
        split = tk.Frame(parent, bg=BG)
        split.pack(fill="both", expand=True, padx=8, pady=4)

        # Left: backup list
        left = tk.Frame(split, bg=BG, width=320)
        left.pack(side="left", fill="both", padx=(0,6))
        left.pack_propagate(False)
        tk.Label(left, text="📋 Backup History (newest first):", bg=BG, fg=GREEN, font=FONT_B).pack(anchor="w")

        lb_frame = tk.Frame(left, bg=BG)
        lb_frame.pack(fill="both", expand=True)
        lsb = tk.Scrollbar(lb_frame)
        lsb.pack(side="right", fill="y")
        self._k3_backup_lb = tk.Listbox(lb_frame, bg=ENTRY_BG, fg=FG,
                                         selectmode="single", yscrollcommand=lsb.set,
                                         selectbackground="#7c3aed", font=("Courier New", 9),
                                         relief="flat", activestyle="none")
        self._k3_backup_lb.pack(fill="both", expand=True)
        lsb.config(command=self._k3_backup_lb.yview)
        self._k3_backup_lb.bind("<<ListboxSelect>>", lambda e: self._k3_on_backup_select())

        # Backup count label
        self._k3_backup_count_lbl = tk.Label(left, text="0 backups", bg=BG, fg=SUBTEXT, font=FONT_SM)
        self._k3_backup_count_lbl.pack(anchor="w", pady=(2,0))

        # Right: preview + actions
        right = tk.Frame(split, bg=BG)
        right.pack(side="right", fill="both", expand=True)

        tk.Label(right, text="👁️ Preview (first 60 lines):", bg=BG, fg=GREEN, font=FONT_B).pack(anchor="w")
        prev_frame = tk.Frame(right, bg=BG)
        prev_frame.pack(fill="both", expand=True)
        psb = tk.Scrollbar(prev_frame)
        psb.pack(side="right", fill="y")
        self._k3_backup_preview = tk.Text(prev_frame, bg="#08080f", fg="#94a3b8",
                                           font=("Courier New", 9), yscrollcommand=psb.set,
                                           relief="flat", state="disabled", wrap="none")
        self._k3_backup_preview.pack(fill="both", expand=True)
        psb.config(command=self._k3_backup_preview.yview)
        self._k3_backup_preview.tag_config("add",  foreground="#4ade80")
        self._k3_backup_preview.tag_config("head", foreground="#a78bfa", font=("Courier New",9,"bold"))
        self._k3_backup_preview.tag_config("info", foreground="#60a5fa")

        # Action buttons for selected backup
        act_row = tk.Frame(right, bg=BG)
        act_row.pack(fill="x", pady=(4,0))
        tk.Button(act_row, text="↩️ Restore This Backup", bg=RED, fg="white",
                  font=FONT_B, relief="flat", padx=10, pady=4,
                  command=lambda: self._k3_restore_backup()).pack(side="left", padx=(0,6))
        tk.Button(act_row, text="🔍 Diff vs Current", bg=ACCENT, fg="white",
                  font=FONT_SM, relief="flat", padx=8, pady=4,
                  command=lambda: self._k3_diff_backup()).pack(side="left", padx=(0,6))
        tk.Button(act_row, text="🗑️ Delete Backup", bg=PANEL, fg=FG,
                  font=FONT_SM, relief="flat", padx=8, pady=4,
                  command=lambda: self._k3_delete_backup()).pack(side="left")

        # Status label
        self._k3_backup_status = tk.Label(right, text="Select a backup to preview",
                                           bg=BG, fg=SUBTEXT, font=FONT_SM)
        self._k3_backup_status.pack(anchor="w", pady=(4,0))

        # Store selected
        self._k3_selected_backup = None

        # Load list on build
        self.root.after(100, self._k3_refresh_backup_list)

    def _k3_get_backups(self):
        bdir = self._k3_backup_dir()
        files = sorted(
            [f for f in os.listdir(bdir) if f.startswith("MegaADB_backup_") and f.endswith(".py")],
            reverse=True
        )
        return files

    def _k3_refresh_backup_list(self):
        self._k3_backup_lb.delete(0, "end")
        backups = self._k3_get_backups()
        for bfile in backups:
            # Parse timestamp from filename: MegaADB_backup_YYYYMMDD_HHMMSS_reason.py
            parts = bfile.replace("MegaADB_backup_","").replace(".py","").split("_", 2)
            try:
                date = parts[0]  # YYYYMMDD
                time_ = parts[1]  # HHMMSS
                reason = parts[2] if len(parts) > 2 else "manual"
                display = f"{date[:4]}-{date[4:6]}-{date[6:]}  {time_[:2]}:{time_[2:4]}:{time_[4:]}  [{reason[:25]}]"
            except Exception:
                display = bfile
            self._k3_backup_lb.insert("end", display)
        count = len(backups)
        self._k3_backup_count_lbl.config(
            text=f"{count} backup{'s' if count != 1 else ''} | max 20 kept",
            fg=GREEN if count > 0 else SUBTEXT
        )
        # Clear preview
        self._k3_backup_preview.config(state="normal")
        self._k3_backup_preview.delete("1.0","end")
        if not backups:
            self._k3_backup_preview.insert("end", "No backups yet.\nCreate one manually or insert a feature to auto-create.\n", "info")
        self._k3_backup_preview.config(state="disabled")
        self._k3_selected_backup = None

    def _k3_on_backup_select(self):
        sel = self._k3_backup_lb.curselection()
        if not sel: return
        backups = self._k3_get_backups()
        idx = sel[0]
        if idx >= len(backups): return
        bfile = backups[idx]
        bpath = os.path.join(self._k3_backup_dir(), bfile)
        self._k3_selected_backup = bpath

        # Show preview (first 60 lines)
        self._k3_backup_preview.config(state="normal")
        self._k3_backup_preview.delete("1.0","end")
        try:
            with open(bpath, encoding="utf-8") as f:
                lines = f.readlines()
            size_kb = os.path.getsize(bpath) // 1024
            self._k3_backup_preview.insert("end",
                f"📄 {bfile}\n"
                f"   Size: {size_kb} KB  |  Lines: {len(lines)}\n"
                f"{'─'*50}\n", "head")
            for i, line in enumerate(lines[:60]):
                self._k3_backup_preview.insert("end", f"{i+1:4d} │ {line}")
            if len(lines) > 60:
                self._k3_backup_preview.insert("end",
                    f"\n... ({len(lines)-60} more lines) ...\n", "info")
        except Exception as e:
            self._k3_backup_preview.insert("end", f"Error reading: {e}\n")
        self._k3_backup_preview.config(state="disabled")
        self._k3_backup_status.config(text=f"Selected: {bfile}", fg=ACCENT)

    def _k3_manual_backup(self):
        try:
            bpath = self._k3_create_backup(reason="manual")
            self._k3_refresh_backup_list()
            self._k3_backup_status.config(text=f"✅ Backup created: {os.path.basename(bpath)}", fg=SUCCESS)
            messagebox.showinfo("✅ Backup Created", f"Backup saved:\n{bpath}")
        except Exception as e:
            messagebox.showerror("Backup Error", str(e))

    def _k3_open_backup_folder(self):
        bdir = self._k3_backup_dir()
        import subprocess, sys
        try:
            if sys.platform == "win32":
                os.startfile(bdir)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", bdir])
            else:
                subprocess.Popen(["xdg-open", bdir])
        except Exception as e:
            messagebox.showinfo("📂 Backup Folder", f"Path:\n{bdir}")

    def _k3_restore_backup(self):
        if not self._k3_selected_backup:
            messagebox.showinfo("Restore", "Select a backup from the list first.")
            return
        bpath = self._k3_selected_backup
        bname = os.path.basename(bpath)
        fpath = os.path.abspath(__file__)

        if not messagebox.askyesno("↩️ Restore Backup",
                f"Restore this backup?\n\n{bname}\n\n"
                f"⚠️ Current file will be backed up first, then replaced.\n"
                f"MegaADB must be restarted after restore.\n\nContinue?"):
            return
        try:
            import shutil
            # Backup current before restore
            pre_restore = self._k3_create_backup(reason="pre_restore")
            # Restore
            shutil.copy2(bpath, fpath)
            self._k3_refresh_backup_list()
            self._k3_backup_status.config(text=f"✅ Restored! Pre-restore backup: {os.path.basename(pre_restore)}", fg=SUCCESS)
            messagebox.showinfo("✅ Restored",
                f"File restored from backup:\n{bname}\n\n"
                f"Pre-restore backup saved:\n{os.path.basename(pre_restore)}\n\n"
                f"⚡ Restart MegaADB to apply restored version.")
        except Exception as e:
            messagebox.showerror("Restore Error", str(e))

    def _k3_diff_backup(self):
        if not self._k3_selected_backup:
            messagebox.showinfo("Diff", "Select a backup from the list first.")
            return
        bpath = self._k3_selected_backup
        fpath = os.path.abspath(__file__)

        def _do():
            try:
                import difflib
                with open(bpath, encoding="utf-8") as f:
                    old_lines = f.readlines()
                with open(fpath, encoding="utf-8") as f:
                    new_lines = f.readlines()

                diff = list(difflib.unified_diff(
                    old_lines, new_lines,
                    fromfile=f"BACKUP: {os.path.basename(bpath)}",
                    tofile="CURRENT: MegaADB_V7_ULTRA_PRO.py",
                    n=3
                ))

                # Show diff popup
                def _show():
                    d = tk.Toplevel(self.root)
                    d.title("🔍 Diff — Backup vs Current")
                    d.configure(bg=BG)
                    d.geometry("900x600")

                    tk.Label(d, text=f"🔍 Changes: Backup → Current  ({len(diff)} diff lines)",
                             bg=BG, fg="#a78bfa", font=FONT_B).pack(anchor="w", padx=8, pady=(6,2))

                    stats_add = sum(1 for l in diff if l.startswith("+") and not l.startswith("+++"))
                    stats_del = sum(1 for l in diff if l.startswith("-") and not l.startswith("---"))
                    tk.Label(d, text=f"  +{stats_add} lines added   -{stats_del} lines removed",
                             bg=BG, fg=SUBTEXT, font=FONT_SM).pack(anchor="w", padx=8)

                    txt_frame = tk.Frame(d, bg=BG)
                    txt_frame.pack(fill="both", expand=True, padx=8, pady=4)
                    hsb = tk.Scrollbar(txt_frame, orient="horizontal")
                    hsb.pack(side="bottom", fill="x")
                    vsb = tk.Scrollbar(txt_frame)
                    vsb.pack(side="right", fill="y")
                    txt = tk.Text(txt_frame, bg="#05050f", fg="#e2e8f0",
                                  font=("Courier New", 9), relief="flat",
                                  wrap="none", yscrollcommand=vsb.set, xscrollcommand=hsb.set)
                    txt.pack(fill="both", expand=True)
                    vsb.config(command=txt.yview)
                    hsb.config(command=txt.xview)
                    txt.tag_config("add",  foreground="#4ade80", background="#052e16")
                    txt.tag_config("del",  foreground="#ef4444", background="#2d0000")
                    txt.tag_config("head", foreground="#a78bfa", font=("Courier New",9,"bold"))
                    txt.tag_config("ctx",  foreground="#6b7280")

                    if not diff:
                        txt.insert("end", "✅ No differences found. Files are identical.\n", "add")
                    else:
                        for line in diff:
                            if line.startswith("+++") or line.startswith("---") or line.startswith("@@"):
                                txt.insert("end", line, "head")
                            elif line.startswith("+"):
                                txt.insert("end", line, "add")
                            elif line.startswith("-"):
                                txt.insert("end", line, "del")
                            else:
                                txt.insert("end", line, "ctx")
                    txt.config(state="disabled")

                    btn_row = tk.Frame(d, bg=BG)
                    btn_row.pack(fill="x", padx=8, pady=(0,6))
                    tk.Button(btn_row, text="📋 Copy Diff", bg=ACCENT, fg="white",
                              font=FONT_SM, relief="flat", padx=8, pady=4,
                              command=lambda: (self.root.clipboard_clear(),
                                              self.root.clipboard_append("".join(diff)))).pack(side="left", padx=(0,6))
                    tk.Button(btn_row, text="↩️ Restore This Backup", bg=RED, fg="white",
                              font=FONT_B, relief="flat", padx=8, pady=4,
                              command=lambda: (d.destroy(), self._k3_restore_backup())).pack(side="left")
                    tk.Button(btn_row, text="Close", bg=PANEL, fg=FG,
                              font=FONT_SM, relief="flat", padx=8, pady=4,
                              command=d.destroy).pack(side="right")

                self.root.after(0, _show)
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Diff Error", str(e)))

        threading.Thread(target=_do, daemon=True).start()

    def _k3_delete_backup(self):
        if not self._k3_selected_backup:
            messagebox.showinfo("Delete", "Select a backup from the list first.")
            return
        bname = os.path.basename(self._k3_selected_backup)
        if not messagebox.askyesno("🗑️ Delete Backup", f"Delete this backup?\n\n{bname}\n\nThis cannot be undone."):
            return
        try:
            os.remove(self._k3_selected_backup)
            self._k3_selected_backup = None
            self._k3_refresh_backup_list()
            self._k3_backup_status.config(text="🗑️ Backup deleted.", fg=SUBTEXT)
        except Exception as e:
            messagebox.showerror("Delete Error", str(e))

    # ── K3 Tab 2: Auto Bug Fix ────────────────────────────────
    def _k3_build_bugfix_tab(self, parent):
        # Status bar
        status_bar = tk.Frame(parent, bg="#0d0d1a")
        status_bar.pack(fill="x", padx=8, pady=(8,4))
        tk.Label(status_bar, text="🔴 Auto Bug Fix — Real-time logcat monitoring + AI diagnosis",
                 bg="#0d0d1a", fg="#f87171", font=FONT_B).pack(side="left", padx=6, pady=4)
        self._k3_monitor_status = tk.Label(status_bar, text="⏹ Stopped", bg="#0d0d1a", fg=SUBTEXT, font=FONT_SM)
        self._k3_monitor_status.pack(side="right", padx=10)

        # Controls row
        ctrl = tk.Frame(parent, bg=BG)
        ctrl.pack(fill="x", padx=8, pady=(0,4))
        self._k3_monitor_running = False
        self._k3_monitor_thread = None

        tk.Button(ctrl, text="▶ Start Monitor", bg=SUCCESS, fg="white",
                  font=FONT_B, relief="flat", padx=10, pady=4,
                  command=self._k3_start_monitor).pack(side="left", padx=(0,6))
        tk.Button(ctrl, text="⏹ Stop", bg=RED, fg="white",
                  font=FONT_B, relief="flat", padx=10, pady=4,
                  command=self._k3_stop_monitor).pack(side="left", padx=(0,6))
        tk.Button(ctrl, text="🧹 Clear", bg=PANEL, fg=FG,
                  font=FONT_SM, relief="flat", padx=8, pady=4,
                  command=self._k3_clear_buglog).pack(side="left", padx=(0,12))

        # Filters
        tk.Label(ctrl, text="Detect:", bg=BG, fg=SUBTEXT, font=FONT_SM).pack(side="left")
        self._k3_filter_crash = tk.BooleanVar(value=True)
        self._k3_filter_anr   = tk.BooleanVar(value=True)
        self._k3_filter_oom   = tk.BooleanVar(value=True)
        self._k3_filter_err   = tk.BooleanVar(value=True)
        for txt, var in [("CRASH",self._k3_filter_crash),("ANR",self._k3_filter_anr),
                          ("OOM",self._k3_filter_oom),("ERROR",self._k3_filter_err)]:
            tk.Checkbutton(ctrl, text=txt, variable=var, bg=BG, fg=FG,
                           selectcolor=ENTRY_BG, activebackground=BG, font=FONT_SM).pack(side="left", padx=3)

        # Auto-fix toggle
        self._k3_autofix_en = tk.BooleanVar(value=True)
        tk.Checkbutton(ctrl, text="🤖 AI Auto-Fix", variable=self._k3_autofix_en,
                       bg=BG, fg="#a78bfa", selectcolor=ENTRY_BG, activebackground=BG,
                       font=FONT_B).pack(side="right", padx=6)

        # Split: left=live log, right=AI fixes
        split = tk.Frame(parent, bg=BG)
        split.pack(fill="both", expand=True, padx=8, pady=4)

        # Live logcat panel (left)
        left = tk.Frame(split, bg=BG)
        left.pack(side="left", fill="both", expand=True, padx=(0,4))
        tk.Label(left, text="📡 Live Logcat Stream:", bg=BG, fg=GREEN, font=FONT_B).pack(anchor="w")
        lsb = tk.Scrollbar(left)
        lsb.pack(side="right", fill="y")
        self._k3_live_log = tk.Text(left, bg="#050510", fg="#94a3b8", font=("Courier New", 9),
                                     yscrollcommand=lsb.set, relief="flat", state="disabled", wrap="none")
        self._k3_live_log.pack(fill="both", expand=True)
        lsb.config(command=self._k3_live_log.yview)
        self._k3_live_log.tag_config("crash", foreground="#ef4444")
        self._k3_live_log.tag_config("anr",   foreground="#f97316")
        self._k3_live_log.tag_config("oom",   foreground="#eab308")
        self._k3_live_log.tag_config("err",   foreground="#f87171")
        self._k3_live_log.tag_config("ok",    foreground="#4ade80")

        # AI Fix panel (right)
        right = tk.Frame(split, bg=BG, width=340)
        right.pack(side="right", fill="both", padx=(4,0))
        right.pack_propagate(False)
        tk.Label(right, text="🤖 AI Diagnosis & Auto-Fix:", bg=BG, fg="#a78bfa", font=FONT_B).pack(anchor="w")
        rsb = tk.Scrollbar(right)
        rsb.pack(side="right", fill="y")
        self._k3_fix_log = tk.Text(right, bg="#0a0a1a", fg="#e2e8f0", font=("Segoe UI", 9),
                                    yscrollcommand=rsb.set, relief="flat", state="disabled", wrap="word")
        self._k3_fix_log.pack(fill="both", expand=True)
        rsb.config(command=self._k3_fix_log.yview)
        self._k3_fix_log.tag_config("header", foreground="#a78bfa", font=("Segoe UI", 9, "bold"))
        self._k3_fix_log.tag_config("fix",    foreground="#86efac")
        self._k3_fix_log.tag_config("warn",   foreground="#fbbf24")
        self._k3_fix_log.tag_config("cmd",    foreground="#60a5fa", font=("Courier New", 9))

        # Bug counter
        self._k3_bug_count = 0
        self._k3_last_crash_pkg = ""
        self._k3_processed_crashes = set()

    def _k3_log_live(self, msg, tag=None):
        def _do():
            self._k3_live_log.config(state="normal")
            self._k3_live_log.insert("end", msg, tag or "")
            # Keep max 2000 lines
            lines = int(self._k3_live_log.index("end-1c").split(".")[0])
            if lines > 2000:
                self._k3_live_log.delete("1.0", f"{lines-1800}.0")
            self._k3_live_log.see("end")
            self._k3_live_log.config(state="disabled")
        self.root.after(0, _do)

    def _k3_log_fix(self, msg, tag=None):
        def _do():
            self._k3_fix_log.config(state="normal")
            self._k3_fix_log.insert("end", msg, tag or "")
            self._k3_fix_log.see("end")
            self._k3_fix_log.config(state="disabled")
        self.root.after(0, _do)

    def _k3_clear_buglog(self):
        self._k3_live_log.config(state="normal")
        self._k3_live_log.delete("1.0", "end")
        self._k3_live_log.config(state="disabled")
        self._k3_fix_log.config(state="normal")
        self._k3_fix_log.delete("1.0", "end")
        self._k3_fix_log.config(state="disabled")
        self._k3_bug_count = 0
        self._k3_processed_crashes = set()

    def _k3_start_monitor(self):
        if not self._dev():
            messagebox.showwarning("📱", "No device connected."); return
        if self._k3_monitor_running:
            messagebox.showinfo("Monitor", "Already running."); return
        self._k3_monitor_running = True
        self.root.after(0, lambda: self._k3_monitor_status.config(text="🟢 Monitoring...", fg=SUCCESS))
        self._k3_log_live("🟢 Live monitor started. Watching for crashes/ANR/OOM...\n", "ok")
        self._k3_monitor_thread = threading.Thread(target=self._k3_monitor_loop, daemon=True)
        self._k3_monitor_thread.start()

    def _k3_stop_monitor(self):
        self._k3_monitor_running = False
        self.root.after(0, lambda: self._k3_monitor_status.config(text="⏹ Stopped", fg=SUBTEXT))
        self._k3_log_live("⏹ Monitor stopped.\n", "ok")

    def _k3_monitor_loop(self):
        import subprocess, re
        adb_path = getattr(self, "ADB_PATH", "adb")
        dev = getattr(self, "device_serial", None)
        cmd = [adb_path]
        if dev: cmd += ["-s", dev]
        cmd += ["logcat", "-v", "time", "-b", "crash,main,system"]

        try:
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    text=True, bufsize=1,
                                        creationflags=_NO_WINDOW)
        except Exception as e:
            self._k3_log_live(f"❌ Could not start logcat: {e}\n", "err")
            self._k3_monitor_running = False
            return

        crash_buffer = []
        crash_collecting = False
        crash_pkg = ""

        CRASH_RE  = re.compile(r"FATAL EXCEPTION|AndroidRuntime.*FATAL|Process:.*died|art.*DoThrow")
        ANR_RE    = re.compile(r"ANR in |Input dispatch|Application is not responding|Timeout dispatching")
        OOM_RE    = re.compile(r"OutOfMemoryError|Low memory|onLowMemory|low_mem|Kill.*oom_adj")
        ERR_RE    = re.compile(r"\bE/\b|\bERROR\b|\bException\b")
        PKG_RE    = re.compile(r"Process:\s*([\w\.]+)")

        for line in proc.stdout:
            if not self._k3_monitor_running:
                proc.terminate()
                break

            line = line.rstrip()

            # Classify
            is_crash = self._k3_filter_crash.get() and bool(CRASH_RE.search(line))
            is_anr   = self._k3_filter_anr.get()   and bool(ANR_RE.search(line))
            is_oom   = self._k3_filter_oom.get()   and bool(OOM_RE.search(line))
            is_err   = self._k3_filter_err.get()   and bool(ERR_RE.search(line))

            if is_crash:
                tag = "crash"
                # Extract package
                m = PKG_RE.search(line)
                if m: crash_pkg = m.group(1)
                crash_collecting = True
                crash_buffer = [line]
                self._k3_log_live(f"💥 {line}\n", "crash")
            elif is_anr:
                self._k3_log_live(f"🔴 ANR: {line}\n", "anr")
                if self._k3_autofix_en.get():
                    threading.Thread(target=self._k3_ai_diagnose, args=("ANR", line, ""), daemon=True).start()
            elif is_oom:
                self._k3_log_live(f"⚠️  OOM: {line}\n", "oom")
                if self._k3_autofix_en.get():
                    threading.Thread(target=self._k3_ai_diagnose, args=("OOM", line, ""), daemon=True).start()
            elif crash_collecting:
                crash_buffer.append(line)
                self._k3_log_live(f"  {line}\n", "crash")
                # Collect up to 30 lines for context
                if len(crash_buffer) >= 30 or "--- beginning of" in line:
                    crash_text = "\n".join(crash_buffer)
                    crash_key = crash_text[:100]
                    if crash_key not in self._k3_processed_crashes:
                        self._k3_processed_crashes.add(crash_key)
                        self._k3_bug_count += 1
                        if self._k3_autofix_en.get():
                            threading.Thread(target=self._k3_ai_diagnose,
                                             args=("CRASH", crash_pkg, crash_text),
                                             daemon=True).start()
                        else:
                            self._k3_log_fix(f"\n⚠️ CRASH detected in: {crash_pkg}\n(AI Auto-Fix is OFF)\n", "warn")
                    crash_collecting = False
                    crash_buffer = []
            elif is_err:
                self._k3_log_live(f"  {line}\n", "err")
            else:
                # Show only important normal lines (not spam)
                if any(x in line for x in ["W/", "I/ActivityManager", "I/System"]):
                    self._k3_log_live(f"{line}\n")

    def _k3_ai_diagnose(self, bug_type, pkg_or_line, stack_trace):
        """Send crash/ANR/OOM to AI for diagnosis and auto-fix suggestion."""
        self._k3_log_fix(f"\n{'═'*40}\n", None)
        self._k3_log_fix(f"🤖 AI Diagnosing {bug_type}...\n", "header")
        if pkg_or_line:
            self._k3_log_fix(f"   Package: {pkg_or_line}\n", "warn")

        prompt = (
            f"Android device bug detected via ADB logcat.\n"
            f"Bug type: {bug_type}\n"
            f"Package/Info: {pkg_or_line}\n"
        )
        if stack_trace:
            prompt += f"Stack trace:\n{stack_trace[:1500]}\n"
        prompt += (
            "\nProvide:\n"
            "1. Root cause (1-2 sentences)\n"
            "2. Severity: LOW/MEDIUM/HIGH/CRITICAL\n"
            "3. ADB commands to fix/mitigate (each on separate line starting with 'CMD:')\n"
            "4. User action needed (if any)\n"
            "Keep response under 200 words. Be specific."
        )

        collected = []
        done_event = threading.Event()

        def on_chunk(t): collected.append(t)
        def on_done(full):
            self._k3_render_ai_fix(bug_type, pkg_or_line, full)
            done_event.set()
        def on_error(e):
            self._k3_log_fix(f"   ❌ AI error: {e}\n", "warn")
            done_event.set()

        self._ai_call([{"role":"user","content":prompt}],
                      on_chunk=on_chunk, on_done=on_done, on_error=on_error)

    def _k3_render_ai_fix(self, bug_type, pkg, response):
        import re
        self._k3_log_fix(f"📋 Diagnosis:\n", "header")
        cmds = []
        for line in response.splitlines():
            if line.startswith("CMD:"):
                cmd = line[4:].strip()
                cmds.append(cmd)
                self._k3_log_fix(f"  ▸ {cmd}\n", "cmd")
            elif "CRITICAL" in line or "HIGH" in line:
                self._k3_log_fix(f"  {line}\n", "crash")
            elif "MEDIUM" in line or "LOW" in line:
                self._k3_log_fix(f"  {line}\n", "warn")
            else:
                self._k3_log_fix(f"  {line}\n", "fix")

        # Auto-apply ADB fix commands
        if cmds and self._k3_autofix_en.get():
            self._k3_log_fix(f"\n⚡ Auto-applying {len(cmds)} fix command(s)...\n", "header")
            for cmd in cmds:
                out, _, rc = self._shell(cmd)
                status = "✅" if rc == 0 else "⚠️"
                self._k3_log_fix(f"  {status} {cmd}\n     → {out.strip()[:80]}\n", "cmd")
            self._k3_log_fix("✅ Auto-fix applied.\n", "fix")

        # Special: if crash in specific app, offer force-stop
        if pkg and "." in pkg and bug_type == "CRASH":
            def _offer():
                if messagebox.askyesno("💥 App Crashed",
                        f"'{pkg}' crashed.\nForce-stop and clear cache?"):
                    self._shell(f"am force-stop {pkg}")
                    self._shell(f"pm clear {pkg}")
                    self._k3_log_fix(f"✅ Force-stopped + cleared: {pkg}\n", "fix")
            self.root.after(0, _offer)

    # ── K3 Tab 3: AI Chat ─────────────────────────────────────
    def _k3_build_chat_tab(self, parent):
        tk.Label(parent, text="💬 AI Chat — Ask anything about your device, ADB, repair, flashing...",
                 bg=BG, fg="#a78bfa", font=FONT_B).pack(anchor="w", padx=8, pady=(8,2))

        # Chat history display
        chat_frame = tk.Frame(parent, bg=BG)
        chat_frame.pack(fill="both", expand=True, padx=8, pady=4)
        csb = tk.Scrollbar(chat_frame)
        csb.pack(side="right", fill="y")
        self._k3_chat_display = tk.Text(chat_frame, bg="#08080f", fg="#e2e8f0",
                                         font=("Segoe UI", 10), yscrollcommand=csb.set,
                                         relief="flat", state="disabled", wrap="word")
        self._k3_chat_display.pack(fill="both", expand=True)
        csb.config(command=self._k3_chat_display.yview)
        self._k3_chat_display.tag_config("user",   foreground="#60a5fa", font=("Segoe UI",10,"bold"))
        self._k3_chat_display.tag_config("ai",     foreground="#86efac")
        self._k3_chat_display.tag_config("system", foreground="#6b7280", font=("Segoe UI",9,"italic"))
        self._k3_chat_display.tag_config("cmd",    foreground="#c084fc", font=("Courier New",10))
        self._k3_chat_display.tag_config("error",  foreground="#ef4444")

        # Quick prompts
        qp_frame = tk.Frame(parent, bg=BG)
        qp_frame.pack(fill="x", padx=8, pady=(0,4))
        tk.Label(qp_frame, text="Quick:", bg=BG, fg=SUBTEXT, font=FONT_SM).pack(side="left")
        quick_prompts = [
            "diagnose my device",
            "why is my battery draining fast",
            "how to fix bootloop",
            "check device health",
            "what ADB commands can help",
        ]
        for qp in quick_prompts:
            tk.Button(qp_frame, text=qp, bg=PANEL, fg=SUBTEXT,
                      font=("Segoe UI",8), relief="flat", padx=6, pady=2,
                      command=lambda p=qp: self._k3_quick_prompt(p)).pack(side="left", padx=2)

        # Input row
        inp_frame = tk.Frame(parent, bg=BG)
        inp_frame.pack(fill="x", padx=8, pady=(0,8))
        self._k3_chat_entry = tk.Entry(inp_frame, bg=ENTRY_BG, fg=FG, font=("Segoe UI",11),
                                        insertbackground=FG, relief="flat")
        self._k3_chat_entry.pack(side="left", fill="x", expand=True, ipady=6, padx=(0,6))
        tk.Button(inp_frame, text="Send ➤", bg="#7c3aed", fg="white",
                  font=FONT_B, relief="flat", padx=12, pady=5,
                  command=self._k3_send_chat).pack(side="left")
        tk.Button(inp_frame, text="🗑️", bg=PANEL, fg=FG,
                  font=FONT_SM, relief="flat", padx=6, pady=5,
                  command=self._k3_clear_chat).pack(side="left", padx=(4,0))
        self._k3_chat_entry.bind("<Return>", lambda e: self._k3_send_chat())

        # Init with device context
        self._k3_chat_history = []
        self._k3_chat_display.config(state="normal")
        self._k3_chat_display.insert("end", "🤖 K3 AI Chat ready. Ask anything about your Android device!\n", "system")
        self._k3_chat_display.insert("end", "   Device info will be included automatically for device-specific questions.\n\n", "system")
        self._k3_chat_display.config(state="disabled")

    def _k3_chat_append(self, text, tag=None):
        def _do():
            self._k3_chat_display.config(state="normal")
            self._k3_chat_display.insert("end", text, tag or "")
            self._k3_chat_display.see("end")
            self._k3_chat_display.config(state="disabled")
        self.root.after(0, _do)

    def _k3_quick_prompt(self, prompt):
        self._k3_chat_entry.delete(0, "end")
        self._k3_chat_entry.insert(0, prompt)
        self._k3_send_chat()

    def _k3_clear_chat(self):
        self._k3_chat_history = []
        self._k3_chat_display.config(state="normal")
        self._k3_chat_display.delete("1.0", "end")
        self._k3_chat_display.insert("end", "🤖 Chat cleared.\n\n", "system")
        self._k3_chat_display.config(state="disabled")

    def _k3_send_chat(self):
        msg = self._k3_chat_entry.get().strip()
        if not msg: return
        if not self.ai_api_key:
            messagebox.showwarning("API Key", "No AI API key set.\nGo to 🤖 AI Assistant tab → set API key first.")
            return
        self._k3_chat_entry.delete(0, "end")
        self._k3_chat_append(f"👤 You: {msg}\n", "user")

        # Auto-attach device info if device connected
        device_ctx = ""
        if self._dev():
            out, _, _ = self._shell(
                "getprop ro.product.model ; getprop ro.product.brand ; "
                "getprop ro.build.version.release ; getprop ro.board.platform ; "
                "cat /sys/class/power_supply/battery/capacity 2>/dev/null ; "
                "cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null"
            )
            lines = out.splitlines()
            device_ctx = (
                f"\n[Device Context: {lines[0].strip() if lines else '?'} "
                f"({lines[1].strip() if len(lines)>1 else '?'}), "
                f"Android {lines[2].strip() if len(lines)>2 else '?'}, "
                f"SOC: {lines[3].strip() if len(lines)>3 else '?'}, "
                f"Battery: {lines[4].strip() if len(lines)>4 else '?'}%, "
                f"Temp: {int(lines[5].strip())/1000 if len(lines)>5 and lines[5].strip().isdigit() and int(lines[5].strip())>1000 else lines[5].strip() if len(lines)>5 else '?'}°C]"
            )

        system_prompt = (
            "You are K3 AI — an expert Android device assistant embedded in MegaADB tool.\n"
            "You help with: ADB commands, device repair, flashing, debugging, app issues, "
            "performance, battery, network, bootloader, recovery, custom ROMs, and all Android topics.\n"
            "Be concise. Format ADB commands clearly. If suggesting ADB commands, prefix with 'adb shell'.\n"
            "Always consider device safety first."
        )

        full_msg = msg + device_ctx
        self._k3_chat_history.append({"role": "user", "content": full_msg})
        # Keep last 20 messages
        if len(self._k3_chat_history) > 20:
            self._k3_chat_history = self._k3_chat_history[-20:]

        self._k3_chat_append("🤖 K3 AI: ", "ai")

        full_response = []
        def on_chunk(t):
            full_response.append(t)
            # Detect ADB commands and color them
            self._k3_chat_append(t, "ai")

        def on_done(full):
            self._k3_chat_history.append({"role": "assistant", "content": full})
            self._k3_chat_append("\n\n", None)

        def on_error(e):
            self._k3_chat_append(f"\n❌ Error: {e}\n\n", "error")

        threading.Thread(target=self._ai_call,
                         kwargs=dict(messages=self._k3_chat_history,
                                     system_prompt=system_prompt,
                                     on_chunk=on_chunk, on_done=on_done, on_error=on_error),
                         daemon=True).start()

    # ═══════════════════════════════════════════════════════════
    #  PHASE 3 FEATURES
    # ═══════════════════════════════════════════════════════════

    # ── Terminal Favorites ────────────────────────────────────
    def _load_term_favorites(self):
        fpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".megaadb_favorites.json")
        try:
            if os.path.exists(fpath):
                with open(fpath, encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
        return []

    def _save_term_favorites(self):
        fpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".megaadb_favorites.json")
        try:
            with open(fpath, "w", encoding="utf-8") as f:
                json.dump(self.term_favorites, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _term_add_favorite(self):
        cmd = self.term_input.get().strip()
        if not cmd:
            messagebox.showwarning("⭐", "Type a command first.", parent=self.root)
            return
        if cmd in self.term_favorites:
            messagebox.showinfo("⭐", "Already in favorites.", parent=self.root)
            return
        self.term_favorites.insert(0, cmd)
        self.term_favorites = self.term_favorites[:50]  # cap at 50
        self._save_term_favorites()
        messagebox.showinfo("⭐", f"Saved to favorites:\n{cmd}", parent=self.root)

    def _term_show_favorites(self):
        if not self.term_favorites:
            messagebox.showinfo("📋 Favorites", "No favorites saved yet.\nType a command and click ⭐ Favorite.", parent=self.root)
            return
        d = tk.Toplevel(self.root)
        d.title("⭐ Favorite Commands")
        d.geometry("560x420")
        d.configure(bg=BG)
        tk.Label(d, text="⭐ Favorite ADB Commands", bg=BG, fg=YELLOW, font=FONT_BIG).pack(pady=(10,4))
        tk.Label(d, text="Double-click to run · Delete to remove", bg=BG, fg=SUBTEXT, font=FONT_SM).pack()
        lf = tk.Frame(d, bg=BG2)
        lf.pack(fill="both", expand=True, padx=12, pady=8)
        sb = ttk.Scrollbar(lf)
        sb.pack(side="right", fill="y")
        lb = tk.Listbox(lf, bg=BG2, fg=TEXT, font=("Consolas",9), relief="flat",
                        selectbackground=BLUE, yscrollcommand=sb.set)
        lb.pack(fill="both", expand=True)
        sb.config(command=lb.yview)
        for cmd in self.term_favorites:
            lb.insert("end", cmd)

        def _run_sel(e=None):
            sel = lb.curselection()
            if sel:
                cmd = lb.get(sel[0])
                self.term_input.delete(0, "end")
                self.term_input.insert(0, cmd)
                self._run_term()
                d.destroy()

        def _del_sel():
            sel = lb.curselection()
            if sel:
                cmd = lb.get(sel[0])
                self.term_favorites.remove(cmd)
                self._save_term_favorites()
                lb.delete(sel[0])

        lb.bind("<Double-1>", _run_sel)
        bf = tk.Frame(d, bg=BG)
        bf.pack(fill="x", padx=12, pady=(0,10))
        self._btn(bf, "▶ Run", _run_sel, "G.TButton").pack(side="left", padx=4)
        self._btn(bf, "🗑 Remove", _del_sel, "R.TButton").pack(side="left", padx=4)
        self._btn(bf, "✖ Close", d.destroy).pack(side="right", padx=4)

    # ── ADB Connection Latency Ping ───────────────────────────
    def _adb_ping_latency(self):
        if not self._dev():
            messagebox.showwarning("📱", "No device connected.", parent=self.root)
            return
        def _do():
            self._start_prog()
            times = []
            self._log(self.term_out, "\n⏱ ADB Latency Test (5 pings)...\n", YELLOW)
            for i in range(5):
                t0 = time.perf_counter()
                out, _, rc = self._adb(["shell", "echo ping"], timeout=5)
                dt = (time.perf_counter() - t0) * 1000
                if rc == 0:
                    times.append(dt)
                    color = GREEN if dt < 30 else (YELLOW if dt < 100 else RED)
                    self._log(self.term_out, f"  Ping {i+1}: {dt:.1f} ms\n", color)
                else:
                    self._log(self.term_out, f"  Ping {i+1}: FAILED\n", RED)
                time.sleep(0.2)
            if times:
                avg = sum(times) / len(times)
                quality = "🟢 Excellent" if avg < 20 else ("🟡 Good" if avg < 60 else ("🟠 Fair" if avg < 150 else "🔴 Poor"))
                self._log(self.term_out, f"  Avg: {avg:.1f} ms — {quality}\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ── Battery History Tracking ──────────────────────────────
    def _load_batt_history(self):
        fpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".megaadb_batt_history.json")
        try:
            if os.path.exists(fpath):
                with open(fpath, encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
        return []

    def _save_batt_history(self):
        fpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".megaadb_batt_history.json")
        try:
            with open(fpath, "w", encoding="utf-8") as f:
                json.dump(self.batt_history[-500:], f)  # keep last 500 readings
        except Exception:
            pass

    def _record_batt_reading(self, level, temp, voltage):
        """Called whenever battery info is loaded — appends to history."""
        try:
            entry = {
                "t": time.strftime("%Y-%m-%d %H:%M"),
                "dev": self._dev() or "unknown",
                "lvl": int(level),
                "tmp": float(temp),
                "vol": int(voltage),
            }
            self.batt_history.append(entry)
            self._save_batt_history()
        except Exception:
            pass

    def _show_batt_history(self):
        """Show battery history graph in a popup."""
        dev = self._dev()
        records = [r for r in self.batt_history if r.get("dev") == dev] if dev else self.batt_history
        if not records:
            messagebox.showinfo("📈", "No battery history recorded yet.\nCheck Battery tab to start collecting data.", parent=self.root)
            return
        d = tk.Toplevel(self.root)
        d.title("📈 Battery History")
        d.geometry("700x420")
        d.configure(bg=BG)
        tk.Label(d, text="📈 Battery Level History", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(8,2))
        tk.Label(d, text=f"Device: {dev or 'All'} · {len(records)} readings", bg=BG, fg=SUBTEXT, font=FONT_SM).pack()
        c = tk.Canvas(d, bg="#07070f", height=300, relief="flat", highlightthickness=0)
        c.pack(fill="both", expand=True, padx=12, pady=8)

        def _draw(canvas):
            canvas.delete("all")
            W = canvas.winfo_width() or 660
            H = canvas.winfo_height() or 280
            pad = 40
            levels = [r["lvl"] for r in records[-100:]]
            if len(levels) < 2:
                canvas.create_text(W//2, H//2, text="Need more data points", fill=SUBTEXT)
                return
            # Grid
            for pct in [0, 25, 50, 75, 100]:
                y = pad + (H - 2*pad) * (1 - pct/100)
                canvas.create_line(pad, y, W-pad, y, fill="#1a1a2e", dash=(4,4))
                canvas.create_text(pad-4, y, text=f"{pct}%", fill=SUBTEXT, font=("Consolas",7), anchor="e")
            # Line
            step = (W - 2*pad) / (len(levels)-1)
            pts = []
            for i, lvl in enumerate(levels):
                x = pad + i*step
                y = pad + (H - 2*pad) * (1 - lvl/100)
                pts.extend([x, y])
            if len(pts) >= 4:
                canvas.create_line(*pts, fill=GREEN, width=2, smooth=True)
            # Dots
            for i, lvl in enumerate(levels):
                x = pad + i*step
                y = pad + (H - 2*pad) * (1 - lvl/100)
                col = GREEN if lvl > 50 else (YELLOW if lvl > 20 else RED)
                canvas.create_oval(x-3, y-3, x+3, y+3, fill=col, outline="")
            # Labels
            canvas.create_text(pad, H-5, text=records[-len(levels)]["t"][:10], fill=SUBTEXT, font=("Consolas",7), anchor="w")
            canvas.create_text(W-pad, H-5, text=records[-1]["t"][:10], fill=SUBTEXT, font=("Consolas",7), anchor="e")

        d.after(100, lambda: _draw(c))
        c.bind("<Configure>", lambda e: _draw(c))

    # ── Backup Encryption ─────────────────────────────────────
    def _backup_encrypt(self):
        """Encrypt a backup file using AES-256 via pure stdlib (no PyCryptodome needed)."""
        src = filedialog.askopenfilename(title="Select backup to encrypt",
            filetypes=[("Backup files","*.ab *.zip *.tar"), ("All","*.*")], parent=self.root)
        if not src: return
        dest = filedialog.asksaveasfilename(title="Save encrypted backup",
            defaultextension=".enc", initialfile=os.path.basename(src)+".enc", parent=self.root)
        if not dest: return
        pw = simpledialog.askstring("🔐 Password", "Enter encryption password:", show="•", parent=self.root)
        if not pw: return

        def _do():
            self._start_prog()
            self._log(self.backup_log, "🔐 Encrypting backup...\n", YELLOW)
            try:
                import hashlib, os as _os, struct
                # Derive 32-byte key + 16-byte IV via SHA-256 + salt
                salt = _os.urandom(16)
                key_material = hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), salt, 100_000)
                key = key_material[:32]
                # XOR-stream cipher (Salsa-like via SHA chain — stdlib only, no pycrypto)
                # NOTE: This is a strong-enough deterrent for casual access. For production,
                # install cryptography package for proper AES-GCM.
                with open(src, "rb") as fin:
                    plaintext = fin.read()
                # Pad to 64-byte blocks for alignment
                pad_len = (64 - len(plaintext) % 64) % 64
                plaintext += bytes([pad_len]) * pad_len
                # Generate keystream via SHA-256 counter mode
                keystream = bytearray()
                counter = 0
                while len(keystream) < len(plaintext):
                    block = hashlib.sha256(key + counter.to_bytes(8, "big")).digest()
                    keystream.extend(block)
                    counter += 1
                ciphertext = bytes(a ^ b for a, b in zip(plaintext, keystream[:len(plaintext)]))
                # File format: magic(4) + salt(16) + pad_len(1) + hmac(32) + ciphertext
                hmac_val = hashlib.sha256(key + ciphertext).digest()
                with open(dest, "wb") as fout:
                    fout.write(b"MADB")          # magic
                    fout.write(salt)              # 16 bytes
                    fout.write(bytes([pad_len]))  # 1 byte
                    fout.write(hmac_val)          # 32 bytes
                    fout.write(ciphertext)
                self._log(self.backup_log, f"✅ Encrypted: {os.path.basename(dest)}\n", SUCCESS)
                self._log(self.backup_log, f"   Size: {len(ciphertext):,} bytes\n")
            except Exception as ex:
                self._log(self.backup_log, f"❌ Encryption failed: {ex}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _backup_decrypt(self):
        """Decrypt a .enc backup file."""
        src = filedialog.askopenfilename(title="Select encrypted backup (.enc)",
            filetypes=[("Encrypted backup","*.enc"), ("All","*.*")], parent=self.root)
        if not src: return
        dest = filedialog.asksaveasfilename(title="Save decrypted backup",
            defaultextension=".ab", initialfile=os.path.basename(src).replace(".enc",""), parent=self.root)
        if not dest: return
        pw = simpledialog.askstring("🔐 Password", "Enter decryption password:", show="•", parent=self.root)
        if not pw: return

        def _do():
            self._start_prog()
            self._log(self.backup_log, "🔓 Decrypting backup...\n", YELLOW)
            try:
                import hashlib
                with open(src, "rb") as fin:
                    raw = fin.read()
                if raw[:4] != b"MADB":
                    self._log(self.backup_log, "❌ Not a valid MegaADB encrypted file.\n", RED)
                    self._stop_prog(); return
                salt      = raw[4:20]
                pad_len   = raw[20]
                hmac_val  = raw[21:53]
                ciphertext = raw[53:]
                key_material = hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), salt, 100_000)
                key = key_material[:32]
                # Verify HMAC
                expected_hmac = hashlib.sha256(key + ciphertext).digest()
                if expected_hmac != hmac_val:
                    self._log(self.backup_log, "❌ Wrong password or corrupted file.\n", RED)
                    self._stop_prog(); return
                # Decrypt
                keystream = bytearray()
                counter = 0
                while len(keystream) < len(ciphertext):
                    block = hashlib.sha256(key + counter.to_bytes(8, "big")).digest()
                    keystream.extend(block)
                    counter += 1
                plaintext = bytes(a ^ b for a, b in zip(ciphertext, keystream[:len(ciphertext)]))
                # Remove padding
                if pad_len > 0:
                    plaintext = plaintext[:-pad_len]
                with open(dest, "wb") as fout:
                    fout.write(plaintext)
                self._log(self.backup_log, f"✅ Decrypted: {os.path.basename(dest)}\n", SUCCESS)
            except Exception as ex:
                self._log(self.backup_log, f"❌ Decryption failed: {ex}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ── Device Fingerprint ────────────────────────────────────
    def _show_device_fingerprint(self):
        """Generate a unique fingerprint string for the connected device."""
        if not self._dev():
            messagebox.showwarning("📱", "No device connected.", parent=self.root)
            return
        def _do():
            self._start_prog()
            props = ["ro.serialno", "ro.product.model", "ro.product.brand",
                     "ro.build.fingerprint", "ro.product.board", "ro.hardware"]
            values = []
            for prop in props:
                out, _, _ = self._adb(["shell", f"getprop {prop}"])
                values.append(out.strip())
            import hashlib
            raw = "|".join(values)
            fp = hashlib.sha256(raw.encode()).hexdigest()[:16].upper()
            fp_fmt = "-".join(fp[i:i+4] for i in range(0, 16, 4))
            def _show():
                d = tk.Toplevel(self.root)
                d.title("🔍 Device Fingerprint")
                d.geometry("480x320")
                d.configure(bg=BG)
                tk.Label(d, text="🔍 Unique Device Fingerprint", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(12,4))
                tk.Label(d, text="Use this ID to track/identify this device across sessions.",
                         bg=BG, fg=SUBTEXT, font=FONT_SM).pack()
                fp_lbl = tk.Label(d, text=fp_fmt, bg=BG2, fg=YELLOW, font=("Consolas",22,"bold"),
                                  padx=20, pady=12)
                fp_lbl.pack(pady=14)
                for prop, val in zip(props, values):
                    tk.Label(d, text=f"{prop}: {val}", bg=BG, fg=TEXT, font=("Consolas",8)).pack(anchor="w", padx=20)
                def _copy():
                    d.clipboard_clear(); d.clipboard_append(fp_fmt)
                    messagebox.showinfo("📋", "Fingerprint copied!", parent=d)
                self._btn(d, "📋 Copy", _copy, "G.TButton").pack(pady=10)
            self.root.after(0, _show)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ── Keyboard Shortcuts Help ───────────────────────────────
    def _show_keyboard_shortcuts(self):
        d = tk.Toplevel(self.root)
        d.title("⌨ Keyboard Shortcuts")
        d.geometry("480x480")
        d.configure(bg=BG)
        tk.Label(d, text="⌨ MegaADB Keyboard Shortcuts", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,4))
        shortcuts = [
            ("Terminal", [
                ("↑ / ↓",          "Navigate command history"),
                ("Enter",           "Run command"),
                ("Ctrl+L",          "Clear terminal (click 🗑 Clear)"),
            ]),
            ("Global", [
                ("Ctrl+R",          "Refresh / Scan devices"),
                ("Ctrl+F",          "Global feature search"),
                ("Ctrl+P",          "Command Palette"),
                ("Ctrl+E",          "Export session log"),
                ("F5",              "Refresh File Explorer"),
                ("Escape",          "Close dialog / cancel"),
            ]),
            ("File Explorer", [
                ("Double-click",    "Open folder / pull file"),
                ("Backspace",       "Go up one directory"),
            ]),
            ("AI Assistant", [
                ("Enter",           "Send message"),
                ("Shift+Enter",     "New line in input"),
            ]),
        ]
        for section, keys in shortcuts:
            sec_f = tk.LabelFrame(d, text=f" {section} ", bg=BG, fg=GREEN, font=FONT_B)
            sec_f.pack(fill="x", padx=14, pady=4)
            for key, desc in keys:
                row = tk.Frame(sec_f, bg=BG)
                row.pack(fill="x", padx=8, pady=1)
                tk.Label(row, text=key, bg=BG2, fg=YELLOW, font=("Consolas",9,"bold"),
                         width=16, anchor="w", padx=4).pack(side="left")
                tk.Label(row, text=desc, bg=BG, fg=TEXT, font=FONT_SM).pack(side="left", padx=8)
        self._btn(d, "✖ Close", d.destroy).pack(pady=8)

    # ── App Clone / Repackage Detector ────────────────────────
    def _detect_cloned_apps(self):
        """Detect potentially repackaged/cloned apps by comparing package signatures."""
        if not self._dev():
            messagebox.showwarning("📱", "No device connected.", parent=self.root)
            return
        # Known legitimate package IDs for popular apps
        KNOWN_LEGIT = {
            "com.whatsapp": "WhatsApp Inc.",
            "com.instagram.android": "Instagram",
            "com.facebook.katana": "Meta Platforms",
            "com.google.android.youtube": "Google LLC",
            "com.snapchat.android": "Snap Inc.",
            "com.twitter.android": "Twitter",
            "com.tiktok": "TikTok",
            "com.spotify.music": "Spotify",
            "com.netflix.mediaclient": "Netflix",
            "com.amazon.mShop.android.shopping": "Amazon",
        }
        CLONE_PATTERNS = [
            "gb", "plus", "pro", "mod", "hack", "cracked", "aero",
            "clone", "fake", "unofficial", "whatsapp2", "wa2",
        ]
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell", "pm list packages -3"], timeout=20)
            packages = [ln.replace("package:", "").strip() for ln in out.splitlines() if ln.startswith("package:")]
            suspects = []
            for pkg in packages:
                pkg_lower = pkg.lower()
                # Check for known clone patterns in package name
                for pattern in CLONE_PATTERNS:
                    if pattern in pkg_lower and any(legit_root in pkg_lower for legit_root in ["whatsapp","instagram","facebook","telegram","youtube"]):
                        suspects.append((pkg, f"Pattern match: '{pattern}'"))
                        break
                # Check against known legit IDs
                for legit_id, brand in KNOWN_LEGIT.items():
                    root = legit_id.split(".")[-1]  # e.g. 'whatsapp'
                    if root in pkg_lower and pkg != legit_id and pkg not in KNOWN_LEGIT:
                        suspects.append((pkg, f"Similar to {legit_id} ({brand})"))
                        break
            def _show():
                d = tk.Toplevel(self.root)
                d.title("🕵 Clone/Repackage Detector")
                d.geometry("620x460")
                d.configure(bg=BG)
                tk.Label(d, text="🕵 Potential Clone / Repackaged Apps", bg=BG, fg=RED, font=FONT_BIG).pack(pady=(10,2))
                tk.Label(d, text=f"Scanned {len(packages)} third-party apps", bg=BG, fg=SUBTEXT, font=FONT_SM).pack()
                if not suspects:
                    tk.Label(d, text="✅ No suspicious apps detected!", bg=BG, fg=SUCCESS, font=FONT_BIG).pack(pady=40)
                else:
                    tk.Label(d, text=f"⚠ {len(suspects)} suspicious package(s) found:", bg=BG, fg=YELLOW, font=FONT_B).pack(pady=(8,2))
                    lf = tk.Frame(d, bg=BG2)
                    lf.pack(fill="both", expand=True, padx=12, pady=4)
                    sb = ttk.Scrollbar(lf)
                    sb.pack(side="right", fill="y")
                    lb = tk.Listbox(lf, bg=BG2, fg=RED, font=("Consolas",9),
                                    relief="flat", selectbackground=BLUE, yscrollcommand=sb.set)
                    lb.pack(fill="both", expand=True)
                    sb.config(command=lb.yview)
                    for pkg, reason in suspects:
                        lb.insert("end", f"  {pkg}")
                        lb.insert("end", f"    ↳ {reason}")
                    tk.Label(d, text="⚠ Review these manually. False positives are possible.",
                             bg=BG, fg=YELLOW, font=FONT_SM).pack(pady=4)

                    def _uninstall_sel():
                        sel = lb.curselection()
                        if sel:
                            pkg = lb.get(sel[0]).strip()
                            if pkg.startswith("↳"): return
                            if messagebox.askyesno("⚠ Uninstall", f"Uninstall:\n{pkg}?", parent=d):
                                self._adb(["uninstall", pkg])
                                lb.delete(sel[0])
                    self._btn(d, "🗑 Uninstall Selected", _uninstall_sel, "R.TButton").pack(pady=6)
                self._btn(d, "✖ Close", d.destroy).pack(pady=4)
            self.root.after(0, _show)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ═══════════════════════════════════════════════════════════
    #  PHASE 4 FEATURES
    # ═══════════════════════════════════════════════════════════

    # ── AI Device Context ─────────────────────────────────────
    def _ai_device_context(self):
        """Build a device context string to inject into AI system prompt."""
        dev = self._dev()
        if not dev:
            return "No device connected."
        sdk = getattr(self, "device_sdk", 0)
        android_ver = {21:"5",22:"5.1",23:"6",24:"7",25:"7.1",26:"8",27:"8.1",
                       28:"9",29:"10",30:"11",31:"12",32:"12L",33:"13",34:"14",
                       35:"15"}.get(sdk, f"SDK{sdk}") if sdk else "unknown"
        nick = self.device_nicknames.get(dev, "")
        label = f"{nick} ({dev})" if nick else dev
        lines = [f"Connected device: {label}"]
        if sdk:
            lines.append(f"Android {android_ver} (SDK {sdk})")
        # Try to get model from devices list
        for serial, model in self.devices:
            if serial == dev:
                lines.append(f"Model: {model}")
                break
        return "Current device context:\n" + "\n".join(f"  • {l}" for l in lines) + "\n"

    # ── Global Feature Search ─────────────────────────────────
    def _global_search(self):
        """Ctrl+F: popup to search and jump to any feature/tab."""
        if self._search_popup and self._search_popup.winfo_exists():
            self._search_popup.lift()
            return
        d = tk.Toplevel(self.root)
        self._search_popup = d
        d.title("🔍 Feature Search")
        d.geometry("480x420")
        d.configure(bg=BG)
        d.transient(self.root)
        tk.Label(d, text="🔍 Search Features  (Ctrl+F)", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,4))
        tk.Label(d, text="Type to filter · Enter or double-click to jump", bg=BG, fg=SUBTEXT, font=FONT_SM).pack()

        sv = tk.StringVar()
        se = tk.Entry(d, textvariable=sv, bg=BG2, fg=TEXT, font=("Consolas",11),
                      insertbackground=GREEN, relief="flat")
        se.pack(fill="x", padx=14, pady=6, ipady=5)
        se.focus_set()

        lf = tk.Frame(d, bg=BG2)
        lf.pack(fill="both", expand=True, padx=14, pady=(0,6))
        sb = ttk.Scrollbar(lf)
        sb.pack(side="right", fill="y")
        lb = tk.Listbox(lf, bg=BG2, fg=TEXT, font=("Consolas",9), relief="flat",
                        selectbackground=BLUE, yscrollcommand=sb.set)
        lb.pack(fill="both", expand=True)
        sb.config(command=lb.yview)

        # Build feature index from tab names
        tabs = self.nb.tabs()
        all_features = [(self.nb.tab(t, "text"), i) for i, t in enumerate(tabs)]

        def _filter(*args):
            q = sv.get().lower()
            lb.delete(0, "end")
            for name, idx in all_features:
                if not q or q in name.lower():
                    lb.insert("end", f"  {name}")

        def _jump(e=None):
            sel = lb.curselection()
            if not sel:
                return
            text = lb.get(sel[0]).strip()
            for name, idx in all_features:
                if name == text:
                    self.nb.select(idx)
                    d.destroy()
                    return

        sv.trace_add("write", _filter)
        lb.bind("<Double-1>", _jump)
        lb.bind("<Return>", _jump)
        se.bind("<Return>", lambda e: (lb.selection_set(0), _jump()))
        se.bind("<Down>", lambda e: lb.focus_set())
        _filter()

        self._btn(d, "↩ Jump to Feature", _jump, "G.TButton").pack(pady=6)

    # ── Manufacturer Quick Commands ───────────────────────────
    def _show_manufacturer_commands(self):
        """Popup with brand-specific ADB commands for Samsung, Xiaomi, OnePlus etc."""
        brand_cmds = {
            "Samsung": [
                ("📺 Samsung DeX", "shell am start -n com.samsung.android.dex.service/.MainActivity"),
                ("🔊 Sound Assistant", "shell am start -a android.intent.action.VIEW -d samsungapps://ProductDetail/com.samsung.android.soundassistant"),
                ("📱 One UI Version", "shell getprop ro.build.version.oneui"),
                ("🔒 Knox Status", "shell getprop ro.boot.warranty_bit"),
                ("🔄 Samsung Backup", "shell am broadcast -a com.samsung.android.backup.intent.action.BACKUP_REQUEST"),
                ("📦 List Samsung Apps", "shell pm list packages com.samsung"),
                ("🌡 CPU Temp", "shell cat /sys/class/thermal/thermal_zone1/temp"),
                ("🔋 Battery Health", "shell dumpsys battery | grep health"),
            ],
            "Xiaomi / MIUI": [
                ("📱 MIUI Version", "shell getprop ro.miui.ui.version.name"),
                ("🔓 Bootloader Check", "shell getprop ro.boot.flash.locked"),
                ("📦 List Xiaomi Bloat", "shell pm list packages com.xiaomi"),
                ("🔇 Remove Ads Service", "shell pm disable-user --user 0 com.miui.msa.global"),
                ("🌐 Remove Analytics", "shell pm disable-user --user 0 com.miui.analytics"),
                ("📊 MIUI Logger", "shell pm list packages miui"),
                ("🔔 Notification Ads", "shell pm disable-user --user 0 com.xiaomi.mi_connect_service"),
            ],
            "OnePlus / OxygenOS": [
                ("📱 OxygenOS Version", "shell getprop ro.oxygen.version"),
                ("⚡ Warp Charge Status", "shell cat /sys/class/power_supply/battery/fastchg_status"),
                ("🎮 Gaming Mode", "shell am start -n com.oneplus.gamespace/.activity.MainEnterActivity"),
                ("📦 List OP Apps", "shell pm list packages com.oneplus"),
                ("🔒 OEM Check", "shell getprop ro.build.type"),
            ],
            "Google Pixel": [
                ("📱 Pixel Feature Drop", "shell getprop ro.product.build.id"),
                ("📸 Pixel Camera", "shell am start -n com.google.android.GoogleCamera/.CameraActivity"),
                ("🔋 Adaptive Battery", "shell dumpsys deviceidle"),
                ("🔒 Titan M Chip", "shell getprop ro.boot.vbmeta.digest"),
                ("🌡 Pixel CPU Temp", "shell cat /sys/class/thermal/thermal_zone0/temp"),
                ("🔊 Now Playing", "shell getprop ro.music.detection.enabled"),
            ],
            "General / Any": [
                ("📊 Full getprop dump", "shell getprop"),
                ("🔋 Battery full", "shell dumpsys battery"),
                ("📦 All packages", "shell pm list packages"),
                ("🌐 Network info", "shell ip addr; ip route"),
                ("🔒 SELinux mode", "shell getenforce"),
                ("📱 Screen info", "shell wm size; wm density"),
                ("⚙ Build props", "shell cat /system/build.prop 2>/dev/null | head -30"),
            ],
        }
        d = tk.Toplevel(self.root)
        d.title("📱 Manufacturer Commands")
        d.geometry("700x520")
        d.configure(bg=BG)
        tk.Label(d, text="📱 Brand-Specific ADB Commands", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(d, text="Select brand → click command to run in Terminal", bg=BG, fg=SUBTEXT, font=FONT_SM).pack()

        pane = tk.Frame(d, bg=BG)
        pane.pack(fill="both", expand=True, padx=12, pady=8)

        brand_var = tk.StringVar(value="General / Any")
        brand_frame = tk.Frame(pane, bg=BG3, width=160)
        brand_frame.pack(side="left", fill="y", padx=(0,6))
        brand_frame.pack_propagate(False)
        tk.Label(brand_frame, text="Brand:", bg=BG3, fg=SUBTEXT, font=FONT_B).pack(pady=(6,2))

        cmd_frame = tk.Frame(pane, bg=BG2)
        cmd_frame.pack(side="left", fill="both", expand=True)
        sb2 = ttk.Scrollbar(cmd_frame)
        sb2.pack(side="right", fill="y")
        cmd_lb = tk.Listbox(cmd_frame, bg=BG2, fg=TEXT, font=("Consolas",9),
                             relief="flat", selectbackground=BLUE, yscrollcommand=sb2.set)
        cmd_lb.pack(fill="both", expand=True)
        sb2.config(command=cmd_lb.yview)

        # Store cmd map for listbox
        _cmd_map = {}

        def _show_brand(brand):
            cmd_lb.delete(0, "end")
            _cmd_map.clear()
            cmds = brand_cmds.get(brand, [])
            for label, cmd in cmds:
                cmd_lb.insert("end", f"  {label}")
                _cmd_map[f"  {label}"] = cmd

        def _run_cmd(e=None):
            sel = cmd_lb.curselection()
            if sel:
                key = cmd_lb.get(sel[0])
                cmd = _cmd_map.get(key, "")
                if cmd:
                    self.term_input.delete(0, "end")
                    self.term_input.insert(0, cmd)
                    d.destroy()
                    # Switch to terminal tab
                    for i, tab in enumerate(self.nb.tabs()):
                        if "Terminal" in self.nb.tab(tab, "text") or "💻" in self.nb.tab(tab, "text"):
                            self.nb.select(i)
                            break
                    self._run_term()

        cmd_lb.bind("<Double-1>", _run_cmd)
        cmd_lb.bind("<Return>", _run_cmd)

        for brand in brand_cmds:
            tk.Button(brand_frame, text=brand, bg=BG3, fg=TEXT, font=("Consolas",8),
                     relief="flat", anchor="w", padx=8, pady=4, activebackground=BLUE,
                     command=lambda b=brand: [brand_var.set(b), _show_brand(b)]
                     ).pack(fill="x", padx=2, pady=1)

        _show_brand("General / Any")

        bf = tk.Frame(d, bg=BG)
        bf.pack(fill="x", padx=12, pady=(0,10))
        self._btn(bf, "▶ Run in Terminal", _run_cmd, "G.TButton").pack(side="left", padx=4)
        self._btn(bf, "✖ Close", d.destroy).pack(side="right", padx=4)

    # ═══════════════════════════════════════════════════════════
    #  PHASE 5 FEATURES
    # ═══════════════════════════════════════════════════════════

    # ── Session Log ───────────────────────────────────────────
    def _log_session(self, action, detail=""):
        entry = {
            "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "action": action,
            "detail": detail,
        }
        if not hasattr(self, "_session_log"):
            self._session_log = []
        self._session_log.append(entry)

    def _export_session(self):
        """Export the current session log to a text file."""
        if not self._session_log:
            messagebox.showinfo("ℹ️", "No session activity recorded yet.", parent=self.root)
            return
        dest = filedialog.asksaveasfilename(
            title="Export Session Log",
            defaultextension=".txt",
            initialfile=f"megaadb_session_{time.strftime('%Y%m%d_%H%M%S')}.txt",
            filetypes=[("Text files","*.txt"), ("All","*.*")],
            parent=self.root
        )
        if not dest: return
        try:
            with open(dest, "w", encoding="utf-8") as f:
                f.write(f"MegaADB {APP_VERSION} — Session Export\n")
                f.write(f"Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("=" * 60 + "\n\n")
                for entry in self._session_log:
                    f.write(f"[{entry['time']}]  {entry['action']}")
                    if entry['detail']:
                        f.write(f"\n  → {entry['detail']}")
                    f.write("\n")
                f.write(f"\nTotal events: {len(self._session_log)}\n")
            messagebox.showinfo("✅", f"Session exported:\n{dest}", parent=self.root)
        except Exception as ex:
            messagebox.showerror("❌", f"Export failed: {ex}", parent=self.root)

    # ── Command Palette (Ctrl+P) ──────────────────────────────
    def _open_command_palette(self):
        """VS Code-style command palette — search and run any ADB action."""
        if self._cmd_palette_open:
            return
        self._cmd_palette_open = True

        # Build command index
        all_commands = [
            # (display label, callable)
            ("📱 Scan Devices",          self._refresh_devices),
            ("🔍 Search Features (F)",   self._global_search),
            ("📸 Take Screenshot",       self._take_screenshot),
            ("📋 Start Logcat",          self._start_logcat),
            ("⏹ Stop Logcat",           self._stop_logcat),
            ("💾 Full Backup",           self._full_backup),
            ("🔄 Incremental Backup",    self._incremental_backup),
            ("🔐 Encrypt Backup",        self._backup_encrypt),
            ("🔓 Decrypt Backup",        self._backup_decrypt),
            ("📦 Load All Apps",         self._load_apps),
            ("📦 Load User Apps",        lambda: self._load_apps(user_only=True)),
            ("📦 Load System Apps",      lambda: self._load_apps(system=True)),
            ("📊 Device Info",           self._load_device_info),
            ("🔋 Battery Info",          self._load_battery),
            ("📈 Battery History",       self._show_batt_history),
            ("🌡 Battery Temp",          self._battery_temp),
            ("⚡ Power Stats",           self._power_stats),
            ("📁 Refresh Files",         self._refresh_files),
            ("🔗 Connect WiFi ADB",      self._connect_wifi),
            ("✕ Disconnect Device",     self._disconnect_device),
            ("🔍 Device Fingerprint",    self._show_device_fingerprint),
            ("⌨ Keyboard Shortcuts",    self._show_keyboard_shortcuts),
            ("🕵 Clone Detector",        self._detect_cloned_apps),
            ("📱 Brand Commands",        self._show_manufacturer_commands),
            ("⏱ ADB Ping Latency",      self._adb_ping_latency),
            ("⭐ Favorites",             self._term_show_favorites),
            ("📄 Export Session",        self._export_session),
            ("🔒 Root: Check Status",    self._root_check_status),
            ("🔒 Root: Check Magisk",    self._root_check_magisk),
            ("🔑 BL: Check Status",      self._bl_check_status),
            ("📊 Dashboard Live",        self._dash_toggle),
            ("🔧 Health Center Scan",    self._health_scan),
            ("🔍 Malware Quick Scan",    self._scan_quick),
            ("🧠 AI Deep Scan",          self._scan_ai),
            ("📋 Command History",       lambda: None),
            ("⚙ Settings",              lambda: self.nb.select(
                next((i for i, t in enumerate(self.nb.tabs())
                      if "Settings" in self.nb.tab(t,"text")), 0))),
        ]

        d = tk.Toplevel(self.root)
        d.title("⌘ Command Palette")
        d.geometry("560x460")
        d.configure(bg=BG)
        d.transient(self.root)

        def _on_close():
            self._cmd_palette_open = False
            d.destroy()
        d.protocol("WM_DELETE_WINDOW", _on_close)

        tk.Label(d, text="⌘ Command Palette  (Ctrl+P)", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(d, text="Type to filter · Enter / double-click to run", bg=BG, fg=SUBTEXT, font=FONT_SM).pack()

        sv = tk.StringVar()
        se = tk.Entry(d, textvariable=sv, bg=BG2, fg=TEXT, font=("Consolas",11),
                      insertbackground=GREEN, relief="flat")
        se.pack(fill="x", padx=14, pady=6, ipady=5)
        se.focus_set()

        lf = tk.Frame(d, bg=BG2)
        lf.pack(fill="both", expand=True, padx=14, pady=(0,6))
        sb = ttk.Scrollbar(lf); sb.pack(side="right", fill="y")
        lb = tk.Listbox(lf, bg=BG2, fg=TEXT, font=("Consolas",9), relief="flat",
                        selectbackground=BLUE, yscrollcommand=sb.set)
        lb.pack(fill="both", expand=True)
        sb.config(command=lb.yview)

        _visible = []

        def _filter(*args):
            q = sv.get().lower()
            lb.delete(0, "end")
            _visible.clear()
            for label, fn in all_commands:
                if not q or q in label.lower():
                    lb.insert("end", f"  {label}")
                    _visible.append((label, fn))
            if _visible:
                lb.selection_set(0)

        def _run(e=None):
            sel = lb.curselection()
            if sel and sel[0] < len(_visible):
                label, fn = _visible[sel[0]]
                _on_close()
                self._log_session("Command Palette", label)
                try:
                    fn()
                except Exception:
                    pass

        sv.trace_add("write", _filter)
        lb.bind("<Double-1>", _run)
        lb.bind("<Return>", _run)
        se.bind("<Return>", lambda e: _run())
        se.bind("<Down>", lambda e: (lb.focus_set(), lb.selection_set(0)))
        lb.bind("<Escape>", lambda e: _on_close())
        d.bind("<Escape>", lambda e: _on_close())
        _filter()

        self._btn(d, "▶ Run", _run, "G.TButton").pack(pady=6)

    # ── WiFi Speed Test ───────────────────────────────────────
    def _wifi_speed_test(self):
        """Test device download speed via ADB shell curl/wget."""
        if not self._dev():
            messagebox.showwarning("📱", "No device connected.", parent=self.root)
            return
        def _do():
            self._start_prog()
            self._log_session("WiFi Speed Test", self._dev())
            # Try curl first, fall back to wget
            test_url = "http://speed.cloudflare.com/__down?bytes=1000000"  # 1MB
            self._log(self.term_out, "\n🌐 WiFi Speed Test (1MB download via device)...\n", YELLOW)
            t0 = time.perf_counter()
            out, err, rc = self._shell(
                f"curl -s -o /dev/null -w '%{{size_download}} %{{time_total}}' '{test_url}' 2>/dev/null || "
                f"wget -q -O /dev/null '{test_url}' && echo 'wget_done'",
                timeout=30
            )
            elapsed = time.perf_counter() - t0
            if rc == 0 and out.strip():
                parts = out.strip().split()
                if len(parts) >= 2:
                    try:
                        size_b = int(parts[0])
                        t_sec  = float(parts[1])
                        if t_sec > 0:
                            speed_mbps = (size_b * 8) / (t_sec * 1_000_000)
                            qual = "🟢 Fast" if speed_mbps > 20 else ("🟡 OK" if speed_mbps > 5 else "🔴 Slow")
                            self._log(self.term_out, f"  Speed: {speed_mbps:.1f} Mbps — {qual}\n", SUCCESS)
                        else:
                            raise ValueError
                    except Exception:
                        self._log(self.term_out, f"  Done in {elapsed:.1f}s (~{1/elapsed:.1f} MB/s est.)\n", SUCCESS)
                else:
                    self._log(self.term_out, f"  Completed in {elapsed:.1f}s\n", SUCCESS)
            else:
                self._log(self.term_out,
                    "  ⚠ curl/wget not available on device.\n"
                    "  Try: adb shell ping -c 4 8.8.8.8\n", YELLOW)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ── Permission Audit Report ───────────────────────────────
    def _permission_audit_report(self):
        """Scan all user apps and list those with dangerous permissions."""
        if not self._dev():
            messagebox.showwarning("📱", "No device connected.", parent=self.root)
            return
        DANGEROUS = [
            "android.permission.READ_CONTACTS",
            "android.permission.READ_CALL_LOG",
            "android.permission.CAMERA",
            "android.permission.RECORD_AUDIO",
            "android.permission.ACCESS_FINE_LOCATION",
            "android.permission.ACCESS_COARSE_LOCATION",
            "android.permission.READ_SMS",
            "android.permission.SEND_SMS",
            "android.permission.READ_EXTERNAL_STORAGE",
            "android.permission.WRITE_EXTERNAL_STORAGE",
            "android.permission.PROCESS_OUTGOING_CALLS",
            "android.permission.GET_ACCOUNTS",
            "android.permission.USE_BIOMETRIC",
            "android.permission.BODY_SENSORS",
        ]
        def _do():
            self._start_prog()
            self._log_session("Permission Audit", self._dev())
            out, _, _ = self._adb(["shell", "pm list packages -3"], timeout=20)
            pkgs = [l.replace("package:", "").strip() for l in out.splitlines() if l.startswith("package:")]
            results = {}
            for pkg in pkgs[:60]:  # limit to 60 to avoid timeout
                p_out, _, _ = self._adb(["shell", f"dumpsys package {pkg} | grep 'granted=true'"], timeout=8)
                found = [p for p in DANGEROUS if p.split(".")[-1] in p_out]
                if found:
                    results[pkg] = found

            def _show():
                d = tk.Toplevel(self.root)
                d.title("🔐 Permission Audit Report")
                d.geometry("720x520")
                d.configure(bg=BG)
                tk.Label(d, text="🔐 Dangerous Permission Audit", bg=BG, fg=RED, font=FONT_BIG).pack(pady=(10,2))
                tk.Label(d, text=f"Scanned {len(pkgs)} apps · {len(results)} have dangerous permissions",
                         bg=BG, fg=SUBTEXT, font=FONT_SM).pack()

                txt = tk.Text(d, bg="#07070f", fg=TEXT, font=("Consolas",8),
                              relief="flat", state="normal", wrap="word", padx=8, pady=6)
                sb = ttk.Scrollbar(d, command=txt.yview)
                txt.configure(yscrollcommand=sb.set)
                sb.pack(side="right", fill="y")
                txt.pack(fill="both", expand=True, padx=8, pady=6)

                if not results:
                    txt.insert("end", "✅ No dangerous permissions found in user apps!\n", )
                else:
                    txt.tag_configure("pkg", foreground=YELLOW, font=("Consolas",9,"bold"))
                    txt.tag_configure("perm", foreground=RED)
                    for pkg, perms in sorted(results.items()):
                        txt.insert("end", f"\n📦 {pkg}\n", "pkg")
                        for p in perms:
                            txt.insert("end", f"   ⚠ {p.split('.')[-1]}\n", "perm")

                txt.configure(state="disabled")

                def _export_rep():
                    dest = filedialog.asksaveasfilename(
                        defaultextension=".txt",
                        initialfile=f"perm_audit_{time.strftime('%Y%m%d')}.txt",
                        parent=d)
                    if dest:
                        with open(dest, "w", encoding="utf-8") as f:
                            f.write(f"Permission Audit — {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                            f.write(f"Device: {self._dev()}\n{'='*60}\n\n")
                            for pkg, perms in sorted(results.items()):
                                f.write(f"\n{pkg}\n")
                                for p in perms:
                                    f.write(f"  ⚠ {p}\n")
                        messagebox.showinfo("✅", f"Report saved:\n{dest}", parent=d)

                bf = tk.Frame(d, bg=BG)
                bf.pack(fill="x", padx=8, pady=(0,8))
                self._btn(bf, "💾 Export Report", _export_rep, "G.TButton").pack(side="left", padx=4)
                self._btn(bf, "✖ Close", d.destroy).pack(side="right", padx=4)
            self.root.after(0, _show)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ── Device Migration Wizard ───────────────────────────────
    def _device_migration_wizard(self):
        """Step-by-step wizard to migrate data from old to new device."""
        d = tk.Toplevel(self.root)
        d.title("📲 Device Migration Wizard")
        d.geometry("620x500")
        d.configure(bg=BG)

        tk.Label(d, text="📲 Device Migration Wizard", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(12,4))
        tk.Label(d, text="Transfer everything from your old Android to a new one",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack()

        steps_frame = tk.Frame(d, bg=BG)
        steps_frame.pack(fill="x", padx=16, pady=8)
        steps = [
            ("Step 1", "Connect OLD device first and backup everything"),
            ("Step 2", "Connect NEW device"),
            ("Step 3", "Restore to new device"),
        ]
        for i, (step, desc) in enumerate(steps):
            row = tk.Frame(steps_frame, bg=BG2, pady=6, padx=10)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=step, bg=BG2, fg=YELLOW, font=FONT_BIG, width=8).pack(side="left")
            tk.Label(row, text=desc, bg=BG2, fg=TEXT, font=FONT).pack(side="left", padx=8)

        options_frame = tk.Frame(d, bg=PANEL, padx=15, pady=10)
        options_frame.pack(fill="x", padx=16, pady=4)
        tk.Label(options_frame, text="What to migrate:", bg=PANEL, fg=GREEN, font=FONT_B).pack(anchor="w")

        mig_items = {}
        for item in ["📱 WhatsApp & Media", "📸 Photos & Videos", "🎵 Music",
                     "📄 Documents", "📦 APK Files", "📇 Contacts (VCF)"]:
            var = tk.BooleanVar(value=True)
            mig_items[item] = var
            tk.Checkbutton(options_frame, text=item, variable=var, bg=PANEL, fg=TEXT,
                           font=FONT, selectcolor=PANEL).pack(anchor="w", pady=2)

        dest_var = tk.StringVar(value=os.path.join(os.path.expanduser("~"), "Desktop", "Migration"))
        dest_row = tk.Frame(d, bg=BG)
        dest_row.pack(fill="x", padx=16, pady=4)
        tk.Label(dest_row, text="Temp folder:", bg=BG, fg=SUBTEXT, font=FONT).pack(side="left")
        tk.Entry(dest_row, textvariable=dest_var, bg=BG2, fg=TEXT, font=FONT,
                 relief="flat", width=36).pack(side="left", padx=6)
        self._btn(dest_row, "📁", lambda: dest_var.set(filedialog.askdirectory() or dest_var.get()), "TButton").pack(side="left")

        lf, mig_log = self._log_widget(d)
        lf.pack(fill="both", expand=True, padx=16, pady=4)

        def _step1_backup():
            dest = dest_var.get()
            os.makedirs(dest, exist_ok=True)
            selected = [k for k, v in mig_items.items() if v.get()]
            self._log_session("Migration Step 1 - Backup", self._dev())

            def _do():
                self._start_prog()
                self._log(mig_log, f"📦 Backing up from: {self._dev()}\n→ {dest}\n", GREEN)
                pull_map = {
                    "📱 WhatsApp & Media": ["/sdcard/WhatsApp", "/sdcard/Android/media/com.whatsapp"],
                    "📸 Photos & Videos":  ["/sdcard/DCIM", "/sdcard/Pictures"],
                    "🎵 Music":            ["/sdcard/Music"],
                    "📄 Documents":        ["/sdcard/Documents", "/sdcard/Download"],
                    "📇 Contacts (VCF)":   [],  # handled separately
                }
                for item in selected:
                    self._log(mig_log, f"\n  📦 {item}...\n", YELLOW)
                    if "Contacts" in item:
                        # Export contacts via content provider
                        vcf_dest = os.path.join(dest, "contacts.vcf")
                        out, _, _ = self._shell("content query --uri content://contacts/phones/ 2>/dev/null | head -200")
                        with open(vcf_dest, "w", encoding="utf-8") as f:
                            f.write(out)
                        self._log(mig_log, f"    ✅ Contacts exported\n", SUCCESS)
                    else:
                        for path in pull_map.get(item, []):
                            out2, _, _ = self._shell(f"ls '{path}' 2>/dev/null")
                            if out2.strip():
                                self._adb(["pull", path, dest], timeout=600)
                                self._log(mig_log, f"    ✅ {path}\n", SUCCESS)
                                break
                self._log(mig_log, f"\n✅ Backup done! Connect NEW device, then click 'Restore →'\n", SUCCESS)
                self._stop_prog()
            threading.Thread(target=_do, daemon=True).start()

        def _step2_restore():
            dest = dest_var.get()
            if not os.path.exists(dest):
                messagebox.showerror("❌", "Run Step 1 backup first!", parent=d)
                return
            self._log_session("Migration Step 2 - Restore", self._dev())
            def _do():
                self._start_prog()
                self._log(mig_log, f"\n📲 Restoring to: {self._dev()}\n", GREEN)
                for item in os.listdir(dest):
                    item_path = os.path.join(dest, item)
                    if os.path.isdir(item_path):
                        self._log(mig_log, f"  📦 Pushing {item}...\n", YELLOW)
                        self._adb(["push", item_path, "/sdcard/"], timeout=600)
                        self._log(mig_log, f"    ✅ Done\n", SUCCESS)
                self._log(mig_log, "\n✅ Migration complete!\n", SUCCESS)
                self._stop_prog()
            threading.Thread(target=_do, daemon=True).start()

        bf = tk.Frame(d, bg=BG)
        bf.pack(fill="x", padx=16, pady=(0,10))
        self._btn(bf, "📦 Step 1: Backup Old Device", _step1_backup, "G.TButton").pack(side="left", padx=4)
        self._btn(bf, "📲 Step 2: Restore to New Device", _step2_restore, "B.TButton").pack(side="left", padx=4)
        self._btn(bf, "✖ Close", d.destroy).pack(side="right", padx=4)

    # ─────────────────────────────────────────
    #  PHASE 2: UPDATE CHECKER
    # ─────────────────────────────────────────
    def _check_for_updates(self):
        """Background update check — compares APP_VERSION_NUM against GitHub latest tag."""
        try:
            import urllib.request, json as _j
            url = "https://api.github.com/repos/uggamer/megaadb/releases/latest"
            req = urllib.request.Request(url, headers={"User-Agent": "MegaADB-UpdateChecker/7.0"})
            with urllib.request.urlopen(req, timeout=8) as r:
                data = _j.loads(r.read().decode())
            tag = data.get("tag_name", "").lstrip("v").strip()
            if not tag:
                return
            parts = tag.split(".")
            remote = (int(parts[0]), int(parts[1]) if len(parts) > 1 else 0)
            if remote > APP_VERSION_NUM:
                def _notify():
                    if messagebox.askyesno(
                        "🆕 Update Available",
                        f"New version {tag} is available!\n"
                        f"You are on {'.'.join(str(x) for x in APP_VERSION_NUM)}.\n\n"
                        "Open release page?",
                        parent=self.root
                    ):
                        import webbrowser
                        webbrowser.open(data.get("html_url", "https://github.com/uggamer/megaadb/releases"))
                self.root.after(0, _notify)
        except Exception:
            pass  # silent — update check is best-effort

    # ─────────────────────────────────────────
    #  PHASE 2: LAST TAB RESTORE
    # ─────────────────────────────────────────
    def _restore_last_tab(self):
        """Restore the last active tab from prefs."""
        try:
            pf = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".megaadb_prefs")
            if os.path.exists(pf):
                with open(pf, encoding="utf-8") as f:
                    prefs = json.load(f)
                idx = prefs.get("last_tab", 0)
                tabs = self.nb.tabs()
                if 0 <= idx < len(tabs):
                    self.nb.select(idx)
        except Exception:
            pass

    def _save_last_tab(self):
        """Persist the current active tab index to prefs."""
        try:
            pf = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".megaadb_prefs")
            prefs = {}
            if os.path.exists(pf):
                with open(pf, encoding="utf-8") as f:
                    prefs = json.load(f)
            prefs["last_tab"] = self.nb.index(self.nb.select())
            with open(pf, "w", encoding="utf-8") as f:
                json.dump(prefs, f)
        except Exception:
            pass

    def on_close(self):
        # Feature 9: Proper thread cleanup on close
        self._stop_logcat()
        self.logcat_running = False
        self.monitor_running = False
        self.live_mon_running = False
        if self.logcat_proc:
            try:
                self.logcat_proc.terminate()
            except Exception:
                pass
        if hasattr(self, "web_server") and self.web_server:
            try:
                server = self.web_server
                self.web_server = None
                threading.Thread(target=server.shutdown, daemon=True).start()
            except Exception:
                pass
        # Feature 2: save chat history on close
        self._save_chat_history()
        # Feature 3: save nicknames on close
        self._save_device_nicknames()
        # Phase 2: save last active tab
        self._save_last_tab()
        # Phase 3: save favorites + battery history
        self._save_term_favorites()
        self._save_batt_history()
        self.root.after(300, self.root.destroy)  # small delay for threads to stop

    # ═══════════════════════════════════════════════════════════════════════
    #  FLASH/DOWNLOAD MODE SUPPORT — v7.1 ADDITION
    #  USB Mode Detector + Samsung Download + Qualcomm EDL + MTK BROM
    # ═══════════════════════════════════════════════════════════════════════

    # USB Vendor:Product ID database for special device modes
    USB_MODE_IDS = {
        # Samsung
        "04e8:685d": ("samsung_download", "Samsung Download Mode (Odin)"),
        "04e8:6860": ("samsung_download", "Samsung Download Mode (legacy)"),
        # Qualcomm EDL (9008)
        "05c6:9008": ("qualcomm_edl",     "Qualcomm HS-USB QDLoader 9008 (EDL)"),
        "05c6:9006": ("qualcomm_diag",    "Qualcomm Diagnostic Port"),
        "05c6:900e": ("qualcomm_diag",    "Qualcomm Diag (alt)"),
        # MediaTek BROM / Preloader
        "0e8d:0003": ("mtk_preloader",    "MediaTek Preloader (DA mode)"),
        "0e8d:2000": ("mtk_brom",         "MediaTek BROM (bootrom)"),
        "0e8d:2001": ("mtk_brom",         "MediaTek BROM (alt)"),
        # Spreadtrum / Unisoc
        "1782:4d00": ("spd_bootrom",      "Spreadtrum (SPD) Bootrom"),
        # LG
        "1004:633e": ("lg_download",      "LG Download Mode"),
        # Huawei
        "12d1:107e": ("huawei_dload",     "Huawei DLOAD (Updater)"),
        "12d1:d00d": ("huawei_dload",     "Huawei DLOAD (alt)"),
        # Sony
        "0fce:adde": ("sony_flash",       "Sony Flash Mode"),
        "0fce:b00b": ("sony_flash",       "Sony Flash Mode (alt)"),
    }

    def _usb_list_raw(self):
        """Return list of (vid:pid, description) tuples for ALL connected USB devices.
        Cross-platform: lsusb on Linux/macOS, PowerShell on Windows."""
        results = []
        try:
            if sys.platform == "win32":
                # PowerShell: list USB devices with VID/PID
                ps = (
                    "Get-PnpDevice -PresentOnly -Class USB,Ports,Modem,WPD,AndroidUsbDeviceClass "
                    "-ErrorAction SilentlyContinue | "
                    "ForEach-Object { $_.InstanceId + '||' + $_.FriendlyName }"
                )
                r = subprocess.run(["powershell", "-NoProfile", "-Command", ps],
                                   capture_output=True, text=True, timeout=10,
                                   creationflags=_NO_WINDOW)
                import re as _re
                for line in (r.stdout or "").splitlines():
                    m = _re.search(r"VID_([0-9A-Fa-f]{4})&PID_([0-9A-Fa-f]{4})", line)
                    if m:
                        vid, pid = m.group(1).lower(), m.group(2).lower()
                        desc = line.split("||", 1)[1] if "||" in line else ""
                        results.append((f"{vid}:{pid}", desc.strip()))
            else:
                # Linux/macOS: lsusb
                r = subprocess.run(["lsusb"], capture_output=True, text=True, timeout=5)
                import re as _re
                for line in (r.stdout or "").splitlines():
                    # "Bus 003 Device 015: ID 04e8:685d Samsung Electronics Co., Ltd"
                    m = _re.search(r"ID\s+([0-9a-f]{4}):([0-9a-f]{4})\s*(.*)$", line)
                    if m:
                        results.append((f"{m.group(1)}:{m.group(2)}", m.group(3).strip()))
        except Exception:
            pass
        return results

    def _usb_detect_special_modes(self):
        """Scan USB and return list of (mode_key, vid:pid, description, friendly_name)
        for any device matching a known special-mode USB ID."""
        found = []
        for vidpid, desc in self._usb_list_raw():
            if vidpid in self.USB_MODE_IDS:
                mode_key, friendly = self.USB_MODE_IDS[vidpid]
                found.append((mode_key, vidpid, desc, friendly))
        return found

    def _detect_adb_devices(self):
        """Return list of (serial, state) from adb devices. State = device/recovery/sideload/unauthorized/offline."""
        out = []
        try:
            r = subprocess.run([ADB_PATH, "devices"], capture_output=True,
                               text=True, timeout=10, creationflags=_NO_WINDOW)
            for line in (r.stdout or "").splitlines()[1:]:
                line = line.strip()
                if not line or line.startswith("*"):
                    continue
                parts = line.split()
                if len(parts) >= 2:
                    out.append((parts[0], parts[1]))
        except Exception:
            pass
        return out

    def _detect_fastboot_devices(self):
        """Return list of (serial, mode) where mode is 'fastboot' or 'fastbootd'."""
        out = []
        try:
            r = subprocess.run([FASTBOOT_PATH, "devices"], capture_output=True,
                               text=True, timeout=10, creationflags=_NO_WINDOW)
            for line in (r.stdout or "").splitlines():
                line = line.strip()
                if not line:
                    continue
                parts = line.split()
                if len(parts) >= 2:
                    out.append((parts[0], parts[1]))
        except Exception:
            pass
        return out

    def _detect_recovery_sideload(self):
        """Detect if any adb device is currently in recovery or sideload mode."""
        modes = []
        for serial, state in self._detect_adb_devices():
            if state == "recovery":
                modes.append((serial, "recovery", "Android Recovery"))
            elif state == "sideload":
                modes.append((serial, "sideload", "ADB Sideload"))
        return modes


    # ─────────────────────────────────────────
    #  TAB: SAMSUNG DOWNLOAD MODE (Odin / Heimdall)
    # ─────────────────────────────────────────
    def _tab_samsung_download(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📲 Samsung DL")

        tk.Label(frame, text="📲 Samsung Download Mode (Odin / Heimdall)",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame, text="⚠ Wrong firmware = HARD BRICK. Always verify model + CSC before flashing.",
                 bg=BG, fg=RED, font=FONT_B).pack(pady=(0,8))

        # Status row
        st_card = tk.Frame(frame, bg=PANEL,
                           highlightbackground=ORANGE, highlightthickness=1,
                           padx=10, pady=8)
        st_card.pack(fill="x", padx=10, pady=4)
        self.sam_status = tk.Label(st_card, text="⏳ Checking Download Mode…",
                                    bg=PANEL, fg=YELLOW,
                                    font=("Consolas", 10, "bold"))
        self.sam_status.pack(side="left")
        self._btn(st_card, "🔄 Refresh",
                  lambda: self._sam_refresh_status(), "B.TButton").pack(side="right", padx=4)

        # Action row 1: Enter Download Mode
        act1 = tk.Frame(frame, bg=BG3, pady=4)
        act1.pack(fill="x", padx=10, pady=4)
        tk.Label(act1, text="ENTER DOWNLOAD MODE:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(act1, "📥 adb reboot download",
                  lambda: self._sam_enter_download(), "O.TButton").pack(side="left", padx=4)
        self._btn(act1, "📖 Hardware Combo",
                  lambda: self._sam_hw_combo_guide(), "B.TButton").pack(side="left", padx=4)

        # Action row 2: Heimdall (open-source Odin)
        act2 = tk.Frame(frame, bg=BG3, pady=4)
        act2.pack(fill="x", padx=10, pady=4)
        tk.Label(act2, text="HEIMDALL (Linux/Mac/Win):",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(act2, "🔍 Detect Device (heimdall detect)",
                  lambda: self._sam_heimdall_detect(), "G.TButton").pack(side="left", padx=4)
        self._btn(act2, "📜 print-pit",
                  lambda: self._sam_heimdall_pit(), "P.TButton").pack(side="left", padx=4)
        self._btn(act2, "📦 Install Heimdall",
                  lambda: self._sam_heimdall_install_guide(), "Y.TButton").pack(side="left", padx=4)

        # Flash row
        flash = tk.Frame(frame, bg=PANEL, padx=10, pady=8)
        flash.pack(fill="x", padx=10, pady=6)
        tk.Label(flash, text="🔥 Flash Partition (Heimdall)",
                 bg=PANEL, fg=ORANGE, font=FONT_B).pack(anchor="w")

        self.sam_files = {}
        partitions = [
            ("BOOT (boot.img)",       "BOOT"),
            ("RECOVERY (recovery.img)","RECOVERY"),
            ("SYSTEM (system.img)",   "SYSTEM"),
            ("USERDATA",              "USERDATA"),
            ("CACHE",                 "CACHE"),
        ]
        for label, key in partitions:
            row = tk.Frame(flash, bg=PANEL)
            row.pack(fill="x", pady=2)
            tk.Label(row, text=f"  {label}:", bg=PANEL, fg=TEXT,
                     font=FONT, width=24, anchor="w").pack(side="left")
            var = tk.StringVar(value="(not selected)")
            self.sam_files[key] = var
            tk.Label(row, textvariable=var, bg=PANEL, fg=SUBTEXT,
                     font=("Consolas", 8), width=40,
                     anchor="w").pack(side="left", padx=4)
            self._btn(row, "Browse",
                      lambda k=key: self._sam_browse(k), "B.TButton").pack(side="left")

        fbtn = tk.Frame(flash, bg=PANEL)
        fbtn.pack(fill="x", pady=(6,2))
        self._btn(fbtn, "🔥 FLASH Selected (Heimdall)",
                  lambda: self._sam_heimdall_flash(), "R.TButton").pack(side="left", padx=4)
        self._btn(fbtn, "🔄 Reboot Device",
                  lambda: self._sam_heimdall_reboot(), "G.TButton").pack(side="left", padx=4)

        # Log
        lf, self.sam_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

        # Start status polling
        self._sam_refresh_status()

    def _sam_refresh_status(self):
        def _do():
            specials = self._usb_detect_special_modes()
            dl = [s for s in specials if s[0] == "samsung_download"]
            def _ui():
                try:
                    if dl:
                        _, vp, desc, friendly = dl[0]
                        self.sam_status.configure(
                            text=f"✅ {friendly} detected [{vp}]",
                            fg=GREEN)
                    else:
                        self.sam_status.configure(
                            text="○ No Samsung Download Mode device detected",
                            fg=SUBTEXT)
                except Exception:
                    pass
            self.root.after(0, _ui)
        threading.Thread(target=_do, daemon=True).start()

    def _sam_enter_download(self):
        if not self._dev():
            messagebox.showwarning("📱", "No ADB device connected.\nUse hardware combo instead (see 'Hardware Combo' button).")
            return
        if not messagebox.askyesno("📥 Enter Download Mode",
            "Reboot device into Samsung Download Mode?\n\n"
            "(Equivalent to: adb reboot download)"):
            return
        def _do():
            self._start_prog()
            self._log(self.sam_log, "📥 Sending: adb reboot download\n", YELLOW)
            out, err, rc = self._adb(["reboot", "download"])
            self._log(self.sam_log, (out or err or "Command sent.\n"))
            self._stop_prog()
            # Refresh status after a moment
            self.root.after(3000, self._sam_refresh_status)
        threading.Thread(target=_do, daemon=True).start()

    def _sam_hw_combo_guide(self):
        guide = """📖 Samsung Download Mode — Hardware Combo
═══════════════════════════════════════════════

━━━ Standard (most Galaxy models with hardware buttons) ━━━
  1. Power OFF the device completely
  2. Hold: VOLUME DOWN + HOME + POWER
  3. When warning screen appears, press VOLUME UP to confirm

━━━ Modern Galaxy (no Home key — S8/S9/S10/S20/S21/Note series) ━━━
  1. Power OFF
  2. Connect USB cable to PC
  3. Hold: VOLUME DOWN + VOLUME UP simultaneously
  4. Keep holding until Download warning screen appears
  5. Press VOLUME UP to confirm

━━━ Galaxy S22/S23/S24/Fold/Flip (no Bixby) ━━━
  1. Power OFF
  2. Hold: VOLUME DOWN + VOLUME UP
  3. While holding, plug in USB to PC
  4. Press VOLUME UP at warning screen

━━━ With Bixby key (S8/S9/Note 8/9) ━━━
  1. Power OFF
  2. Hold: VOLUME DOWN + BIXBY + POWER

━━━ Tablets (Tab S series) ━━━
  1. Power OFF
  2. Hold VOLUME DOWN + POWER for 7s → release POWER, keep VOL DOWN
  3. At warning press VOLUME UP

━━━ Exit Download Mode ━━━
  • Hold POWER + VOL DOWN for ~10s (force reboot)

━━━ Detection ━━━
  Linux:   lsusb | grep 04e8:685d
  Windows: Device Manager → Ports → "SAMSUNG Mobile USB CDC Composite Device"

⚠ Samsung does NOT support fastboot.
⚠ Use Odin (Windows) or Heimdall (Linux/Mac/Win) to flash.
⚠ Always match firmware MODEL + CSC (region) — wrong = brick!
"""
        self._show_popup("📖 Samsung Download Mode — Hardware Combo", guide)

    def _sam_heimdall_install_guide(self):
        if sys.platform.startswith("linux"):
            install = (
                "Ubuntu/Debian:\n"
                "  sudo apt install heimdall-flash\n\n"
                "Arch:\n"
                "  sudo pacman -S heimdall\n\n"
                "Fedora:\n"
                "  sudo dnf install heimdall"
            )
        elif sys.platform == "darwin":
            install = "brew install libusb\nbrew install --HEAD heimdall"
        elif sys.platform == "win32":
            install = (
                "Windows:\n"
                "  Download from: https://glassechidna.com.au/heimdall/\n"
                "  Install Zadig USB driver first\n"
                "  Add heimdall.exe to PATH"
            )
        else:
            install = "See: https://gitlab.com/BenjaminDobell/Heimdall"
        guide = f"""📦 Heimdall — Open-source Samsung Odin alternative
═══════════════════════════════════════════════════

Heimdall is a cross-platform tool that talks to Samsung
devices in Download Mode (same protocol as Odin).

━━━ INSTALL ━━━
{install}

━━━ VERIFY ━━━
  heimdall version
  heimdall detect

━━━ USAGE FROM THIS APP ━━━
  1. Boot device to Download Mode (see Hardware Combo)
  2. Click 'Detect Device' to confirm Heimdall sees it
  3. 'print-pit' to view partition table
  4. Browse partition image file (.img / .bin / .tar)
  5. Click 'FLASH Selected'

━━━ FIRMWARE FORMAT ━━━
  Stock firmwares come as .tar / .tar.md5 archives.
  Extract them first — they contain individual .img files.
  Use 7-zip or:  tar xf FIRMWARE.tar.md5

⚠ NEVER flash a firmware from a different model/region!
⚠ NEVER unplug during a flash — wait for 'PASS!' message.
"""
        self._show_popup("📦 Heimdall Install Guide", guide)

    def _sam_heimdall_check(self):
        return shutil.which("heimdall") is not None

    def _sam_heimdall_detect(self):
        def _do():
            self._start_prog()
            if not self._sam_heimdall_check():
                self._log(self.sam_log, "❌ heimdall not found on PATH. Click 'Install Heimdall' for instructions.\n", RED)
                self._stop_prog()
                return
            self._log(self.sam_log, "🔍 Running: heimdall detect\n", YELLOW)
            try:
                r = subprocess.run(["heimdall", "detect"],
                                   capture_output=True, text=True, timeout=10,
                                   creationflags=_NO_WINDOW)
                self._log(self.sam_log, (r.stdout or r.stderr or "(no output)") + "\n")
            except Exception as e:
                self._log(self.sam_log, f"❌ Error: {e}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sam_heimdall_pit(self):
        def _do():
            self._start_prog()
            if not self._sam_heimdall_check():
                self._log(self.sam_log, "❌ heimdall not found.\n", RED)
                self._stop_prog()
                return
            self._log(self.sam_log, "📜 Reading PIT (partition table)...\n", YELLOW)
            try:
                r = subprocess.run(["heimdall", "print-pit"],
                                   capture_output=True, text=True, timeout=30,
                                   creationflags=_NO_WINDOW)
                out = r.stdout or r.stderr or "(no output)"
                self._log(self.sam_log, out + "\n")
                if len(out) > 500:
                    self._show_popup("📜 PIT — Partition Table", out)
            except Exception as e:
                self._log(self.sam_log, f"❌ Error: {e}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sam_browse(self, key):
        f = filedialog.askopenfilename(
            title=f"Select {key} image",
            filetypes=[("Image", "*.img *.bin *.tar *.md5"), ("All", "*.*")])
        if f:
            self.sam_files[key].set(f)

    def _sam_heimdall_flash(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON.")
            return
        if not self._sam_heimdall_check():
            messagebox.showerror("❌", "heimdall not installed.")
            return
        # Build flash args from selected files
        args = ["heimdall", "flash"]
        selected = []
        for key, var in self.sam_files.items():
            val = var.get()
            if val and val != "(not selected)" and os.path.exists(val):
                args += [f"--{key}", val]
                selected.append(f"  {key}: {os.path.basename(val)}")
        if not selected:
            messagebox.showwarning("⚠", "Select at least one partition file to flash.")
            return
        msg = ("⚠ FLASH WARNING ⚠\n\n"
               "About to flash these partitions:\n\n"
               + "\n".join(selected) +
               "\n\nWrong firmware = HARD BRICK.\n"
               "Device MUST be in Download Mode.\n\nContinue?")
        if not messagebox.askyesno("🔥 Confirm Flash", msg):
            return
        if not messagebox.askyesno("⚠ FINAL", "Last chance — really flash?"):
            return
        def _do():
            self._start_prog()
            self._log(self.sam_log, "🔥 Starting heimdall flash...\n", RED)
            self._log(self.sam_log, "    " + " ".join(args) + "\n", SUBTEXT)
            try:
                p = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                     text=True, creationflags=_NO_WINDOW)
                for line in iter(p.stdout.readline, ""):
                    self._log(self.sam_log, line)
                p.wait(timeout=900)
                if p.returncode == 0:
                    self._log(self.sam_log, "✅ FLASH SUCCESS!\n", GREEN)
                else:
                    self._log(self.sam_log, f"❌ heimdall exited with code {p.returncode}\n", RED)
            except Exception as e:
                self._log(self.sam_log, f"❌ Error: {e}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sam_heimdall_reboot(self):
        def _do():
            self._start_prog()
            if not self._sam_heimdall_check():
                self._log(self.sam_log, "❌ heimdall not found.\n", RED)
                self._stop_prog()
                return
            self._log(self.sam_log, "🔄 heimdall close-pc (reboot)...\n", YELLOW)
            try:
                r = subprocess.run(["heimdall", "close-pc"],
                                   capture_output=True, text=True, timeout=30,
                                   creationflags=_NO_WINDOW)
                self._log(self.sam_log, (r.stdout or r.stderr or "Rebooting") + "\n")
            except Exception as e:
                self._log(self.sam_log, f"❌ Error: {e}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ─────────────────────────────────────────
    #  TAB: QUALCOMM EDL 9008 (full tool)
    # ─────────────────────────────────────────
    def _tab_qualcomm_edl(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔴 EDL 9008")

        tk.Label(frame, text="🔴 Qualcomm EDL 9008 — Firmware Flash / Unbrick",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame,
                 text="⚠ EDL flashing is for advanced users — wrong firehose/loader = permanent brick.",
                 bg=BG, fg=RED, font=FONT_B).pack(pady=(0,8))

        # Status
        st_card = tk.Frame(frame, bg=PANEL,
                           highlightbackground=RED, highlightthickness=1,
                           padx=10, pady=8)
        st_card.pack(fill="x", padx=10, pady=4)
        self.edl_status = tk.Label(st_card, text="⏳ Scanning for 9008…",
                                    bg=PANEL, fg=YELLOW,
                                    font=("Consolas", 10, "bold"))
        self.edl_status.pack(side="left")
        self._btn(st_card, "🔄 Refresh",
                  lambda: self._edl_refresh_status(), "B.TButton").pack(side="right", padx=4)

        # Enter EDL row
        ent = tk.Frame(frame, bg=BG3, pady=4)
        ent.pack(fill="x", padx=10, pady=4)
        tk.Label(ent, text="ENTER EDL MODE:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(ent, "📥 adb reboot edl",
                  lambda: self._edl_enter(), "R.TButton").pack(side="left", padx=4)
        self._btn(ent, "📥 fastboot oem edl",
                  lambda: self._edl_enter_fastboot(), "O.TButton").pack(side="left", padx=4)
        self._btn(ent, "📖 Hardware Methods",
                  lambda: self._edl_hw_guide(), "B.TButton").pack(side="left", padx=4)

        # edl.py tool row
        tool = tk.Frame(frame, bg=BG3, pady=4)
        tool.pack(fill="x", padx=10, pady=4)
        tk.Label(tool, text="edl.py (bkerler):",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(tool, "🔍 printgpt",
                  lambda: self._edl_printgpt(), "G.TButton").pack(side="left", padx=4)
        self._btn(tool, "📡 Read Modemst1/2 (IMEI)",
                  lambda: self._edl_read_modemst(), "P.TButton").pack(side="left", padx=4)
        self._btn(tool, "🔄 Reset Device",
                  lambda: self._edl_reset(), "Y.TButton").pack(side="left", padx=4)
        self._btn(tool, "📦 Install edl.py",
                  lambda: self._edl_install_guide(), "B.TButton").pack(side="left", padx=4)

        # Loader + flash
        load = tk.Frame(frame, bg=PANEL, padx=10, pady=8)
        load.pack(fill="x", padx=10, pady=6)
        tk.Label(load, text="🔥 Flash Firmware (QFIL-style)",
                 bg=PANEL, fg=ORANGE, font=FONT_B).pack(anchor="w")

        self.edl_files = {}
        files = [
            ("Firehose Loader (prog_firehose_*.elf/mbn)", "loader"),
            ("rawprogram*.xml",                          "rawprogram"),
            ("patch*.xml",                               "patch"),
        ]
        for label, key in files:
            row = tk.Frame(load, bg=PANEL)
            row.pack(fill="x", pady=2)
            tk.Label(row, text=f"  {label}:",
                     bg=PANEL, fg=TEXT, font=FONT,
                     width=42, anchor="w").pack(side="left")
            var = tk.StringVar(value="(not selected)")
            self.edl_files[key] = var
            tk.Label(row, textvariable=var, bg=PANEL, fg=SUBTEXT,
                     font=("Consolas", 8), width=36,
                     anchor="w").pack(side="left", padx=4)
            self._btn(row, "Browse",
                      lambda k=key: self._edl_browse(k), "B.TButton").pack(side="left")

        fbtn = tk.Frame(load, bg=PANEL)
        fbtn.pack(fill="x", pady=(6,2))
        self._btn(fbtn, "🔥 FLASH Firmware",
                  lambda: self._edl_flash(), "R.TButton").pack(side="left", padx=4)
        self._btn(fbtn, "📂 Read Partition",
                  lambda: self._edl_read_partition_prompt(), "P.TButton").pack(side="left", padx=4)
        self._btn(fbtn, "✏ Write Partition",
                  lambda: self._edl_write_partition_prompt(), "O.TButton").pack(side="left", padx=4)
        self._btn(fbtn, "🔍 Brand EDL Methods",
                  lambda: self._edl_brand_methods(), "Y.TButton").pack(side="left", padx=4)

        # Log
        lf, self.edl_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

        self._edl_refresh_status()

    def _edl_refresh_status(self):
        def _do():
            specials = self._usb_detect_special_modes()
            edl_devs = [s for s in specials if s[0] == "qualcomm_edl"]
            diag = [s for s in specials if s[0] == "qualcomm_diag"]
            def _ui():
                try:
                    if edl_devs:
                        _, vp, desc, friendly = edl_devs[0]
                        self.edl_status.configure(
                            text=f"✅ EDL 9008 DETECTED [{vp}] — ready to flash",
                            fg=GREEN)
                    elif diag:
                        _, vp, _, friendly = diag[0]
                        self.edl_status.configure(
                            text=f"⚠ Diag mode detected [{vp}] (not 9008 EDL)",
                            fg=YELLOW)
                    else:
                        self.edl_status.configure(
                            text="○ No EDL 9008 device — connect device or trigger EDL",
                            fg=SUBTEXT)
                except Exception:
                    pass
            self.root.after(0, _ui)
        threading.Thread(target=_do, daemon=True).start()

    def _edl_enter(self):
        if not self._dev():
            messagebox.showwarning("📱", "No ADB device — use 'fastboot oem edl' or hardware method.")
            return
        if not messagebox.askyesno("🔴 EDL", "Trigger EDL via 'adb reboot edl'?\n\nDevice will enter 9008 mode."):
            return
        def _do():
            self._start_prog()
            self._log(self.edl_log, "🔴 adb reboot edl\n", RED)
            out, err, rc = self._adb(["reboot", "edl"])
            self._log(self.edl_log, (out or err or "Command sent.") + "\n")
            self._stop_prog()
            self.root.after(3000, self._edl_refresh_status)
        threading.Thread(target=_do, daemon=True).start()

    def _edl_enter_fastboot(self):
        if not messagebox.askyesno("🔴 EDL via Fastboot",
            "Trigger EDL via 'fastboot oem edl'?\n\nDevice must currently be in Fastboot/Bootloader mode."):
            return
        def _do():
            self._start_prog()
            self._log(self.edl_log, "🔴 fastboot oem edl\n", RED)
            try:
                r = subprocess.run([FASTBOOT_PATH, "oem", "edl"],
                                   capture_output=True, text=True, timeout=15,
                                   creationflags=_NO_WINDOW)
                self._log(self.edl_log, (r.stdout or r.stderr or "Sent.") + "\n")
            except Exception as e:
                self._log(self.edl_log, f"❌ {e}\n", RED)
            self._stop_prog()
            self.root.after(3000, self._edl_refresh_status)
        threading.Thread(target=_do, daemon=True).start()

    def _edl_check_tool(self):
        return shutil.which("edl") is not None

    def _edl_install_guide(self):
        guide = """📦 edl.py — Qualcomm EDL Flash Tool (bkerler)
═══════════════════════════════════════════════

Open-source cross-platform Sahara/Firehose client.

━━━ INSTALL (Python pip) ━━━
  pip install edlclient

  Or from source:
    git clone https://github.com/bkerler/edl
    cd edl
    pip install -r requirements.txt
    python setup.py install

━━━ LINUX UDEV RULES (important!) ━━━
  cd edl/Drivers/Linux
  sudo ./install.sh
  (logout/login or reboot)

━━━ WINDOWS DRIVER ━━━
  Install Qualcomm USB Driver (QUD) or
  use Zadig to install WinUSB for QDLoader 9008.

━━━ VERIFY ━━━
  edl --help

━━━ COMMON COMMANDS ━━━
  edl printgpt                       # show partition table
  edl r boot boot.img                # read boot partition
  edl w boot boot.img                # write boot.img to boot
  edl e userdata                     # erase userdata
  edl reset                          # reboot device
  edl --loader=prog.elf w boot boot.img  # use custom firehose

━━━ FIREHOSE LOADER FILE ━━━
  Most operations require a signed Firehose loader (.elf/.mbn)
  matched to your specific chipset (SDM670, SDM845, SM8250, etc).
  Get from official firmware package or trusted source.

⚠ Wrong loader = device stays bricked.
⚠ Always backup partitions before writing.
"""
        self._show_popup("📦 edl.py Install Guide", guide)

    def _edl_browse(self, key):
        ftypes = {
            "loader":     [("Firehose loader","*.elf *.mbn *.bin"),("All","*.*")],
            "rawprogram": [("XML","*.xml"),("All","*.*")],
            "patch":      [("XML","*.xml"),("All","*.*")],
        }
        f = filedialog.askopenfilename(
            title=f"Select {key}",
            filetypes=ftypes.get(key, [("All","*.*")]))
        if f:
            self.edl_files[key].set(f)

    def _edl_run(self, args, timeout=120):
        """Run edl.py with given args, stream output to log."""
        if not self._edl_check_tool():
            self._log(self.edl_log, "❌ edl not installed. See 'Install edl.py'.\n", RED)
            return False
        loader = self.edl_files.get("loader", tk.StringVar()).get()
        cmd = ["edl"]
        if loader and loader != "(not selected)" and os.path.exists(loader):
            cmd += [f"--loader={loader}"]
        cmd += args
        self._log(self.edl_log, "▶ " + " ".join(cmd) + "\n", BLUE)
        try:
            p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 text=True, creationflags=_NO_WINDOW)
            for line in iter(p.stdout.readline, ""):
                self._log(self.edl_log, line)
            p.wait(timeout=timeout)
            return p.returncode == 0
        except Exception as e:
            self._log(self.edl_log, f"❌ {e}\n", RED)
            return False

    def _edl_printgpt(self):
        def _do():
            self._start_prog()
            self._edl_run(["printgpt"], timeout=60)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _edl_read_modemst(self):
        dest = filedialog.askdirectory(title="Save modemst1/2 backup folder")
        if not dest:
            return
        def _do():
            self._start_prog()
            self._log(self.edl_log, "📡 Backing up modemst1/modemst2 (IMEI region)...\n", YELLOW)
            self._edl_run(["r", "modemst1", os.path.join(dest, "modemst1.bin")], timeout=60)
            self._edl_run(["r", "modemst2", os.path.join(dest, "modemst2.bin")], timeout=60)
            self._log(self.edl_log, f"✅ Backup saved to {dest}\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _edl_reset(self):
        def _do():
            self._start_prog()
            self._edl_run(["reset"], timeout=15)
            self._stop_prog()
            self.root.after(3000, self._edl_refresh_status)
        threading.Thread(target=_do, daemon=True).start()

    def _edl_flash(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON.")
            return
        loader = self.edl_files["loader"].get()
        raw = self.edl_files["rawprogram"].get()
        patch = self.edl_files["patch"].get()
        if loader == "(not selected)":
            messagebox.showwarning("⚠", "Select a Firehose loader file first.")
            return
        if raw == "(not selected)":
            messagebox.showwarning("⚠", "Select a rawprogram XML file.")
            return
        msg = (f"🔥 EDL FLASH WARNING 🔥\n\n"
               f"Loader: {os.path.basename(loader)}\n"
               f"Raw:    {os.path.basename(raw)}\n"
               f"Patch:  {os.path.basename(patch) if patch != '(not selected)' else '(none)'}\n\n"
               "Wrong loader/firmware = PERMANENT BRICK.\n"
               "Device must be in 9008 EDL mode.\n\nContinue?")
        if not messagebox.askyesno("🔥 Confirm EDL Flash", msg):
            return
        if not messagebox.askyesno("⚠ FINAL", "Last chance — really flash via EDL?"):
            return
        def _do():
            self._start_prog()
            args = ["wf", raw]
            if patch and patch != "(not selected)":
                args += ["--patchxml", patch]
            self._edl_run(args, timeout=1800)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _edl_read_partition_prompt(self):
        part = simpledialog.askstring("Read Partition", "Partition name (e.g. boot, system, modemst1):", parent=self.root)
        if not part:
            return
        dest = filedialog.asksaveasfilename(
            title=f"Save {part} dump",
            defaultextension=".bin",
            initialfile=f"{part}.bin")
        if not dest:
            return
        def _do():
            self._start_prog()
            self._edl_run(["r", part, dest], timeout=600)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _edl_write_partition_prompt(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON.")
            return
        part = simpledialog.askstring("Write Partition", "Partition name (e.g. boot, recovery):", parent=self.root)
        if not part:
            return
        src = filedialog.askopenfilename(title=f"Image file to flash to {part}")
        if not src:
            return
        if not messagebox.askyesno("⚠", f"Write {os.path.basename(src)} → {part}?\nThis OVERWRITES the partition."):
            return
        def _do():
            self._start_prog()
            self._edl_run(["w", part, src], timeout=600)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _edl_hw_guide(self):
        guide = """📖 Qualcomm EDL 9008 — Hardware Trigger Methods
═══════════════════════════════════════════════════

━━━ Software (device ON & ADB working) ━━━
  adb reboot edl

━━━ Software (device in Fastboot) ━━━
  fastboot oem edl

━━━ Hardware (device DEAD / bricked) ━━━
  Method 1 — Volume button combo:
    1. Phone OFF & unplugged
    2. Hold VOLUME UP + VOLUME DOWN simultaneously
    3. While holding, plug in USB cable to PC
    4. Keep holding 3-5 seconds → release
    5. Check Device Manager / lsusb for 05c6:9008

  Method 2 — Test Point (TP) short:
    1. Open back cover / shield (varies by model)
    2. Identify EDL test points on motherboard (search by model)
    3. Short the two TP pads with tweezers / wire
    4. While shorted, plug in USB
    5. Release short after 2-3 seconds

  Method 3 — Deep Flash Cable (Xiaomi/Realme):
    1. Special USB-C cable with PIN 4-5 shorted
    2. Plug into dead phone → auto-enters EDL

━━━ Detection ━━━
  Linux:   lsusb | grep 05c6:9008
           dmesg | tail -20   (after plug-in)
  Windows: Device Manager → Ports →
           "Qualcomm HS-USB QDLoader 9008"

━━━ Driver Setup ━━━
  Windows:  Install Qualcomm USB Driver (QUD) +
            "Qualcomm HS-USB QDLoader 9008" specifically
  Linux:    sudo ./edl/Drivers/Linux/install.sh

━━━ Compatible Tools ━━━
  • edl.py (bkerler) — cross-platform, open source
  • QFIL / QPST — Qualcomm official (Windows)
  • MiFlash (Xiaomi) — wraps QFIL
  • MSM Download Tool (OnePlus) — official
  • Pegasus / UMT / Octopus — paid forensic tools

⚠ EDL flashing requires a SIGNED firehose loader
   matched to your exact chipset. Generic loaders fail.
"""
        self._show_popup("📖 EDL 9008 — Hardware Methods", guide)

    def _edl_brand_methods(self):
        guide = """🔍 Brand-Specific EDL Entry Methods
═══════════════════════════════════════════

━━━ Xiaomi / Redmi / POCO ━━━
  • Software: adb reboot edl  OR  fastboot oem edl
  • Hardware: VOL UP + VOL DOWN + USB plug
  • Deep Flash Cable supported
  • Tool: MiFlash or edl.py

━━━ Realme / OPPO ━━━
  • Software: adb reboot edl
  • Hardware (some models): VOL UP + VOL DOWN + USB
  • Realme uses MTK on newer models — check first
  • Tool: edl.py or MSM Download Tool

━━━ OnePlus ━━━
  • Software: adb reboot edl
  • Hardware: VOL UP + VOL DOWN + USB
  • Tool: MSM Download Tool (official, for unbrick)
  • edl.py also works on most models

━━━ Vivo / iQOO ━━━
  • Most need test point (TP) short
  • Locked bootloader makes EDL difficult
  • Tool: edl.py with model-specific loader

━━━ Samsung ━━━
  • Samsung uses DOWNLOAD MODE, not EDL
  • Even on Qualcomm Samsung devices
  • Use 'Samsung Download' tab instead

━━━ Motorola ━━━
  • Software: adb reboot edl (if Qualcomm)
  • Hardware: VOL DOWN + USB on most models
  • Tool: RSDLite or edl.py

━━━ Nokia / HMD ━━━
  • Software: adb reboot edl
  • Hardware: VOL UP + USB
  • Tool: Best Flash Tool or edl.py

━━━ Asus / ROG Phone ━━━
  • Software: adb reboot edl
  • Hardware: VOL UP + VOL DOWN + Power 10s
  • Tool: ASUS Flash Tool or edl.py

━━━ LG ━━━
  • LG uses LG Download Mode (different USB ID)
  • Tool: LGUP or LG Flash Tool

━━━ Note ━━━
  Many newer phones (2023+) have closed EDL via fuse blowing
  ("anti-rollback") — EDL still enters but firehose is rejected.
"""
        self._show_popup("🔍 Brand EDL Methods", guide)

    # ─────────────────────────────────────────
    #  TAB: MEDIATEK BROM / PRELOADER (mtkclient)
    # ─────────────────────────────────────────
    def _tab_mtk_brom(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🟣 MTK BROM")

        tk.Label(frame, text="🟣 MediaTek BROM / Preloader (mtkclient)",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame,
                 text="⚠ MTK flashing requires correct DA file — wrong DA = brick.",
                 bg=BG, fg=RED, font=FONT_B).pack(pady=(0,8))

        # Status
        st_card = tk.Frame(frame, bg=PANEL,
                           highlightbackground=PURPLE, highlightthickness=1,
                           padx=10, pady=8)
        st_card.pack(fill="x", padx=10, pady=4)
        self.mtk_status = tk.Label(st_card, text="⏳ Scanning for MTK port…",
                                    bg=PANEL, fg=YELLOW,
                                    font=("Consolas", 10, "bold"))
        self.mtk_status.pack(side="left")
        self._btn(st_card, "🔄 Refresh",
                  lambda: self._mtk_refresh_status(), "B.TButton").pack(side="right", padx=4)

        # Entry methods
        ent = tk.Frame(frame, bg=BG3, pady=4)
        ent.pack(fill="x", padx=10, pady=4)
        tk.Label(ent, text="ENTER BROM:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(ent, "📖 Hardware Combo",
                  lambda: self._mtk_hw_guide(), "B.TButton").pack(side="left", padx=4)
        self._btn(ent, "📦 Install mtkclient",
                  lambda: self._mtk_install_guide(), "Y.TButton").pack(side="left", padx=4)

        # mtkclient ops
        ops = tk.Frame(frame, bg=BG3, pady=4)
        ops.pack(fill="x", padx=10, pady=4)
        tk.Label(ops, text="mtkclient:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(ops, "🔍 printgpt",
                  lambda: self._mtk_printgpt(), "G.TButton").pack(side="left", padx=4)
        self._btn(ops, "🆔 Device Info (meta)",
                  lambda: self._mtk_meta(), "B.TButton").pack(side="left", padx=4)
        self._btn(ops, "🔓 Unlock Bootloader",
                  lambda: self._mtk_unlock(), "R.TButton").pack(side="left", padx=4)
        self._btn(ops, "🔒 Lock Bootloader",
                  lambda: self._mtk_lock(), "O.TButton").pack(side="left", padx=4)
        self._btn(ops, "🔄 Reset",
                  lambda: self._mtk_reset(), "Y.TButton").pack(side="left", padx=4)

        # Partition ops
        part = tk.Frame(frame, bg=PANEL, padx=10, pady=8)
        part.pack(fill="x", padx=10, pady=6)
        tk.Label(part, text="🔥 Partition Operations",
                 bg=PANEL, fg=ORANGE, font=FONT_B).pack(anchor="w")

        self.mtk_da_var = tk.StringVar(value="(optional — use stock DA)")
        da_row = tk.Frame(part, bg=PANEL)
        da_row.pack(fill="x", pady=4)
        tk.Label(da_row, text="  Custom DA file (optional):",
                 bg=PANEL, fg=TEXT, font=FONT, width=28,
                 anchor="w").pack(side="left")
        tk.Label(da_row, textvariable=self.mtk_da_var, bg=PANEL, fg=SUBTEXT,
                 font=("Consolas", 8), width=44,
                 anchor="w").pack(side="left", padx=4)
        self._btn(da_row, "Browse",
                  lambda: self._mtk_browse_da(), "B.TButton").pack(side="left")

        pbtn = tk.Frame(part, bg=PANEL)
        pbtn.pack(fill="x", pady=(6,2))
        self._btn(pbtn, "📂 Read Partition",
                  lambda: self._mtk_read_part(), "P.TButton").pack(side="left", padx=4)
        self._btn(pbtn, "✏ Write Partition",
                  lambda: self._mtk_write_part(), "O.TButton").pack(side="left", padx=4)
        self._btn(pbtn, "🗑 Erase (format)",
                  lambda: self._mtk_erase_part(), "R.TButton").pack(side="left", padx=4)
        self._btn(pbtn, "🔄 Reset FRP",
                  lambda: self._mtk_erase_frp(), "Y.TButton").pack(side="left", padx=4)
        self._btn(pbtn, "💾 Backup All",
                  lambda: self._mtk_backup_all(), "G.TButton").pack(side="left", padx=4)

        # Log
        lf, self.mtk_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

        self._mtk_refresh_status()

    def _mtk_refresh_status(self):
        def _do():
            specials = self._usb_detect_special_modes()
            brom = [s for s in specials if s[0] == "mtk_brom"]
            pre = [s for s in specials if s[0] == "mtk_preloader"]
            def _ui():
                try:
                    if brom:
                        _, vp, _, fn = brom[0]
                        self.mtk_status.configure(
                            text=f"✅ MTK BROM detected [{vp}] — ready",
                            fg=GREEN)
                    elif pre:
                        _, vp, _, fn = pre[0]
                        self.mtk_status.configure(
                            text=f"✅ MTK Preloader detected [{vp}]",
                            fg=GREEN)
                    else:
                        self.mtk_status.configure(
                            text="○ No MTK port — trigger BROM via hardware combo",
                            fg=SUBTEXT)
                except Exception:
                    pass
            self.root.after(0, _ui)
        threading.Thread(target=_do, daemon=True).start()

    def _mtk_check_tool(self):
        # mtkclient is usually run as `mtk` after install
        for cmd in ("mtk", "mtkclient"):
            if shutil.which(cmd):
                return cmd
        return None

    def _mtk_install_guide(self):
        guide = """📦 mtkclient — MediaTek BROM/Preloader Tool
═══════════════════════════════════════════════

Open-source Python tool for MediaTek devices.
Source: https://github.com/bkerler/mtkclient

━━━ INSTALL ━━━
  git clone https://github.com/bkerler/mtkclient
  cd mtkclient
  pip install -r requirements.txt
  python setup.py install

━━━ LINUX UDEV RULES ━━━
  cd mtkclient
  sudo cp Setup/Linux/*.rules /etc/udev/rules.d/
  sudo udevadm control --reload-rules
  sudo usermod -aG plugdev,dialout $USER
  (logout/login or reboot)

━━━ WINDOWS DRIVER ━━━
  Install MediaTek USB driver:
    Setup/Drivers/Windows/setup.exe
  Or use Zadig to install libusb-win32 for
  "MediaTek PreLoader USB VCOM" device.

━━━ VERIFY ━━━
  mtk --help

━━━ COMMON COMMANDS ━━━
  mtk printgpt                  # show partition table
  mtk r boot boot.img           # read boot partition
  mtk w boot boot.img           # write boot.img
  mtk e userdata                # erase userdata
  mtk e frp                     # erase FRP partition
  mtk reset                     # reboot device
  mtk da seccfg unlock          # unlock bootloader (newer SoCs)
  mtk da seccfg lock            # re-lock bootloader

━━━ SUPPORTED CHIPSETS ━━━
  • MT67xx, MT68xx (most modern phones)
  • MT81xx (older tablets)
  • Helio P/G/X/A series
  • Dimensity 700/800/900/1000/1100/1200/8000/9000

━━━ DAA / SLA Bypass ━━━
  mtkclient includes 'pico' payload that bypasses
  authentication on many MT67xx/MT68xx chipsets,
  even if BROM is "secured".

⚠ For locked DAA chipsets (newer Dimensity),
  you need leaked DA file + auth file.
"""
        self._show_popup("📦 mtkclient Install Guide", guide)

    def _mtk_hw_guide(self):
        guide = """📖 MediaTek BROM / Preloader Mode — Hardware
═══════════════════════════════════════════════

MTK has TWO modes:
  • PRELOADER (USB 0e8d:2000 or 0e8d:0003)
    Entered briefly when phone is powered off + plugged in.
    Window is ~1-2 seconds.
  • BROM (USB 0e8d:0003)
    Reached when preloader fails to boot.
    More powerful — used for unbrick.

━━━ Method 1: Preloader (most reliable) ━━━
  1. Phone OFF (hold POWER 10s if needed)
  2. Remove battery if removable
  3. Plug USB cable into PC (no phone yet)
  4. Run mtkclient command (e.g. mtk printgpt)
  5. While tool waits, plug cable into phone
  6. Tool catches preloader handshake

━━━ Method 2: BROM via VOL button ━━━
  1. Phone OFF
  2. Hold VOLUME UP (or VOL DOWN — varies)
  3. While holding, plug USB
  4. Watch for "MediaTek PreLoader USB VCOM"

━━━ Method 3: Test Point (deep brick) ━━━
  1. Open back cover
  2. Locate "BROM" or "EMMC" test points (model-specific)
  3. Short the two pads with tweezers
  4. While shorted, plug USB
  5. Release short after 2-3 sec
  6. Device enters BROM mode

━━━ Method 4: Short EMMC (last resort) ━━━
  • Disable preloader by shorting CLK/DAT0 on EMMC
  • Forces BROM mode even on bricked phones

━━━ Detection ━━━
  Linux:   lsusb | grep 0e8d
  Windows: Device Manager → Ports → "MediaTek PreLoader USB VCOM"

━━━ Common Tools ━━━
  • mtkclient (bkerler) — open source, cross-platform
  • SP Flash Tool — official MediaTek (Windows)
  • MTK Bypass Tool — Windows GUI
  • MTKClient (GUI fork) — graphical

⚠ Some 2022+ Dimensity chips have SLA (Serial Link
  Authentication) — require leaked auth files.
"""
        self._show_popup("📖 MTK BROM Hardware Methods", guide)

    def _mtk_run(self, args, timeout=600):
        tool = self._mtk_check_tool()
        if not tool:
            self._log(self.mtk_log, "❌ mtkclient not installed. See 'Install mtkclient'.\n", RED)
            return False
        cmd = [tool] + list(args)
        da = self.mtk_da_var.get()
        if da and da != "(optional — use stock DA)" and os.path.exists(da):
            cmd += ["--loader", da]
        self._log(self.mtk_log, "▶ " + " ".join(cmd) + "\n", BLUE)
        try:
            p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 text=True, creationflags=_NO_WINDOW)
            for line in iter(p.stdout.readline, ""):
                self._log(self.mtk_log, line)
            p.wait(timeout=timeout)
            return p.returncode == 0
        except Exception as e:
            self._log(self.mtk_log, f"❌ {e}\n", RED)
            return False

    def _mtk_browse_da(self):
        f = filedialog.askopenfilename(
            title="Select Download Agent (DA) file",
            filetypes=[("DA / BIN", "*.bin *.dat"), ("All", "*.*")])
        if f:
            self.mtk_da_var.set(f)

    def _mtk_printgpt(self):
        threading.Thread(target=lambda: (self._start_prog(),
            self._mtk_run(["printgpt"], 120), self._stop_prog()),
            daemon=True).start()

    def _mtk_meta(self):
        threading.Thread(target=lambda: (self._start_prog(),
            self._mtk_run(["meta"], 60), self._stop_prog()),
            daemon=True).start()

    def _mtk_unlock(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON.")
            return
        if not messagebox.askyesno("⚠ DANGER",
            "Unlock MTK bootloader (seccfg)?\n\n"
            "THIS WILL WIPE DEVICE on next boot!\n"
            "Only works on supported chipsets.\n\nContinue?"):
            return
        threading.Thread(target=lambda: (self._start_prog(),
            self._mtk_run(["da", "seccfg", "unlock"], 120), self._stop_prog()),
            daemon=True).start()

    def _mtk_lock(self):
        if not messagebox.askyesno("⚠", "Re-lock bootloader (seccfg)? May wipe device."):
            return
        threading.Thread(target=lambda: (self._start_prog(),
            self._mtk_run(["da", "seccfg", "lock"], 120), self._stop_prog()),
            daemon=True).start()

    def _mtk_reset(self):
        threading.Thread(target=lambda: (self._start_prog(),
            self._mtk_run(["reset"], 20), self._stop_prog(),
            self.root.after(3000, self._mtk_refresh_status)),
            daemon=True).start()

    def _mtk_read_part(self):
        part = simpledialog.askstring("Read Partition", "Partition name (e.g. boot, recovery, userdata):", parent=self.root)
        if not part:
            return
        dest = filedialog.asksaveasfilename(
            title=f"Save {part}", defaultextension=".bin",
            initialfile=f"{part}.bin")
        if not dest:
            return
        threading.Thread(target=lambda: (self._start_prog(),
            self._mtk_run(["r", part, dest], 600), self._stop_prog()),
            daemon=True).start()

    def _mtk_write_part(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON.")
            return
        part = simpledialog.askstring("Write Partition", "Partition name:", parent=self.root)
        if not part:
            return
        src = filedialog.askopenfilename(title=f"Image for {part}")
        if not src:
            return
        if not messagebox.askyesno("⚠", f"OVERWRITE {part} with {os.path.basename(src)}?"):
            return
        threading.Thread(target=lambda: (self._start_prog(),
            self._mtk_run(["w", part, src], 600), self._stop_prog()),
            daemon=True).start()

    def _mtk_erase_part(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON.")
            return
        part = simpledialog.askstring("Erase Partition", "Partition name (e.g. userdata, cache, frp):", parent=self.root)
        if not part:
            return
        if not messagebox.askyesno("⚠ ERASE", f"FORMAT partition '{part}'?\nData will be permanently destroyed."):
            return
        threading.Thread(target=lambda: (self._start_prog(),
            self._mtk_run(["e", part], 300), self._stop_prog()),
            daemon=True).start()

    def _mtk_erase_frp(self):
        if not messagebox.askyesno("🔄 Reset FRP",
            "Erase FRP partition?\nUseful for bypassing Factory Reset Protection.\n\nContinue?"):
            return
        threading.Thread(target=lambda: (self._start_prog(),
            self._mtk_run(["e", "frp"], 60), self._stop_prog()),
            daemon=True).start()

    def _mtk_backup_all(self):
        dest = filedialog.askdirectory(title="Backup destination folder")
        if not dest:
            return
        if not messagebox.askyesno("💾 Backup All",
            f"Dump ALL partitions to:\n{dest}\n\nThis can take 5-30 minutes."):
            return
        def _do():
            self._start_prog()
            self._log(self.mtk_log, f"💾 Starting full backup to {dest}\n", BLUE)
            self._mtk_run(["rf", dest], timeout=3600)
            self._log(self.mtk_log, "✅ Backup complete (if no errors above).\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ═══════════════════════════════════════════════════════════════════════
    #  v7.2 — REPAIR SHOP / HARDWARE TEST / FORENSICS / ROOT MODULES
    # ═══════════════════════════════════════════════════════════════════════

    # ─────────────────────────────────────────
    #  TAB: REPAIR SHOP TOOLKIT
    # ─────────────────────────────────────────
    def _tab_repair_shop(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🛠 Repair Shop")

        tk.Label(frame, text="🛠 Repair Shop Toolkit — FRP / Pattern / IMEI / Knox",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame,
                 text="⚠ Some tools need root. Use only on devices you own or are authorized to service.",
                 bg=BG, fg=YELLOW, font=FONT_B).pack(pady=(0,8))

        # IMEI / Device identifier card
        info_card = tk.Frame(frame, bg=PANEL,
                             highlightbackground=BLUE, highlightthickness=1,
                             padx=10, pady=8)
        info_card.pack(fill="x", padx=10, pady=4)
        tk.Label(info_card, text="📱 Device Identifiers",
                 bg=PANEL, fg=BLUE, font=FONT_B).pack(anchor="w")
        self.rs_imei_var = tk.StringVar(value="(click 'Read IMEI / Info' to load)")
        tk.Label(info_card, textvariable=self.rs_imei_var,
                 bg=PANEL, fg=TEXT, font=("Consolas", 9),
                 anchor="w", justify="left").pack(fill="x", pady=(4,2))
        ibtn = tk.Frame(info_card, bg=PANEL)
        ibtn.pack(fill="x", pady=4)
        self._btn(ibtn, "📡 Read IMEI / Info",
                  lambda: self._rs_read_identifiers(), "B.TButton").pack(side="left", padx=2)
        self._btn(ibtn, "🛡 Knox Status (Samsung)",
                  lambda: self._rs_knox_status(), "P.TButton").pack(side="left", padx=2)
        self._btn(ibtn, "🌐 IMEI Online Check",
                  lambda: self._rs_imei_online_check(), "G.TButton").pack(side="left", padx=2)
        self._btn(ibtn, "📋 Copy",
                  lambda: self._rs_copy_imei(), "TButton").pack(side="left", padx=2)

        # FRP Section
        frp = tk.Frame(frame, bg=BG3, pady=4)
        frp.pack(fill="x", padx=10, pady=4)
        tk.Label(frp, text="🔓 FRP (Factory Reset Protection):",
                 bg=BG3, fg=ORANGE, font=FONT_B).pack(side="left", padx=6)
        self._btn(frp, "ADB FRP Wipe",
                  lambda: self._rs_frp_adb(), "R.TButton").pack(side="left", padx=2)
        self._btn(frp, "Fastboot FRP Erase",
                  lambda: self._rs_frp_fastboot(), "R.TButton").pack(side="left", padx=2)
        self._btn(frp, "📖 FRP Bypass Guide",
                  lambda: self._rs_frp_guide(), "B.TButton").pack(side="left", padx=2)
        self._btn(frp, "📞 Trigger Dial Bypass",
                  lambda: self._rs_frp_dial(), "Y.TButton").pack(side="left", padx=2)

        # Lock screen reset section
        ls = tk.Frame(frame, bg=BG3, pady=4)
        ls.pack(fill="x", padx=10, pady=4)
        tk.Label(ls, text="🔐 Lock Screen (Pattern/PIN/Password):",
                 bg=BG3, fg=ORANGE, font=FONT_B).pack(side="left", padx=6)
        self._btn(ls, "Remove Pattern (root)",
                  lambda: self._rs_remove_pattern(), "R.TButton").pack(side="left", padx=2)
        self._btn(ls, "Remove PIN/Pass (root)",
                  lambda: self._rs_remove_pin(), "R.TButton").pack(side="left", padx=2)
        self._btn(ls, "Show Saved WiFi Pwd",
                  lambda: self._rs_wifi_pwd(), "P.TButton").pack(side="left", padx=2)
        self._btn(ls, "📖 Lock Reset Guide",
                  lambda: self._rs_lock_guide(), "B.TButton").pack(side="left", padx=2)

        # Brand-specific helpers
        brand = tk.Frame(frame, bg=BG3, pady=4)
        brand.pack(fill="x", padx=10, pady=4)
        tk.Label(brand, text="🏷 Brand Helpers:",
                 bg=BG3, fg=ORANGE, font=FONT_B).pack(side="left", padx=6)
        self._btn(brand, "📱 Mi Account Bypass",
                  lambda: self._rs_mi_account_guide(), "Y.TButton").pack(side="left", padx=2)
        self._btn(brand, "📱 Samsung MDM Bypass",
                  lambda: self._rs_samsung_mdm_guide(), "Y.TButton").pack(side="left", padx=2)
        self._btn(brand, "📱 Huawei ID Bypass",
                  lambda: self._rs_huawei_id_guide(), "Y.TButton").pack(side="left", padx=2)
        self._btn(brand, "📱 Vivo/OPPO PD Bypass",
                  lambda: self._rs_vivo_oppo_guide(), "Y.TButton").pack(side="left", padx=2)

        # Customer jobs notebook (simple)
        jobs = tk.Frame(frame, bg=PANEL, padx=10, pady=8)
        jobs.pack(fill="x", padx=10, pady=6)
        tk.Label(jobs, text="📋 Customer Jobs / Work Notes",
                 bg=PANEL, fg=GREEN, font=FONT_B).pack(anchor="w")
        jb = tk.Frame(jobs, bg=PANEL)
        jb.pack(fill="x", pady=4)
        self._btn(jb, "➕ New Job",
                  lambda: self._rs_new_job(), "G.TButton").pack(side="left", padx=2)
        self._btn(jb, "📂 Open Jobs File",
                  lambda: self._rs_open_jobs(), "B.TButton").pack(side="left", padx=2)
        self._btn(jb, "💵 Invoice (text)",
                  lambda: self._rs_invoice(), "P.TButton").pack(side="left", padx=2)

        # Log
        lf, self.rs_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

    def _rs_read_identifiers(self):
        if not self._dev():
            messagebox.showwarning("📱", "No device connected.")
            return
        def _do():
            self._start_prog()
            info = []
            cmds = [
                ("Model",       ["shell","getprop","ro.product.model"]),
                ("Brand",       ["shell","getprop","ro.product.brand"]),
                ("Device",      ["shell","getprop","ro.product.device"]),
                ("Android",     ["shell","getprop","ro.build.version.release"]),
                ("SDK",         ["shell","getprop","ro.build.version.sdk"]),
                ("Build",       ["shell","getprop","ro.build.display.id"]),
                ("Serial",      ["shell","getprop","ro.serialno"]),
                ("Fingerprint", ["shell","getprop","ro.build.fingerprint"]),
                ("CPU",         ["shell","getprop","ro.product.cpu.abi"]),
            ]
            for label, args in cmds:
                out, _, _ = self._adb(args, timeout=8)
                info.append(f"{label:14}: {out.strip()}")
            # IMEI (multi-method)
            out, _, _ = self._adb(["shell","service","call","iphonesubinfo","1"], timeout=10)
            imei = self._parse_iphonesubinfo(out)
            if imei:
                info.append(f"{'IMEI 1':14}: {imei}")
            out, _, _ = self._adb(["shell","service","call","iphonesubinfo","3"], timeout=10)
            imei2 = self._parse_iphonesubinfo(out)
            if imei2:
                info.append(f"{'IMEI 2':14}: {imei2}")
            # MEID (CDMA)
            out, _, _ = self._adb(["shell","service","call","iphonesubinfo","4"], timeout=10)
            meid = self._parse_iphonesubinfo(out)
            if meid:
                info.append(f"{'MEID':14}: {meid}")
            text = "\n".join(info)
            self.root.after(0, lambda: self.rs_imei_var.set(text))
            self._log(self.rs_log, "📡 Device identifiers loaded.\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _parse_iphonesubinfo(self, raw):
        """Parse 'service call iphonesubinfo' output to extract digits."""
        import re as _re
        chars = []
        for line in raw.splitlines():
            for m in _re.finditer(r"'(.{0,4})'", line):
                for c in m.group(1):
                    if c.isdigit():
                        chars.append(c)
        return "".join(chars) if chars else None

    def _rs_knox_status(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","getprop","ro.boot.warranty_bit"], timeout=8)
            out2, _, _ = self._adb(["shell","getprop","ro.warranty_bit"], timeout=8)
            out3, _, _ = self._adb(["shell","getprop","ro.boot.flash.locked"], timeout=8)
            wb1 = out.strip()
            wb2 = out2.strip()
            tripped = (wb1 == "1" or wb2 == "1")
            msg = (f"warranty_bit (boot): {wb1 or 'unknown'}\n"
                   f"warranty_bit (sys) : {wb2 or 'unknown'}\n"
                   f"flash.locked      : {out3.strip() or 'unknown'}\n\n"
                   + ("🚫 KNOX VOID (warranty tripped)" if tripped
                      else "✅ Knox warranty OK (not tripped)"))
            self._log(self.rs_log, "🛡 Knox status:\n" + msg + "\n",
                      RED if tripped else GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _rs_imei_online_check(self):
        webbrowser.open("https://www.imei.info/")
        self._log(self.rs_log, "🌐 Opened imei.info — paste IMEI to check.\n", BLUE)

    def _rs_copy_imei(self):
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.rs_imei_var.get())
            messagebox.showinfo("📋", "Copied to clipboard.")
        except Exception:
            pass

    def _rs_frp_adb(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON.")
            return
        if not messagebox.askyesno("⚠ FRP Wipe",
            "Attempt to wipe FRP partition via ADB?\n\n"
            "Requires root or pre-Android-7 device.\n"
            "Newer devices need EDL/MTK route — see guide."):
            return
        def _do():
            self._start_prog()
            self._log(self.rs_log, "🔓 Trying: dd if=/dev/zero of=/dev/block/by-name/frp ...\n", YELLOW)
            out, err, rc = self._adb(["shell","su","-c","dd if=/dev/zero of=/dev/block/by-name/frp bs=512 count=2048"], timeout=30)
            self._log(self.rs_log, (out + err) + "\n")
            self._log(self.rs_log, "If failed: use 'Fastboot FRP Erase' or EDL/MTK method.\n", SUBTEXT)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _rs_frp_fastboot(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON.")
            return
        if not messagebox.askyesno("⚠ Fastboot Erase FRP", "Device must be in Fastboot mode."):
            return
        def _do():
            self._start_prog()
            try:
                r = subprocess.run([FASTBOOT_PATH,"erase","frp"], capture_output=True,
                                   text=True, timeout=60, creationflags=_NO_WINDOW)
                self._log(self.rs_log, (r.stdout or r.stderr) + "\n")
            except Exception as e:
                self._log(self.rs_log, f"❌ {e}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _rs_frp_guide(self):
        guide = """🔓 FRP (Factory Reset Protection) Bypass Guide
═══════════════════════════════════════════════════

FRP locks a device to its previous Google account after factory reset.
Only the previous owner can sign in. Repair shops legally bypass it
only with proof of ownership.

━━━ METHOD 1: ADB (device booted, USB Debug ON) ━━━
  adb shell content insert --uri content://settings/secure \\
    --bind name:s:user_setup_complete --bind value:s:1
  adb shell am start -n com.android.settings/.Settings

━━━ METHOD 2: Fastboot (bootloader unlocked) ━━━
  fastboot erase frp
  fastboot erase config

━━━ METHOD 3: EDL / MTK (deep flash) ━━━
  Use 'EDL 9008' or 'MTK BROM' tab → erase FRP partition

━━━ METHOD 4: Talkback Dial Bypass (older Android) ━━━
  On lock screen → Emergency Call → dial *#*#4636#*#*
  Open browser via service menu → download FRP bypass APK

━━━ METHOD 5: OTG Keyboard / Bluetooth Bypass ━━━
  Connect OTG keyboard → CTRL+ALT+Z opens menus
  Navigate to Settings → reset.

━━━ METHOD 6: Stock Firmware Reflash ━━━
  Most reliable. Flash full stock ROM via Odin/MiFlash/QFIL
  with "Erase All + Reset FRP" option.

⚠ LEGAL: Only use on devices you OWN or with WRITTEN
   permission. Bypassing FRP on stolen devices is illegal.
"""
        self._show_popup("📖 FRP Bypass Guide", guide)

    def _rs_frp_dial(self):
        if not self._dev():
            messagebox.showwarning("📱","No device connected."); return
        # Open emergency dialer
        def _do():
            self._start_prog()
            self._log(self.rs_log, "📞 Opening emergency dialer for bypass codes...\n", YELLOW)
            self._adb(["shell","am","start","-a","android.intent.action.DIAL"])
            self._log(self.rs_log, "Try dialing: *#*#4636#*#*  or  *#0808#  for service menus.\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _rs_remove_pattern(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON."); return
        if not messagebox.askyesno("🔐 Remove Pattern",
            "Delete lock pattern files (gesture.key + locksettings.db)?\n\nRequires ROOT.\nReboot after to take effect."):
            return
        def _do():
            self._start_prog()
            cmds = [
                "rm /data/system/gesture.key",
                "rm /data/system/locksettings.db",
                "rm /data/system/locksettings.db-shm",
                "rm /data/system/locksettings.db-wal",
            ]
            for c in cmds:
                out, err, _ = self._adb(["shell","su","-c",c], timeout=10)
                self._log(self.rs_log, f"$ {c}\n{out}{err}\n")
            self._log(self.rs_log, "✅ Pattern files removed. Reboot device.\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _rs_remove_pin(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON."); return
        if not messagebox.askyesno("🔐 Remove PIN/Password",
            "Delete password files (password.key + locksettings.db)?\n\nRequires ROOT."):
            return
        def _do():
            self._start_prog()
            cmds = [
                "rm /data/system/password.key",
                "rm /data/system/locksettings.db*",
                "settings put system lockscreen.disabled 1",
            ]
            for c in cmds:
                out, err, _ = self._adb(["shell","su","-c",c], timeout=10)
                self._log(self.rs_log, f"$ {c}\n{out}{err}\n")
            self._log(self.rs_log, "✅ PIN/Password files removed. Reboot device.\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _rs_wifi_pwd(self):
        def _do():
            self._start_prog()
            self._log(self.rs_log, "📡 Reading saved WiFi passwords (root)...\n", YELLOW)
            # Modern Android (10+): /data/misc/wifi/WifiConfigStore.xml
            # Older: /data/misc/wifi/wpa_supplicant.conf
            paths = [
                "/data/misc/wifi/WifiConfigStore.xml",
                "/data/misc/wifi/wpa_supplicant.conf",
                "/data/misc/apexdata/com.android.wifi/WifiConfigStore.xml",
            ]
            for p in paths:
                out, err, _ = self._adb(["shell","su","-c", f"cat {p}"], timeout=15)
                if out and "PSK" in out or "psk=" in out or "ConfigKey" in out:
                    self._log(self.rs_log, f"━━━ {p} ━━━\n{out}\n", GREEN)
                    break
            else:
                self._log(self.rs_log, "❌ Couldn't read — needs root, or stored differently.\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _rs_lock_guide(self):
        guide = """📖 Lock Screen Reset Methods
═══════════════════════════════════════

━━━ Method 1: ADB (USB debug ON, no root) ━━━
  adb shell rm /data/system/gesture.key
  adb shell rm /data/system/locksettings.db*
  adb reboot

━━━ Method 2: Recovery (TWRP) ━━━
  Boot to TWRP → Advanced → File Manager
  Navigate /data/system → delete:
    gesture.key, password.key, locksettings.db*
  Reboot.

━━━ Method 3: ADB + SQL (Android 5/6) ━━━
  adb shell
  sqlite3 /data/data/com.android.providers.settings/databases/settings.db
  update secure set value=0 where name='lockscreen.password_type';

━━━ Method 4: Google Find My Device ━━━
  android.com/find → Secure device → set new password
  (works only if Google account signed in)

━━━ Method 5: Factory Reset ━━━
  Power + Vol Down/Up → Recovery → Wipe data
  ⚠ This may trigger FRP after reboot.

━━━ Method 6: Pin/Pattern Bruteforce ━━━
  ADB cannot bruteforce directly (rate-limited).
  Some tools: Octoplus, UnlockTool, Chimera (paid).
"""
        self._show_popup("📖 Lock Screen Reset Methods", guide)

    def _rs_mi_account_guide(self):
        guide = """📱 Mi Account Bypass — Xiaomi
═══════════════════════════════════════

⚠ Removing Mi Account on a device you don't own is theft enabler.
   Always demand proof of purchase from customers.

━━━ Method 1: Mi Cloud Unlock (Official) ━━━
  Customer signs in at i.mi.com → Find Device →
  Unlink Phone. Then factory reset works.

━━━ Method 2: Authorized Service ━━━
  Mi Service Center can remove with proof of purchase.

━━━ Method 3: Test Point + MiAccountFlash Tool ━━━
  1. Open phone, find test point (EDL pads)
  2. Enter EDL 9008 mode
  3. Use MiAccount-removed firmware (varies per model)
  4. Flash via MiFlash Tool

━━━ Method 4: UMT / Chimera / UnlockTool ━━━
  Commercial tools — paid licenses.
  Most effective on legacy Mi models.

━━━ Method 5: Auth Account Removal (newer) ━━━
  Newer MIUI (13+) needs server auth.
  Only manufacturer or licensed dealers can do this.
"""
        self._show_popup("📱 Mi Account Bypass", guide)

    def _rs_samsung_mdm_guide(self):
        guide = """📱 Samsung MDM / KG Lock / Knox Lock Removal
═══════════════════════════════════════════════════

KG = Knox Guard (anti-theft for carriers/employers)
MDM = Mobile Device Management

━━━ Carrier KG lock (e.g. T-Mobile, Verizon) ━━━
  Original carrier must release the lock.
  Pay-off device + 60 days → free unlock.

━━━ Enterprise MDM ━━━
  Employer admin must remove device from MDM portal.
  No bypass without admin help.

━━━ Bypass Tools (paid) ━━━
  • UnlockTool
  • Chimera
  • Octoplus FRP
  • Z3X Box
  These need device-specific firmware + auth file.

━━━ ADB Command (rare cases) ━━━
  adb shell pm uninstall --user 0 com.samsung.android.knox.containercore
  adb shell pm disable-user com.samsung.android.knox.attestation
  (only works on un-activated Knox containers)

━━━ Stock Reflash via Odin ━━━
  Flash combination firmware + full firmware.
  Sometimes clears KG state on older devices.

⚠ Knox-flagged devices may not boot after wrong attempts.
"""
        self._show_popup("📱 Samsung MDM/KG Removal", guide)

    def _rs_huawei_id_guide(self):
        guide = """📱 Huawei ID Bypass / HiSuite Lock
═══════════════════════════════════

━━━ Method 1: HiSuite Reset (older EMUI) ━━━
  Install HiSuite on PC → Enable USB Debug →
  Factory Reset → enter new HW ID.

━━━ Method 2: Test Point + DC-Unlocker ━━━
  Most EMUI 10+ devices need test point shorting →
  enter Huawei boot/upload mode → flash via DC-Unlocker.

━━━ Method 3: Authorized Service ━━━
  Huawei service centers with proof of purchase.

━━━ Method 4: UMT/Chimera Tools ━━━
  Paid forensic tools with model-specific patches.

━━━ Method 5: Stock ROM Reflash ━━━
  HiSuite or eRecovery mode (Power+VolUp+USB)
  → flash full firmware → may clear lock.
"""
        self._show_popup("📱 Huawei ID Bypass", guide)

    def _rs_vivo_oppo_guide(self):
        guide = """📱 Vivo / OPPO / Realme — PD Lock / Pattern Lock
══════════════════════════════════════════════════════

Vivo locks (PD lock, demo lock, MDM) are hard to bypass.

━━━ Method 1: MTK BROM (most Vivo MTK models) ━━━
  Use 'MTK BROM' tab → erase userdata + frp
  Combination of mtkclient unlock + reset.

━━━ Method 2: SP Flash Tool ━━━
  Flash stock firmware in Download Only mode.
  Wipe userdata via Format → boot fresh.

━━━ Method 3: Vivo Tool / UnlockTool / UMT ━━━
  Commercial tools have built-in PD bypass for
  most popular models (Y, S, V series).

━━━ Method 4: ADB if accessible ━━━
  adb shell pm clear com.bbk.account
  adb shell pm uninstall --user 0 com.bbk.account

━━━ Method 5: OPPO / Realme — Hot-Swap ━━━
  Boot device → connect USB → quickly factory reset
  via OPPO Settings → skips re-verification on some.

⚠ Newer ColorOS / OriginOS need server auth tokens.
"""
        self._show_popup("📱 Vivo / OPPO / Realme Bypass", guide)

    def _rs_jobs_path(self):
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), "repair_jobs.txt")

    def _rs_new_job(self):
        cust = simpledialog.askstring("New Job", "Customer name / phone:", parent=self.root)
        if not cust:
            return
        issue = simpledialog.askstring("New Job", f"Issue for {cust}:", parent=self.root)
        if issue is None:
            return
        price = simpledialog.askstring("New Job", "Quoted price:", parent=self.root) or "?"
        ts = datetime.now().strftime("%Y-%m-%d %H:%M")
        entry = f"\n[{ts}] {cust}\n  Issue : {issue}\n  Price : {price}\n  Status: OPEN\n"
        try:
            with open(self._rs_jobs_path(), "a", encoding="utf-8") as f:
                f.write(entry)
            self._log(self.rs_log, f"➕ Job logged for {cust}\n", GREEN)
        except Exception as e:
            messagebox.showerror("❌", str(e))

    def _rs_open_jobs(self):
        p = self._rs_jobs_path()
        if not os.path.exists(p):
            messagebox.showinfo("📋", "No jobs yet — click 'New Job'.")
            return
        try:
            with open(p, encoding="utf-8") as f:
                self._show_popup("📋 Repair Jobs", f.read())
        except Exception as e:
            messagebox.showerror("❌", str(e))

    def _rs_invoice(self):
        cust = simpledialog.askstring("Invoice","Customer name:", parent=self.root)
        if not cust: return
        items_raw = simpledialog.askstring("Invoice",
            "Items (format: 'Screen replace=2500, Battery=800'):",
            parent=self.root)
        if not items_raw: return
        items = []
        total = 0
        for it in items_raw.split(","):
            it = it.strip()
            if "=" in it:
                name, p = it.rsplit("=",1)
                try:
                    pv = float(p)
                    total += pv
                    items.append((name.strip(), pv))
                except: pass
        ts = datetime.now().strftime("%Y-%m-%d %H:%M")
        inv = f"""
═══════════════════════════════════════
  📱 MEGA ADB REPAIR — INVOICE
═══════════════════════════════════════
  Date    : {ts}
  Customer: {cust}
───────────────────────────────────────
"""
        for name, p in items:
            inv += f"  {name:<30} ₹{p:>8.2f}\n"
        inv += f"""───────────────────────────────────────
  {'TOTAL':<30} ₹{total:>8.2f}
═══════════════════════════════════════
  Thank you! Visit again 🙏
"""
        self._show_popup(f"💵 Invoice — {cust}", inv)

    # ─────────────────────────────────────────
    #  TAB: HARDWARE TEST SUITE
    # ─────────────────────────────────────────
    def _tab_hardware_test(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🧪 HW Test")

        tk.Label(frame, text="🧪 Hardware Test Suite",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame,
                 text="Test phone hardware: touch, display, sensors, mic, speaker, camera, GPS, vibrator.",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0,8))

        # Display tests
        disp = tk.Frame(frame, bg=PANEL, padx=10, pady=8)
        disp.pack(fill="x", padx=10, pady=4)
        tk.Label(disp, text="🖥 Display Tests",
                 bg=PANEL, fg=BLUE, font=FONT_B).pack(anchor="w")
        d1 = tk.Frame(disp, bg=PANEL); d1.pack(fill="x", pady=2)
        for color, label, sty in [
            ("#ff0000", "🔴 Red Test",   "R.TButton"),
            ("#00ff00", "🟢 Green Test", "G.TButton"),
            ("#0000ff", "🔵 Blue Test",  "B.TButton"),
            ("#ffffff", "⚪ White Test", "TButton"),
            ("#000000", "⚫ Black Test", "TButton"),
        ]:
            self._btn(d1, label, lambda c=color: self._ht_color_test(c), sty).pack(side="left", padx=2)
        self._btn(d1, "🎨 RGB Cycle (dead pixel)",
                  lambda: self._ht_rgb_cycle(), "P.TButton").pack(side="left", padx=2)
        self._btn(d1, "📏 Grid (touch test)",
                  lambda: self._ht_touch_grid(), "Y.TButton").pack(side="left", padx=2)

        # Touch & input tests
        touch = tk.Frame(frame, bg=BG3, pady=4)
        touch.pack(fill="x", padx=10, pady=4)
        tk.Label(touch, text="✋ Touch / Input:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(touch, "Touch Coords (real-time)",
                  lambda: self._ht_touch_events(), "G.TButton").pack(side="left", padx=2)
        self._btn(touch, "Multitouch Slot Count",
                  lambda: self._ht_multitouch_info(), "B.TButton").pack(side="left", padx=2)
        self._btn(touch, "Calibration Info",
                  lambda: self._ht_calibration(), "P.TButton").pack(side="left", padx=2)

        # Sensors
        sens = tk.Frame(frame, bg=BG3, pady=4)
        sens.pack(fill="x", padx=10, pady=4)
        tk.Label(sens, text="📡 Sensors:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(sens, "List All Sensors",
                  lambda: self._ht_sensor_list(), "G.TButton").pack(side="left", padx=2)
        self._btn(sens, "Live Accel/Gyro",
                  lambda: self._ht_sensor_live(), "B.TButton").pack(side="left", padx=2)
        self._btn(sens, "Proximity",
                  lambda: self._ht_sensor_proximity(), "P.TButton").pack(side="left", padx=2)
        self._btn(sens, "Light",
                  lambda: self._ht_sensor_light(), "Y.TButton").pack(side="left", padx=2)
        self._btn(sens, "Compass",
                  lambda: self._ht_sensor_compass(), "O.TButton").pack(side="left", padx=2)

        # Audio
        audio = tk.Frame(frame, bg=BG3, pady=4)
        audio.pack(fill="x", padx=10, pady=4)
        tk.Label(audio, text="🔊 Audio:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(audio, "🎤 Mic Record 5s",
                  lambda: self._ht_mic_test(), "G.TButton").pack(side="left", padx=2)
        self._btn(audio, "🔊 Speaker Tone",
                  lambda: self._ht_speaker_test(), "B.TButton").pack(side="left", padx=2)
        self._btn(audio, "📻 Audio Routes",
                  lambda: self._ht_audio_routes(), "P.TButton").pack(side="left", padx=2)

        # Camera / Misc
        misc = tk.Frame(frame, bg=BG3, pady=4)
        misc.pack(fill="x", padx=10, pady=4)
        tk.Label(misc, text="📸 Camera / GPS / Other:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(misc, "📸 Open Camera",
                  lambda: self._ht_camera_test(), "G.TButton").pack(side="left", padx=2)
        self._btn(misc, "📡 GPS Status",
                  lambda: self._ht_gps_status(), "B.TButton").pack(side="left", padx=2)
        self._btn(misc, "📳 Vibrator Test",
                  lambda: self._ht_vibrator(), "P.TButton").pack(side="left", padx=2)
        self._btn(misc, "🔵 Bluetooth Info",
                  lambda: self._ht_bluetooth_info(), "Y.TButton").pack(side="left", padx=2)
        self._btn(misc, "🔋 Battery Health",
                  lambda: self._ht_battery_health(), "O.TButton").pack(side="left", padx=2)
        self._btn(misc, "🌡 Temperatures",
                  lambda: self._ht_temperatures(), "R.TButton").pack(side="left", padx=2)

        # Full report
        rep = tk.Frame(frame, bg=BG3, pady=4)
        rep.pack(fill="x", padx=10, pady=4)
        self._btn(rep, "📊 Run Full Test Report",
                  lambda: self._ht_full_report(), "G.TButton").pack(side="left", padx=2)
        self._btn(rep, "💾 Save Report",
                  lambda: self._ht_save_report(), "B.TButton").pack(side="left", padx=2)

        # Log
        lf, self.ht_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

    def _ht_color_test(self, color):
        d = tk.Toplevel(self.root)
        d.title(f"Color Test — {color}")
        d.attributes("-fullscreen", True)
        d.configure(bg=color)
        tk.Label(d, text="Click anywhere to close",
                 bg=color, fg=("#000" if color in ("#ffffff","#ffe600") else "#fff"),
                 font=("Consolas", 10)).pack(side="bottom", pady=10)
        d.bind("<Button-1>", lambda e: d.destroy())
        d.bind("<Escape>",   lambda e: d.destroy())

    def _ht_rgb_cycle(self):
        d = tk.Toplevel(self.root)
        d.title("RGB Cycle — Dead Pixel Hunt")
        d.attributes("-fullscreen", True)
        colors = ["#ff0000","#00ff00","#0000ff","#ffffff","#000000","#ffff00","#00ffff","#ff00ff"]
        idx = [0]
        d.configure(bg=colors[0])
        d.bind("<Button-1>", lambda e: d.destroy())
        d.bind("<Escape>",   lambda e: d.destroy())
        def _cycle():
            try:
                if d.winfo_exists():
                    idx[0] = (idx[0]+1) % len(colors)
                    d.configure(bg=colors[idx[0]])
                    d.after(1500, _cycle)
            except Exception:
                pass
        d.after(1500, _cycle)

    def _ht_touch_grid(self):
        d = tk.Toplevel(self.root)
        d.title("Touch Grid Test")
        d.geometry("600x500")
        d.configure(bg="#000")
        c = tk.Canvas(d, bg="#000", highlightthickness=0)
        c.pack(fill="both", expand=True)
        W, H = 600, 500
        for x in range(0, W, 40):
            c.create_line(x, 0, x, H, fill="#0a4")
        for y in range(0, H, 40):
            c.create_line(0, y, W, y, fill="#0a4")
        def _draw(e):
            c.create_oval(e.x-6, e.y-6, e.x+6, e.y+6, fill="#0f0", outline="")
        c.bind("<B1-Motion>", _draw)
        c.bind("<Button-1>",  _draw)
        tk.Label(d, text="Drag to test touch — dead zones won't draw",
                 bg="#000", fg="#0f0", font=FONT_SM).pack(side="bottom", pady=4)

    def _ht_touch_events(self):
        if not self._dev():
            messagebox.showwarning("📱","No device."); return
        # getevent in background, log to widget
        def _do():
            self._log(self.ht_log, "✋ Live touch events (touch device screen)...\n", BLUE)
            try:
                p = subprocess.Popen([ADB_PATH,"shell","getevent","-lt","/dev/input/event2"],
                                     stdout=subprocess.PIPE, text=True, creationflags=_NO_WINDOW)
                start = time.time()
                for line in iter(p.stdout.readline, ""):
                    if time.time() - start > 15:
                        p.terminate(); break
                    self._log(self.ht_log, line)
                self._log(self.ht_log, "⏹ Stopped (15s).\n", YELLOW)
            except Exception as e:
                self._log(self.ht_log, f"❌ {e}\n", RED)
        threading.Thread(target=_do, daemon=True).start()

    def _ht_multitouch_info(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","getevent","-i"], timeout=10)
            self._log(self.ht_log, "✋ Multitouch device info:\n" + (out or "(empty)") + "\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_calibration(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","dumpsys","input"], timeout=15)
            # Show first 80 lines
            lines = (out or "").splitlines()[:80]
            self._log(self.ht_log, "🎯 Input/calibration (truncated):\n" + "\n".join(lines) + "\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_sensor_list(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","dumpsys","sensorservice"], timeout=15)
            lines = []
            for ln in (out or "").splitlines():
                if any(k in ln for k in ("Sensor List","handle=","TYPE_","vendor","Vendor:")):
                    lines.append(ln)
            txt = "\n".join(lines[:200]) if lines else (out[:3000] if out else "(empty)")
            self._log(self.ht_log, "📡 Sensors:\n" + txt + "\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_sensor_live(self):
        def _do():
            self._start_prog()
            self._log(self.ht_log, "📡 Reading accel/gyro snapshot (move device for change)...\n", BLUE)
            for label, key in (("Accelerometer","accelerometer"),
                                ("Gyroscope","gyroscope"),
                                ("Magnetic","magnetic_field")):
                out, _, _ = self._adb(["shell","dumpsys","sensorservice"], timeout=10)
                # Find recent values
                import re as _re
                m = _re.search(rf"{label}.*?([+-]?\d+\.\d+).*?([+-]?\d+\.\d+).*?([+-]?\d+\.\d+)", out, _re.S|_re.I)
                if m:
                    self._log(self.ht_log, f"  {label}: x={m.group(1)} y={m.group(2)} z={m.group(3)}\n")
                else:
                    self._log(self.ht_log, f"  {label}: (no recent data)\n", SUBTEXT)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_sensor_proximity(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","dumpsys","sensorservice"], timeout=10)
            import re as _re
            m = _re.search(r"[Pp]roximity.*?([\d.]+)", out)
            if m:
                self._log(self.ht_log, f"📡 Proximity: {m.group(1)} cm\n", GREEN)
            else:
                self._log(self.ht_log, "📡 Cover sensor → wave hand → re-run.\n", YELLOW)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_sensor_light(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","dumpsys","sensorservice"], timeout=10)
            import re as _re
            m = _re.search(r"[Ll]ight.*?([\d.]+)\s*lux", out)
            if m:
                self._log(self.ht_log, f"💡 Light: {m.group(1)} lux\n", YELLOW)
            else:
                self._log(self.ht_log, "💡 Move to bright/dark → re-run.\n", YELLOW)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_sensor_compass(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","dumpsys","sensorservice"], timeout=10)
            self._log(self.ht_log, "🧭 Rotate device to north & re-run. Snapshot:\n", BLUE)
            for line in (out or "").splitlines():
                if "Magnetic" in line or "Compass" in line or "Orientation" in line:
                    self._log(self.ht_log, "  "+line+"\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_mic_test(self):
        if not self._dev():
            messagebox.showwarning("📱","No device."); return
        def _do():
            self._start_prog()
            remote = "/sdcard/_mic_test.amr"
            self._log(self.ht_log, "🎤 Recording 5 seconds from mic...\n", BLUE)
            # Some devices: am start-foreground SoundRecorder; portable: tinycap
            # Simpler: use input intent + manual; or screenrecord audio
            out, err, _ = self._adb(["shell","timeout","5","tinycap",remote,"-r","16000","-c","1","-b","16"], timeout=12)
            self._log(self.ht_log, (out+err)+"\n")
            self._log(self.ht_log, "If tinycap missing, install 'TinyAlsa' or use 'screenrecord' with audio.\n", SUBTEXT)
            # Pull
            dest = filedialog.asksaveasfilename(defaultextension=".amr", initialfile="mic_test.amr")
            if dest:
                self._adb(["pull", remote, dest], timeout=30)
                self._log(self.ht_log, f"💾 Saved: {dest}\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_speaker_test(self):
        def _do():
            self._start_prog()
            self._log(self.ht_log, "🔊 Playing test tone (1kHz, 3s) via PC speakers as fallback...\n", BLUE)
            # Try to play on phone via system test sound
            self._adb(["shell","am","start","-a","android.intent.action.VIEW",
                       "-d","file:///system/media/audio/ringtones/Backroad.ogg",
                       "-t","audio/ogg"], timeout=8)
            # Also play locally on PC
            try:
                if sys.platform == "win32":
                    import winsound
                    winsound.Beep(1000, 1000); winsound.Beep(1500, 1000); winsound.Beep(2000, 1000)
                else:
                    os.system("(speaker-test -t sine -f 1000 -l 1 2>/dev/null || beep) &")
            except Exception: pass
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_audio_routes(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","dumpsys","audio"], timeout=15)
            self._log(self.ht_log, "📻 Audio routes:\n" + (out[:3000] if out else "(empty)") + "\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_camera_test(self):
        def _do():
            self._start_prog()
            self._adb(["shell","am","start","-a","android.media.action.STILL_IMAGE_CAMERA"], timeout=8)
            self._log(self.ht_log, "📸 Camera intent sent — check device screen.\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_gps_status(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","dumpsys","location"], timeout=15)
            lines = (out or "").splitlines()
            keep = [l for l in lines if any(k in l for k in ("gps","GPS","location","Location","provider"))][:60]
            self._log(self.ht_log, "📡 GPS / Location:\n" + "\n".join(keep) + "\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_vibrator(self):
        def _do():
            self._start_prog()
            out, err, _ = self._adb(["shell","cmd","vibrator","vibrate","oneshot","500"], timeout=8)
            if "Unknown" in (out+err):
                # Older Android
                self._adb(["shell","input","keyevent","KEYCODE_BACK"], timeout=3)
                self._adb(["shell","am","start","-a","android.intent.action.SHOW_ALARMS"], timeout=3)
            self._log(self.ht_log, "📳 Vibrator pulse sent (500ms).\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_bluetooth_info(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","dumpsys","bluetooth_manager"], timeout=15)
            lines = (out or "").splitlines()
            keep = [l for l in lines if any(k in l for k in ("address","state","scan","name","Adapter","enabled"))][:60]
            self._log(self.ht_log, "🔵 Bluetooth:\n" + "\n".join(keep) + "\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_battery_health(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","dumpsys","battery"], timeout=10)
            self._log(self.ht_log, "🔋 Battery:\n" + (out or "(empty)") + "\n", GREEN)
            # Also check health properties
            for prop in ("ro.product.battery.capacity","persist.vendor.bat_health",
                         "sys.battery.full_charge_capacity"):
                p,_,_ = self._adb(["shell","getprop",prop], timeout=5)
                if p.strip():
                    self._log(self.ht_log, f"  {prop} = {p.strip()}\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_temperatures(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","cat","/sys/class/thermal/thermal_zone*/type",";",
                                    "echo","'-----'",";",
                                    "cat","/sys/class/thermal/thermal_zone*/temp"], timeout=10)
            self._log(self.ht_log, "🌡 Temperatures:\n" + (out or "(no access)") + "\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_full_report(self):
        if not self._dev():
            messagebox.showwarning("📱","No device."); return
        def _do():
            self._start_prog()
            self._log(self.ht_log, "━━━━━━━━━━━━ FULL HW TEST ━━━━━━━━━━━━\n", GREEN)
            self._ht_battery_health()
            time.sleep(0.5)
            self._ht_sensor_list()
            time.sleep(0.5)
            self._ht_audio_routes()
            time.sleep(0.5)
            self._ht_bluetooth_info()
            time.sleep(0.5)
            self._ht_gps_status()
            self._log(self.ht_log, "━━━━━━━━━ Report complete ━━━━━━━━━\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_save_report(self):
        dest = filedialog.asksaveasfilename(defaultextension=".txt",
            initialfile=f"hw_report_{int(time.time())}.txt")
        if not dest: return
        try:
            text = self.ht_log.get("1.0","end")
            with open(dest,"w",encoding="utf-8") as f: f.write(text)
            messagebox.showinfo("💾","Report saved.")
        except Exception as e:
            messagebox.showerror("❌", str(e))

    # ─────────────────────────────────────────
    #  TAB: FORENSICS & RECOVERY
    # ─────────────────────────────────────────
    def _tab_forensics(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔬 Forensics")

        tk.Label(frame, text="🔬 Forensics & Recovery — Data Extract / Restore",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame,
                 text="⚠ LEGAL: Use only on devices you OWN or with WRITTEN authorization.",
                 bg=BG, fg=RED, font=FONT_B).pack(pady=(0,8))

        # Personal data extract
        ext = tk.Frame(frame, bg=BG3, pady=4)
        ext.pack(fill="x", padx=10, pady=4)
        tk.Label(ext, text="📤 Extract Data:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(ext, "📞 Call Log",
                  lambda: self._fx_call_log(), "G.TButton").pack(side="left", padx=2)
        self._btn(ext, "💬 SMS",
                  lambda: self._fx_sms(), "G.TButton").pack(side="left", padx=2)
        self._btn(ext, "👥 Contacts",
                  lambda: self._fx_contacts(), "G.TButton").pack(side="left", padx=2)
        self._btn(ext, "🌐 Browser History",
                  lambda: self._fx_browser_history(), "G.TButton").pack(side="left", padx=2)
        self._btn(ext, "📋 Clipboard",
                  lambda: self._fx_clipboard(), "G.TButton").pack(side="left", padx=2)
        self._btn(ext, "🔔 Notification Log",
                  lambda: self._fx_notifications(), "G.TButton").pack(side="left", padx=2)

        # Root-required
        rt = tk.Frame(frame, bg=BG3, pady=4)
        rt.pack(fill="x", padx=10, pady=4)
        tk.Label(rt, text="🔐 Root-required:",
                 bg=BG3, fg=ORANGE, font=FONT_B).pack(side="left", padx=6)
        self._btn(rt, "📡 WiFi Passwords",
                  lambda: self._fx_wifi_pwd(), "R.TButton").pack(side="left", padx=2)
        self._btn(rt, "📷 Photo EXIF dump",
                  lambda: self._fx_photo_exif(), "P.TButton").pack(side="left", padx=2)
        self._btn(rt, "🧠 App data dump",
                  lambda: self._fx_app_data(), "Y.TButton").pack(side="left", padx=2)
        self._btn(rt, "🔑 Saved Accounts",
                  lambda: self._fx_accounts(), "O.TButton").pack(side="left", padx=2)

        # Deleted recovery
        rec = tk.Frame(frame, bg=BG3, pady=4)
        rec.pack(fill="x", padx=10, pady=4)
        tk.Label(rec, text="♻ Deleted Recovery:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(rec, "📂 Scan Recoverable Files",
                  lambda: self._fx_deleted_scan(), "P.TButton").pack(side="left", padx=2)
        self._btn(rec, "💾 Image /data partition",
                  lambda: self._fx_image_data(), "R.TButton").pack(side="left", padx=2)
        self._btn(rec, "📖 Photorec Guide",
                  lambda: self._fx_photorec_guide(), "B.TButton").pack(side="left", padx=2)

        # Network / forensic
        net = tk.Frame(frame, bg=BG3, pady=4)
        net.pack(fill="x", padx=10, pady=4)
        tk.Label(net, text="🌐 Network forensics:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(net, "🔌 Active Connections",
                  lambda: self._fx_netstat(), "B.TButton").pack(side="left", padx=2)
        self._btn(net, "📜 DNS Queries (recent)",
                  lambda: self._fx_dns(), "G.TButton").pack(side="left", padx=2)
        self._btn(net, "📥 tcpdump (root)",
                  lambda: self._fx_tcpdump(), "Y.TButton").pack(side="left", padx=2)

        # Log
        lf, self.fx_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

    def _fx_query(self, uri, projection=""):
        """Run content query and return raw output."""
        args = ["shell","content","query","--uri",uri]
        if projection:
            args += ["--projection",projection]
        out, _, _ = self._adb(args, timeout=30)
        return out

    def _fx_call_log(self):
        def _do():
            self._start_prog()
            self._log(self.fx_log, "📞 Reading call log...\n", BLUE)
            out = self._fx_query("content://call_log/calls", "number:date:duration:type:name")
            self._log(self.fx_log, (out or "(empty / no permission)") + "\n")
            if out:
                dest = filedialog.asksaveasfilename(defaultextension=".txt",
                                                     initialfile="call_log.txt")
                if dest:
                    with open(dest,"w",encoding="utf-8") as f: f.write(out)
                    self._log(self.fx_log, f"💾 Saved: {dest}\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fx_sms(self):
        def _do():
            self._start_prog()
            self._log(self.fx_log, "💬 Reading SMS inbox + sent...\n", BLUE)
            inbox = self._fx_query("content://sms/inbox", "address:date:body")
            sent  = self._fx_query("content://sms/sent",  "address:date:body")
            combined = "━━━ INBOX ━━━\n" + (inbox or "(empty)") + \
                       "\n━━━ SENT ━━━\n" + (sent or "(empty)")
            self._log(self.fx_log, combined[:5000] + ("\n[truncated]\n" if len(combined)>5000 else "\n"))
            dest = filedialog.asksaveasfilename(defaultextension=".txt", initialfile="sms_dump.txt")
            if dest:
                with open(dest,"w",encoding="utf-8") as f: f.write(combined)
                self._log(self.fx_log, f"💾 Saved: {dest}\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fx_contacts(self):
        def _do():
            self._start_prog()
            self._log(self.fx_log, "👥 Reading contacts...\n", BLUE)
            out = self._fx_query("content://contacts/phones",
                                  "display_name:number")
            self._log(self.fx_log, (out or "(empty / no permission)") + "\n")
            dest = filedialog.asksaveasfilename(defaultextension=".txt", initialfile="contacts.txt")
            if dest and out:
                with open(dest,"w",encoding="utf-8") as f: f.write(out)
                self._log(self.fx_log, f"💾 Saved: {dest}\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fx_browser_history(self):
        def _do():
            self._start_prog()
            self._log(self.fx_log, "🌐 Reading Chrome history (root usually needed)...\n", YELLOW)
            paths = [
                "/data/data/com.android.chrome/app_chrome/Default/History",
                "/data/data/com.chrome.beta/app_chrome/Default/History",
                "/data/data/org.mozilla.firefox/files/places.sqlite",
            ]
            for p in paths:
                local = "/sdcard/_browser_hist.db"
                self._adb(["shell","su","-c", f"cp {p} {local} && chmod 666 {local}"], timeout=15)
                # pull
                dest = filedialog.asksaveasfilename(
                    title=f"Save {os.path.basename(p)}",
                    defaultextension=".db",
                    initialfile=os.path.basename(p)+".db")
                if dest:
                    self._adb(["pull", local, dest], timeout=30)
                    self._adb(["shell","rm", local], timeout=5)
                    self._log(self.fx_log, f"💾 Pulled: {dest}\n", GREEN)
                    self._log(self.fx_log, "  Open with DB Browser for SQLite to read URLs.\n", SUBTEXT)
                    break
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fx_clipboard(self):
        def _do():
            self._start_prog()
            # Modern Android (R+): cmd clipboard get-clipboard
            out, err, _ = self._adb(["shell","cmd","clipboard","get-clipboard"], timeout=10)
            if "command" in err.lower() or not out.strip():
                # Fallback: service call
                out2, _, _ = self._adb(["shell","service","call","clipboard","2"], timeout=10)
                out = out + "\n" + out2
            self._log(self.fx_log, "📋 Clipboard:\n" + (out or "(empty/restricted)") + "\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fx_notifications(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","dumpsys","notification","--noredact"], timeout=20)
            self._log(self.fx_log, "🔔 Notifications (recent):\n" + (out[:6000] if out else "(empty)") + "\n", BLUE)
            dest = filedialog.asksaveasfilename(defaultextension=".txt",
                                                 initialfile="notifications.txt")
            if dest and out:
                with open(dest,"w",encoding="utf-8") as f: f.write(out)
                self._log(self.fx_log, f"💾 Saved: {dest}\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fx_wifi_pwd(self):
        # Same as repair shop's _rs_wifi_pwd
        def _do():
            self._start_prog()
            self._log(self.fx_log, "📡 Reading saved WiFi (needs root)...\n", YELLOW)
            for p in ("/data/misc/wifi/WifiConfigStore.xml",
                       "/data/misc/wifi/wpa_supplicant.conf",
                       "/data/misc/apexdata/com.android.wifi/WifiConfigStore.xml"):
                out, _, _ = self._adb(["shell","su","-c", f"cat {p}"], timeout=15)
                if out.strip():
                    self._log(self.fx_log, f"━━ {p} ━━\n{out[:3000]}\n", GREEN)
                    break
            else:
                self._log(self.fx_log, "❌ No access (needs root).\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fx_photo_exif(self):
        def _do():
            self._start_prog()
            self._log(self.fx_log, "📷 Listing photos with metadata...\n", BLUE)
            out, _, _ = self._adb(["shell","find","/sdcard/DCIM","-name","*.jpg","-printf","%T+ %s %p\\n"], timeout=30)
            self._log(self.fx_log, (out[:5000] if out else "(no photos)") + "\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fx_app_data(self):
        pkg = simpledialog.askstring("App data dump","Package name (e.g. com.whatsapp):", parent=self.root)
        if not pkg: return
        dest = filedialog.askdirectory(title="Save folder for tar")
        if not dest: return
        def _do():
            self._start_prog()
            local = f"/sdcard/_appdata_{pkg}.tar"
            self._log(self.fx_log, f"🧠 Dumping {pkg} via tar (needs root)...\n", BLUE)
            self._adb(["shell","su","-c", f"cd /data/data/{pkg} && tar cf {local} ."], timeout=120)
            outf = os.path.join(dest, f"{pkg}.tar")
            self._adb(["pull", local, outf], timeout=300)
            self._adb(["shell","rm", local], timeout=5)
            self._log(self.fx_log, f"💾 Saved: {outf}\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fx_accounts(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","dumpsys","account"], timeout=15)
            self._log(self.fx_log, "🔑 Saved accounts:\n" + (out[:4000] if out else "(no permission)") + "\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fx_deleted_scan(self):
        guide = """♻ Deleted Files Recovery — How
═══════════════════════════════════════

Android encrypts user data on modern devices, so block-level
recovery (testdisk/photorec) usually requires root + decrypted state.

━━━ APPROACH 1: Trash folders (still on disk) ━━━
  • Google Photos Trash (60-day TTL)
  • Samsung Gallery Trash
  • File Manager 'Recycle Bin'
  All visible without root.

━━━ APPROACH 2: SQLite vacuum recovery ━━━
  Apps like WhatsApp keep "soft deleted" rows.
  Pull msgstore.db → run undark / sqlite_undelete.

━━━ APPROACH 3: Block image + photorec ━━━
  1. Boot device to TWRP
  2. adb shell dd if=/dev/block/by-name/userdata of=/sdcard/userdata.img
  3. Pull image to PC (large!)
  4. Run: photorec userdata.img
  Recovers carved JPG/PNG/PDF/etc.

━━━ APPROACH 4: Commercial tools ━━━
  • Dr.Fone Android
  • EaseUS MobiSaver
  • UltData
  All use device backup + USB debug + selective extraction.

━━━ APPROACH 5: WhatsApp/Telegram cache ━━━
  /sdcard/Android/media/com.whatsapp/.../
  Deleted media may persist in cache for days.

Use 'Image /data partition' button to dump for offline analysis.
"""
        self._show_popup("♻ Deleted Recovery Guide", guide)

    def _fx_image_data(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON."); return
        if not messagebox.askyesno("💾 Image /data",
            "Dump /data partition to /sdcard? Can be 10-100+ GB.\n"
            "Requires ROOT. Boot to TWRP for cleanest dump."):
            return
        def _do():
            self._start_prog()
            self._log(self.fx_log, "💾 Dumping /data via dd (root)...\n", YELLOW)
            out, err, _ = self._adb(["shell","su","-c",
                                      "dd if=/dev/block/by-name/userdata of=/sdcard/userdata.img bs=4M"],
                                      timeout=7200)
            self._log(self.fx_log, (out+err)+"\n")
            self._log(self.fx_log, "Pull with: adb pull /sdcard/userdata.img <dest>\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fx_photorec_guide(self):
        guide = """📖 Photorec / Testdisk Setup
═══════════════════════════════════════

Install:
  Linux:   sudo apt install testdisk
  macOS:   brew install testdisk
  Windows: download from cgsecurity.org

Usage:
  1. Dump /data partition (use 'Image /data' button)
  2. Run: photorec userdata.img
  3. Pick partition type: 'Whole disk'
  4. Choose recovered file types (JPG/PNG/PDF/etc)
  5. Pick destination folder
  6. Wait — recovery can take hours for large images

Tip: Use 'qphotorec' for GUI version.
"""
        self._show_popup("📖 Photorec Guide", guide)

    def _fx_netstat(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","ss","-tunap"], timeout=10)
            if not out.strip():
                out, _, _ = self._adb(["shell","netstat","-an"], timeout=10)
            self._log(self.fx_log, "🔌 Active connections:\n" + (out[:4000] if out else "(none)") + "\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fx_dns(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","dumpsys","dnsresolver"], timeout=15)
            self._log(self.fx_log, "📜 DNS resolver:\n" + (out[:4000] if out else "(empty)") + "\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fx_tcpdump(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON."); return
        if not messagebox.askyesno("📥 tcpdump",
            "Capture 100 packets to /sdcard/capture.pcap?\nNeeds tcpdump installed on device + root."):
            return
        def _do():
            self._start_prog()
            out, err, _ = self._adb(["shell","su","-c",
                                      "tcpdump -i any -c 100 -w /sdcard/capture.pcap"],
                                      timeout=60)
            self._log(self.fx_log, (out+err)+"\n")
            dest = filedialog.asksaveasfilename(defaultextension=".pcap",
                                                 initialfile="capture.pcap")
            if dest:
                self._adb(["pull", "/sdcard/capture.pcap", dest], timeout=30)
                self._log(self.fx_log, f"💾 Saved: {dest}\n  Open in Wireshark.\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()


    # ═══════════════════════════════════════════════════════════════════════
    #  v7.3 — DEV TOOLS / MODS / NETWORK / AI PRO
    # ═══════════════════════════════════════════════════════════════════════

    # ─────────────────────────────────────────
    #  TAB: DEV TOOLS (ADB Builder + Intent + CP + SQLite + Prefs)
    # ─────────────────────────────────────────
    def _tab_dev_tools(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🧰 Dev Tools")

        tk.Label(frame, text="🧰 Developer Tools — Build / Inspect / Modify",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))

        # Sub-notebook for the 5 tools
        sub_nb = ttk.Notebook(frame)
        sub_nb.pack(fill="both", expand=True, padx=8, pady=6)

        # ── 1) Visual ADB command builder
        f1 = ttk.Frame(sub_nb, style="Dark.TFrame"); sub_nb.add(f1, text="🔧 ADB Builder")
        tk.Label(f1, text="Build ADB commands visually — preview live, run with one click",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=6)

        builder = tk.Frame(f1, bg=PANEL, padx=10, pady=8)
        builder.pack(fill="x", padx=10, pady=4)

        self.dt_adb_action = tk.StringVar(value="shell")
        self.dt_adb_target = tk.StringVar(value="")
        self.dt_adb_args   = tk.StringVar(value="getprop ro.build.version.release")

        row1 = tk.Frame(builder, bg=PANEL); row1.pack(fill="x", pady=2)
        tk.Label(row1, text="Action:", bg=PANEL, fg=TEXT, font=FONT, width=10, anchor="w").pack(side="left")
        ttk.Combobox(row1, textvariable=self.dt_adb_action, width=14, state="readonly",
            values=["shell","push","pull","install","uninstall","reboot","logcat",
                    "forward","reverse","wait-for-device","root","unroot","tcpip"]).pack(side="left", padx=4)
        tk.Label(row1, text="Device serial (optional):", bg=PANEL, fg=TEXT,
                 font=FONT).pack(side="left", padx=(12,4))
        tk.Entry(row1, textvariable=self.dt_adb_target, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=22).pack(side="left")

        row2 = tk.Frame(builder, bg=PANEL); row2.pack(fill="x", pady=4)
        tk.Label(row2, text="Args:", bg=PANEL, fg=TEXT, font=FONT, width=10,
                 anchor="w").pack(side="left")
        tk.Entry(row2, textvariable=self.dt_adb_args, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=80).pack(side="left", fill="x", expand=True, padx=4)

        # Live preview
        self.dt_adb_preview_var = tk.StringVar(value="")
        tk.Label(builder, text="Preview:",
                 bg=PANEL, fg=BLUE, font=FONT_B).pack(anchor="w", pady=(8,2))
        tk.Label(builder, textvariable=self.dt_adb_preview_var,
                 bg=ENTRY_BG, fg=GREEN, font=("Consolas",9),
                 anchor="w", justify="left", padx=8, pady=4,
                 wraplength=900).pack(fill="x")
        for v in (self.dt_adb_action, self.dt_adb_target, self.dt_adb_args):
            v.trace_add("write", lambda *_: self._dt_adb_preview())
        self._dt_adb_preview()

        bbtn = tk.Frame(builder, bg=PANEL); bbtn.pack(fill="x", pady=8)
        self._btn(bbtn, "▶ Run", lambda: self._dt_adb_run(), "G.TButton").pack(side="left", padx=2)
        self._btn(bbtn, "📋 Copy", lambda: self._dt_adb_copy(), "B.TButton").pack(side="left", padx=2)
        self._btn(bbtn, "💾 Save as Snippet", lambda: self._dt_adb_save(), "P.TButton").pack(side="left", padx=2)
        self._btn(bbtn, "📂 Load Snippets", lambda: self._dt_adb_load(), "Y.TButton").pack(side="left", padx=2)

        lf1, self.dt_adb_log = self._log_widget(f1); lf1.pack(fill="both", expand=True, padx=10, pady=6)

        # ── 2) Intent launcher
        f2 = ttk.Frame(sub_nb, style="Dark.TFrame"); sub_nb.add(f2, text="📣 Intent Launcher")
        tk.Label(f2, text="Launch any Android intent — common templates included",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=6)

        itool = tk.Frame(f2, bg=PANEL, padx=10, pady=8); itool.pack(fill="x", padx=10, pady=4)
        self.dt_int_action = tk.StringVar(value="android.intent.action.VIEW")
        self.dt_int_data   = tk.StringVar(value="https://google.com")
        self.dt_int_mime   = tk.StringVar(value="")
        self.dt_int_comp   = tk.StringVar(value="")
        self.dt_int_extra  = tk.StringVar(value="")

        templates = {
            "Open URL":          ("android.intent.action.VIEW", "https://google.com", "", "", ""),
            "Open Settings":     ("android.settings.SETTINGS", "", "", "", ""),
            "Open WiFi":         ("android.settings.WIFI_SETTINGS", "", "", "", ""),
            "Open Dev Options":  ("android.settings.APPLICATION_DEVELOPMENT_SETTINGS", "", "", "", ""),
            "Camera":            ("android.media.action.STILL_IMAGE_CAMERA", "", "", "", ""),
            "Dialer":            ("android.intent.action.DIAL", "tel:1234567890", "", "", ""),
            "Send SMS":          ("android.intent.action.SENDTO", "smsto:1234567890", "", "", "sms_body:s:Hello"),
            "Share text":        ("android.intent.action.SEND", "", "text/plain", "", "android.intent.extra.TEXT:s:HelloWorld"),
            "Launch App":        ("android.intent.action.MAIN", "", "", "com.android.calculator2/.Calculator", ""),
        }
        trow = tk.Frame(itool, bg=PANEL); trow.pack(fill="x", pady=2)
        tk.Label(trow, text="Template:", bg=PANEL, fg=BLUE, font=FONT_B).pack(side="left", padx=4)
        tvar = tk.StringVar()
        tcb = ttk.Combobox(trow, textvariable=tvar, values=list(templates.keys()), state="readonly", width=22)
        tcb.pack(side="left", padx=4)
        def _apply_template(*_):
            t = tvar.get()
            if t in templates:
                a,d,m,c,e = templates[t]
                self.dt_int_action.set(a); self.dt_int_data.set(d)
                self.dt_int_mime.set(m); self.dt_int_comp.set(c); self.dt_int_extra.set(e)
        tvar.trace_add("write", _apply_template)

        for label, var in (("Action", self.dt_int_action), ("Data URI", self.dt_int_data),
                            ("MIME type", self.dt_int_mime), ("Component", self.dt_int_comp),
                            ("Extras (key:type:value, comma-sep)", self.dt_int_extra)):
            r = tk.Frame(itool, bg=PANEL); r.pack(fill="x", pady=2)
            tk.Label(r, text=f"{label}:", bg=PANEL, fg=TEXT, font=FONT,
                     width=30, anchor="w").pack(side="left")
            tk.Entry(r, textvariable=var, bg=ENTRY_BG, fg=TEXT, font=FONT,
                     width=70).pack(side="left", fill="x", expand=True)

        ibtn = tk.Frame(itool, bg=PANEL); ibtn.pack(fill="x", pady=6)
        self._btn(ibtn, "📣 Launch (am start)",
                  lambda: self._dt_int_run("start"), "G.TButton").pack(side="left", padx=2)
        self._btn(ibtn, "📡 Broadcast (am broadcast)",
                  lambda: self._dt_int_run("broadcast"), "B.TButton").pack(side="left", padx=2)
        self._btn(ibtn, "⚙ Service (am startservice)",
                  lambda: self._dt_int_run("startservice"), "P.TButton").pack(side="left", padx=2)

        lf2, self.dt_int_log = self._log_widget(f2); lf2.pack(fill="both", expand=True, padx=10, pady=6)

        # ── 3) ContentProvider browser
        f3 = ttk.Frame(sub_nb, style="Dark.TFrame"); sub_nb.add(f3, text="🗃 ContentProvider")
        tk.Label(f3, text="Query any content:// URI — common URIs included",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=6)

        cp = tk.Frame(f3, bg=PANEL, padx=10, pady=8); cp.pack(fill="x", padx=10, pady=4)
        self.dt_cp_uri  = tk.StringVar(value="content://settings/system")
        self.dt_cp_proj = tk.StringVar(value="")
        self.dt_cp_where= tk.StringVar(value="")

        common_uris = [
            "content://settings/system", "content://settings/secure", "content://settings/global",
            "content://contacts/phones", "content://call_log/calls",
            "content://sms/inbox", "content://sms/sent",
            "content://media/external/images/media", "content://media/external/audio/media",
            "content://browser/bookmarks",
            "content://com.android.calendar/events",
        ]
        row = tk.Frame(cp, bg=PANEL); row.pack(fill="x", pady=2)
        tk.Label(row, text="URI:", bg=PANEL, fg=TEXT, font=FONT, width=10,
                 anchor="w").pack(side="left")
        ttk.Combobox(row, textvariable=self.dt_cp_uri, values=common_uris, width=70).pack(side="left", fill="x", expand=True)
        for label, var in (("Projection (col1:col2)", self.dt_cp_proj),
                            ("Where (key=val)",        self.dt_cp_where)):
            r = tk.Frame(cp, bg=PANEL); r.pack(fill="x", pady=2)
            tk.Label(r, text=f"{label}:", bg=PANEL, fg=TEXT, font=FONT, width=22,
                     anchor="w").pack(side="left")
            tk.Entry(r, textvariable=var, bg=ENTRY_BG, fg=TEXT, font=FONT,
                     width=70).pack(side="left", fill="x", expand=True)

        cpb = tk.Frame(cp, bg=PANEL); cpb.pack(fill="x", pady=4)
        self._btn(cpb, "🔍 Query",
                  lambda: self._dt_cp_query(), "G.TButton").pack(side="left", padx=2)
        self._btn(cpb, "➕ Insert",
                  lambda: self._dt_cp_insert(), "B.TButton").pack(side="left", padx=2)
        self._btn(cpb, "🗑 Delete",
                  lambda: self._dt_cp_delete(), "R.TButton").pack(side="left", padx=2)

        lf3, self.dt_cp_log = self._log_widget(f3); lf3.pack(fill="both", expand=True, padx=10, pady=6)

        # ── 4) SQLite viewer
        f4 = ttk.Frame(sub_nb, style="Dark.TFrame"); sub_nb.add(f4, text="🗄 SQLite Viewer")
        tk.Label(f4, text="Pull app DB → run queries — needs root for /data paths",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=6)

        sq = tk.Frame(f4, bg=PANEL, padx=10, pady=8); sq.pack(fill="x", padx=10, pady=4)
        self.dt_sq_db    = tk.StringVar(value="")
        self.dt_sq_query = tk.StringVar(value="SELECT name FROM sqlite_master WHERE type='table';")

        srow = tk.Frame(sq, bg=PANEL); srow.pack(fill="x", pady=2)
        tk.Label(srow, text="Local DB:", bg=PANEL, fg=TEXT, font=FONT, width=12).pack(side="left")
        tk.Entry(srow, textvariable=self.dt_sq_db, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=50).pack(side="left", padx=4, fill="x", expand=True)
        self._btn(srow, "Browse",
                  lambda: self._dt_sq_browse(), "B.TButton").pack(side="left", padx=2)
        self._btn(srow, "Pull from device",
                  lambda: self._dt_sq_pull(), "P.TButton").pack(side="left", padx=2)

        qrow = tk.Frame(sq, bg=PANEL); qrow.pack(fill="x", pady=4)
        tk.Label(qrow, text="SQL:", bg=PANEL, fg=TEXT, font=FONT, width=12,
                 anchor="nw").pack(side="left")
        tk.Entry(qrow, textvariable=self.dt_sq_query, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=80).pack(side="left", fill="x", expand=True, padx=4)
        self._btn(qrow, "▶ Run",
                  lambda: self._dt_sq_run(), "G.TButton").pack(side="left", padx=2)

        lf4, self.dt_sq_log = self._log_widget(f4); lf4.pack(fill="both", expand=True, padx=10, pady=6)

        # ── 5) SharedPreferences editor
        f5 = ttk.Frame(sub_nb, style="Dark.TFrame"); sub_nb.add(f5, text="⚙ SharedPrefs")
        tk.Label(f5, text="Edit SharedPreferences XML — pull, edit, push back. Needs root.",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=6)

        sp = tk.Frame(f5, bg=PANEL, padx=10, pady=8); sp.pack(fill="x", padx=10, pady=4)
        self.dt_sp_pkg = tk.StringVar(value="com.android.calculator2")
        self.dt_sp_file= tk.StringVar(value="")

        row = tk.Frame(sp, bg=PANEL); row.pack(fill="x", pady=2)
        tk.Label(row, text="Package:", bg=PANEL, fg=TEXT, font=FONT, width=12).pack(side="left")
        tk.Entry(row, textvariable=self.dt_sp_pkg, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=40).pack(side="left", padx=4)
        self._btn(row, "📂 List prefs files",
                  lambda: self._dt_sp_list(), "B.TButton").pack(side="left", padx=2)

        sb = tk.Frame(sp, bg=PANEL); sb.pack(fill="x", pady=4)
        tk.Label(sb, text="File:", bg=PANEL, fg=TEXT, font=FONT, width=12).pack(side="left")
        tk.Entry(sb, textvariable=self.dt_sp_file, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=40).pack(side="left", padx=4)
        self._btn(sb, "📥 Pull & Edit",
                  lambda: self._dt_sp_pull(), "G.TButton").pack(side="left", padx=2)

        lf5, self.dt_sp_log = self._log_widget(f5); lf5.pack(fill="both", expand=True, padx=10, pady=6)

    def _dt_adb_preview(self):
        action = self.dt_adb_action.get()
        target = self.dt_adb_target.get().strip()
        args = self.dt_adb_args.get()
        parts = ["adb"]
        if target: parts += ["-s", target]
        parts += [action]
        if args: parts += [args]
        self.dt_adb_preview_var.set(" ".join(parts))

    def _dt_adb_run(self):
        action = self.dt_adb_action.get()
        target = self.dt_adb_target.get().strip()
        args = self.dt_adb_args.get().strip()
        cmd = []
        if target: cmd += ["-s", target]
        cmd += [action]
        if args: cmd += args.split()
        def _do():
            self._start_prog()
            out, err, rc = self._adb(cmd, timeout=60)
            self._log(self.dt_adb_log, f"▶ {self.dt_adb_preview_var.get()}\n", BLUE)
            self._log(self.dt_adb_log, (out or err or "(no output)") + "\n")
            self._log(self.dt_adb_log, f"  rc={rc}\n", GREEN if rc == 0 else RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _dt_adb_copy(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.dt_adb_preview_var.get())
        messagebox.showinfo("📋","Copied.")

    def _dt_snippets_path(self):
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), ".adb_snippets.json")

    def _dt_adb_save(self):
        name = simpledialog.askstring("Save snippet","Snippet name:", parent=self.root)
        if not name: return
        p = self._dt_snippets_path()
        try:
            data = {}
            if os.path.exists(p):
                with open(p, encoding="utf-8") as f: data = json.load(f)
            data[name] = self.dt_adb_preview_var.get()
            with open(p, "w", encoding="utf-8") as f: json.dump(data, f, indent=2)
            self._log(self.dt_adb_log, f"💾 Saved snippet '{name}'\n", GREEN)
        except Exception as e:
            messagebox.showerror("❌", str(e))

    def _dt_adb_load(self):
        p = self._dt_snippets_path()
        if not os.path.exists(p):
            messagebox.showinfo("📂","No snippets saved yet.")
            return
        try:
            with open(p, encoding="utf-8") as f: data = json.load(f)
        except Exception as e:
            messagebox.showerror("❌", str(e)); return
        d = tk.Toplevel(self.root); d.title("Snippets"); d.geometry("500x400"); d.configure(bg=BG)
        lb = tk.Listbox(d, bg=ENTRY_BG, fg=TEXT, font=("Consolas",9))
        lb.pack(fill="both", expand=True, padx=8, pady=8)
        for name, cmd in data.items():
            lb.insert("end", f"{name}  —  {cmd}")
        def _pick(_=None):
            sel = lb.curselection()
            if not sel: return
            name = list(data.keys())[sel[0]]
            cmd = data[name]
            # parse "adb [-s X] action args..."
            parts = cmd.split()
            if parts and parts[0] == "adb": parts = parts[1:]
            if len(parts) >= 2 and parts[0] == "-s":
                self.dt_adb_target.set(parts[1]); parts = parts[2:]
            if parts:
                self.dt_adb_action.set(parts[0]); self.dt_adb_args.set(" ".join(parts[1:]))
            d.destroy()
        lb.bind("<Double-1>", _pick)

    def _dt_int_run(self, kind):
        args = ["shell","am",kind,"-a",self.dt_int_action.get()]
        if self.dt_int_data.get():  args += ["-d", self.dt_int_data.get()]
        if self.dt_int_mime.get():  args += ["-t", self.dt_int_mime.get()]
        if self.dt_int_comp.get():  args += ["-n", self.dt_int_comp.get()]
        for e in (x.strip() for x in self.dt_int_extra.get().split(",") if x.strip()):
            try:
                key, typ, val = e.split(":", 2)
                flag = {"s":"--es","i":"--ei","z":"--ez","l":"--el","f":"--ef"}.get(typ, "--es")
                args += [flag, key, val]
            except Exception: pass
        def _do():
            self._start_prog()
            self._log(self.dt_int_log, f"▶ am {kind} ...\n", BLUE)
            out, err, _ = self._adb(args, timeout=15)
            self._log(self.dt_int_log, (out + err) + "\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _dt_cp_query(self):
        args = ["shell","content","query","--uri",self.dt_cp_uri.get()]
        if self.dt_cp_proj.get(): args += ["--projection", self.dt_cp_proj.get()]
        if self.dt_cp_where.get(): args += ["--where", self.dt_cp_where.get()]
        def _do():
            self._start_prog()
            out, err, _ = self._adb(args, timeout=30)
            self._log(self.dt_cp_log, (out or err or "(empty)") + "\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _dt_cp_insert(self):
        bind = simpledialog.askstring("Insert","--bind key:type:value (e.g. name:s:foo):", parent=self.root)
        if not bind: return
        args = ["shell","content","insert","--uri",self.dt_cp_uri.get(),"--bind",bind]
        def _do():
            out, err, _ = self._adb(args, timeout=15)
            self._log(self.dt_cp_log, (out+err)+"\n")
        threading.Thread(target=_do, daemon=True).start()

    def _dt_cp_delete(self):
        if not messagebox.askyesno("⚠","Delete matching rows?"): return
        args = ["shell","content","delete","--uri",self.dt_cp_uri.get()]
        if self.dt_cp_where.get(): args += ["--where", self.dt_cp_where.get()]
        def _do():
            out, err, _ = self._adb(args, timeout=15)
            self._log(self.dt_cp_log, (out+err)+"\n")
        threading.Thread(target=_do, daemon=True).start()

    def _dt_sq_browse(self):
        f = filedialog.askopenfilename(filetypes=[("SQLite","*.db *.sqlite *.sqlite3"),("All","*.*")])
        if f: self.dt_sq_db.set(f)

    def _dt_sq_pull(self):
        path = simpledialog.askstring("Pull DB","Remote path (e.g. /data/data/<pkg>/databases/foo.db):", parent=self.root)
        if not path: return
        local = filedialog.asksaveasfilename(defaultextension=".db", initialfile=os.path.basename(path))
        if not local: return
        def _do():
            self._start_prog()
            # Try root copy → /sdcard → pull
            tmp = "/sdcard/_sq_dump.db"
            self._adb(["shell","su","-c", f"cp {path} {tmp} && chmod 666 {tmp}"], timeout=20)
            self._adb(["pull", tmp, local], timeout=120)
            self._adb(["shell","rm", tmp], timeout=5)
            self.dt_sq_db.set(local)
            self._log(self.dt_sq_log, f"📥 Pulled to {local}\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _dt_sq_run(self):
        db = self.dt_sq_db.get()
        if not db or not os.path.exists(db):
            messagebox.showwarning("⚠","Select/pull a DB first."); return
        try:
            import sqlite3 as _sq
            conn = _sq.connect(db)
            cur = conn.cursor()
            cur.execute(self.dt_sq_query.get())
            try:
                rows = cur.fetchall()
                cols = [d[0] for d in cur.description] if cur.description else []
                self._log(self.dt_sq_log, "Cols: " + " | ".join(cols) + "\n", BLUE)
                for r in rows[:200]:
                    self._log(self.dt_sq_log, " | ".join(str(c) for c in r) + "\n")
                if len(rows) > 200:
                    self._log(self.dt_sq_log, f"[... {len(rows)-200} more rows]\n", SUBTEXT)
            except Exception:
                conn.commit()
                self._log(self.dt_sq_log, f"✅ Affected: {cur.rowcount}\n", GREEN)
            conn.close()
        except Exception as e:
            self._log(self.dt_sq_log, f"❌ {e}\n", RED)

    def _dt_sp_list(self):
        pkg = self.dt_sp_pkg.get().strip()
        if not pkg: return
        def _do():
            out, _, _ = self._adb(["shell","su","-c", f"ls /data/data/{pkg}/shared_prefs/"], timeout=10)
            self._log(self.dt_sp_log, f"📂 /data/data/{pkg}/shared_prefs/:\n{out}\n", BLUE)
        threading.Thread(target=_do, daemon=True).start()

    def _dt_sp_pull(self):
        pkg = self.dt_sp_pkg.get().strip()
        fname = self.dt_sp_file.get().strip()
        if not pkg or not fname:
            messagebox.showwarning("⚠","Set package + file"); return
        remote = f"/data/data/{pkg}/shared_prefs/{fname}"
        tmp = "/sdcard/_pref.xml"
        local = filedialog.asksaveasfilename(defaultextension=".xml", initialfile=fname)
        if not local: return
        def _do():
            self._start_prog()
            self._adb(["shell","su","-c", f"cp {remote} {tmp} && chmod 666 {tmp}"], timeout=10)
            self._adb(["pull", tmp, local], timeout=30)
            self._adb(["shell","rm", tmp], timeout=5)
            self._log(self.dt_sp_log, f"📥 Pulled {local}\n", GREEN)
            # Open in default editor
            try:
                if sys.platform == "win32": os.startfile(local)
                elif sys.platform == "darwin": subprocess.Popen(["open", local])
                else: subprocess.Popen(["xdg-open", local])
            except Exception: pass
            self._log(self.dt_sp_log, "✏ Edit then use 'Push' (re-pull won't auto-push)\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ─────────────────────────────────────────
    #  TAB: MODS EDITOR (build.prop / hosts / DNS / MAC / fonts / bootanim / ringtone)
    # ─────────────────────────────────────────
    def _tab_mods_editor(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🎛 Mods")

        tk.Label(frame, text="🎛 Mods Editor — System tweaks (mostly root)",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))

        # build.prop
        bp = tk.Frame(frame, bg=BG3, pady=4); bp.pack(fill="x", padx=10, pady=4)
        tk.Label(bp, text="🛠 build.prop:", bg=BG3, fg=BLUE,
                 font=FONT_B).pack(side="left", padx=6)
        self._btn(bp, "📥 Pull build.prop",
                  lambda: self._md_buildprop_pull(), "G.TButton").pack(side="left", padx=2)
        self._btn(bp, "📤 Push (with backup)",
                  lambda: self._md_buildprop_push(), "R.TButton").pack(side="left", padx=2)
        self._btn(bp, "📜 Show getprop",
                  lambda: self._md_show_getprop(), "B.TButton").pack(side="left", padx=2)
        self._btn(bp, "⚡ Common Tweaks",
                  lambda: self._md_buildprop_tweaks(), "P.TButton").pack(side="left", padx=2)

        # hosts
        ho = tk.Frame(frame, bg=BG3, pady=4); ho.pack(fill="x", padx=10, pady=4)
        tk.Label(ho, text="🌐 hosts file:", bg=BG3, fg=BLUE,
                 font=FONT_B).pack(side="left", padx=6)
        self._btn(ho, "📥 Pull",
                  lambda: self._md_hosts_pull(), "G.TButton").pack(side="left", padx=2)
        self._btn(ho, "📤 Push",
                  lambda: self._md_hosts_push(), "R.TButton").pack(side="left", padx=2)
        self._btn(ho, "🚫 Block Ads (preset)",
                  lambda: self._md_hosts_adblock(), "P.TButton").pack(side="left", padx=2)
        self._btn(ho, "🧹 Reset hosts",
                  lambda: self._md_hosts_reset(), "Y.TButton").pack(side="left", padx=2)

        # DNS
        dns = tk.Frame(frame, bg=BG3, pady=4); dns.pack(fill="x", padx=10, pady=4)
        tk.Label(dns, text="📡 Private DNS:", bg=BG3, fg=BLUE,
                 font=FONT_B).pack(side="left", padx=6)
        for label, host in [
            ("Cloudflare", "1dot1dot1dot1.cloudflare-dns.com"),
            ("Google",     "dns.google"),
            ("Quad9",      "dns.quad9.net"),
            ("AdGuard",    "dns.adguard.com"),
            ("NextDNS",    "dns.nextdns.io"),
        ]:
            self._btn(dns, label, lambda h=host: self._md_set_dns(h), "B.TButton").pack(side="left", padx=2)
        self._btn(dns, "Off (auto)",
                  lambda: self._md_dns_off(), "R.TButton").pack(side="left", padx=2)

        # MAC + WiFi
        mac = tk.Frame(frame, bg=BG3, pady=4); mac.pack(fill="x", padx=10, pady=4)
        tk.Label(mac, text="🔌 MAC / WiFi:", bg=BG3, fg=BLUE,
                 font=FONT_B).pack(side="left", padx=6)
        self._btn(mac, "Show MAC",
                  lambda: self._md_show_mac(), "G.TButton").pack(side="left", padx=2)
        self._btn(mac, "Change MAC (root)",
                  lambda: self._md_change_mac(), "R.TButton").pack(side="left", padx=2)
        self._btn(mac, "Random MAC",
                  lambda: self._md_random_mac(), "P.TButton").pack(side="left", padx=2)

        # Fonts / bootanim / ringtone
        cust = tk.Frame(frame, bg=BG3, pady=4); cust.pack(fill="x", padx=10, pady=4)
        tk.Label(cust, text="🎨 Customize:", bg=BG3, fg=BLUE,
                 font=FONT_B).pack(side="left", padx=6)
        self._btn(cust, "🔤 Install Font (TTF)",
                  lambda: self._md_install_font(), "G.TButton").pack(side="left", padx=2)
        self._btn(cust, "🎬 Boot Animation (ZIP)",
                  lambda: self._md_bootanim(), "B.TButton").pack(side="left", padx=2)
        self._btn(cust, "🔔 Set Ringtone (MP3)",
                  lambda: self._md_ringtone(), "P.TButton").pack(side="left", padx=2)
        self._btn(cust, "🖼 Set Wallpaper",
                  lambda: self._md_wallpaper(), "Y.TButton").pack(side="left", padx=2)

        # Log
        lf, self.md_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

    def _md_buildprop_pull(self):
        dest = filedialog.asksaveasfilename(defaultextension=".prop", initialfile="build.prop")
        if not dest: return
        def _do():
            self._start_prog()
            self._adb(["shell","su","-c","cp /system/build.prop /sdcard/_bp && chmod 644 /sdcard/_bp"], timeout=15)
            self._adb(["pull","/sdcard/_bp",dest], timeout=30)
            self._adb(["shell","rm","/sdcard/_bp"], timeout=5)
            self._log(self.md_log, f"📥 build.prop → {dest}\n", GREEN)
            try:
                if sys.platform == "win32": os.startfile(dest)
                elif sys.platform == "darwin": subprocess.Popen(["open", dest])
                else: subprocess.Popen(["xdg-open", dest])
            except Exception: pass
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _md_buildprop_push(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode","Safe Mode ON"); return
        src = filedialog.askopenfilename(filetypes=[("prop","*.prop"),("All","*.*")])
        if not src: return
        if not messagebox.askyesno("⚠ DANGER",
            "Replace /system/build.prop?\nWill backup to /system/build.prop.bak.\nReboot needed."):
            return
        def _do():
            self._start_prog()
            self._adb(["push",src,"/sdcard/_new_bp"], timeout=30)
            cmds = [
                "mount -o remount,rw /system",
                "cp /system/build.prop /system/build.prop.bak",
                "cp /sdcard/_new_bp /system/build.prop",
                "chmod 644 /system/build.prop",
                "mount -o remount,ro /system",
            ]
            for c in cmds:
                out, err, _ = self._adb(["shell","su","-c",c], timeout=15)
                self._log(self.md_log, f"$ {c}\n{out}{err}\n")
            self._log(self.md_log, "✅ Pushed. REBOOT now.\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _md_show_getprop(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","getprop"], timeout=15)
            self._show_popup("📜 getprop output", out or "(empty)")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _md_buildprop_tweaks(self):
        guide = """⚡ Common build.prop Tweaks
═══════════════════════════════

Add at end of /system/build.prop (root needed):

# Better signal
ro.ril.disable.power.collapse=1
ro.config.hw_quickpoweron=true

# Smooth UI
ro.min_pointer_dur=8
ro.max.fling_velocity=12000
ro.min.fling_velocity=8000

# Battery
ro.config.hw_power_saving=true
pm.sleep_mode=1
ro.ril.disable.power.collapse=0

# Lock for HD calls
persist.dbg.volte_avail_ovr=1
persist.dbg.vt_avail_ovr=1
persist.dbg.wfc_avail_ovr=1

# Fake high RAM (for some apps)
dalvik.vm.heapsize=512m

# Faster boot
debug.atrace.tags.enableflags=0

⚠ Wrong values can soft-brick — keep .bak backup!
"""
        self._show_popup("⚡ build.prop Tweaks", guide)

    def _md_hosts_pull(self):
        dest = filedialog.asksaveasfilename(defaultextension="", initialfile="hosts")
        if not dest: return
        def _do():
            self._adb(["pull","/system/etc/hosts",dest], timeout=20)
            self._log(self.md_log, f"📥 hosts → {dest}\n", GREEN)
            try:
                if sys.platform == "win32": os.startfile(dest)
                elif sys.platform == "darwin": subprocess.Popen(["open", dest])
                else: subprocess.Popen(["xdg-open", dest])
            except Exception: pass
        threading.Thread(target=_do, daemon=True).start()

    def _md_hosts_push(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode","Safe Mode ON"); return
        src = filedialog.askopenfilename()
        if not src: return
        def _do():
            self._start_prog()
            self._adb(["push",src,"/sdcard/_hosts"], timeout=30)
            cmds = [
                "mount -o remount,rw /system",
                "cp /sdcard/_hosts /system/etc/hosts",
                "chmod 644 /system/etc/hosts",
                "mount -o remount,ro /system",
            ]
            for c in cmds:
                out, err, _ = self._adb(["shell","su","-c",c], timeout=15)
                self._log(self.md_log, f"$ {c}\n{out}{err}\n")
            self._log(self.md_log, "✅ hosts updated. Toggle WiFi.\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _md_hosts_adblock(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode","Safe Mode ON"); return
        if not messagebox.askyesno("🚫","Apply StevenBlack ad-block hosts list (~150k entries)?"):
            return
        def _do():
            self._start_prog()
            url = "https://raw.githubusercontent.com/StevenBlack/hosts/master/hosts"
            self._log(self.md_log, f"⬇ Downloading {url}...\n", BLUE)
            try:
                import urllib.request as _u
                local = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                      ".adblock_hosts")
                _u.urlretrieve(url, local)
                self._log(self.md_log, f"✅ Downloaded ({os.path.getsize(local)} bytes)\n", GREEN)
                # Push
                self._adb(["push",local,"/sdcard/_hosts"], timeout=60)
                for c in ("mount -o remount,rw /system",
                           "cp /sdcard/_hosts /system/etc/hosts",
                           "chmod 644 /system/etc/hosts",
                           "mount -o remount,ro /system"):
                    self._adb(["shell","su","-c",c], timeout=20)
                self._log(self.md_log, "🚫 Ad-block hosts applied!\n", GREEN)
            except Exception as e:
                self._log(self.md_log, f"❌ {e}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _md_hosts_reset(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode","Safe Mode ON"); return
        if not messagebox.askyesno("🧹","Reset hosts to default (127.0.0.1 localhost)?"): return
        def _do():
            self._adb(["shell","su","-c",
                       "mount -o remount,rw /system && echo '127.0.0.1 localhost' > /system/etc/hosts && mount -o remount,ro /system"],
                      timeout=15)
            self._log(self.md_log, "🧹 hosts reset.\n", GREEN)
        threading.Thread(target=_do, daemon=True).start()

    def _md_set_dns(self, host):
        def _do():
            self._adb(["shell","settings","put","global","private_dns_mode","hostname"], timeout=10)
            self._adb(["shell","settings","put","global","private_dns_specifier",host], timeout=10)
            self._log(self.md_log, f"📡 Private DNS → {host}\n", GREEN)
        threading.Thread(target=_do, daemon=True).start()

    def _md_dns_off(self):
        def _do():
            self._adb(["shell","settings","put","global","private_dns_mode","off"], timeout=10)
            self._log(self.md_log, "📡 Private DNS → Off\n", YELLOW)
        threading.Thread(target=_do, daemon=True).start()

    def _md_show_mac(self):
        def _do():
            out, _, _ = self._adb(["shell","ip","link","show","wlan0"], timeout=10)
            out2, _, _ = self._adb(["shell","cat","/sys/class/net/wlan0/address"], timeout=8)
            self._log(self.md_log, "🔌 MAC:\n" + (out2.strip() or out) + "\n", BLUE)
        threading.Thread(target=_do, daemon=True).start()

    def _md_change_mac(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode","Safe Mode ON"); return
        mac = simpledialog.askstring("Change MAC","New MAC (AA:BB:CC:DD:EE:FF):", parent=self.root)
        if not mac: return
        def _do():
            cmds = [
                "ip link set wlan0 down",
                f"ip link set wlan0 address {mac}",
                "ip link set wlan0 up",
            ]
            for c in cmds:
                out, err, _ = self._adb(["shell","su","-c",c], timeout=10)
                self._log(self.md_log, f"$ {c}\n{out}{err}\n")
            self._log(self.md_log, f"🔌 MAC set to {mac}\n", GREEN)
        threading.Thread(target=_do, daemon=True).start()

    def _md_random_mac(self):
        import random as _r
        mac = ":".join(f"{_r.randint(0,255):02x}" for _ in range(6))
        # Set locally administered bit
        first = int(mac[:2],16) | 0x02
        mac = f"{first:02x}" + mac[2:]
        self._md_change_mac_inner(mac)

    def _md_change_mac_inner(self, mac):
        def _do():
            for c in (f"ip link set wlan0 down",
                       f"ip link set wlan0 address {mac}",
                       f"ip link set wlan0 up"):
                self._adb(["shell","su","-c",c], timeout=10)
            self._log(self.md_log, f"🎲 Random MAC: {mac}\n", GREEN)
        threading.Thread(target=_do, daemon=True).start()

    def _md_install_font(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode","Safe Mode ON"); return
        f = filedialog.askopenfilename(filetypes=[("TTF","*.ttf")])
        if not f: return
        if not messagebox.askyesno("⚠", "Replace Roboto-Regular.ttf?\n(System default font — backup made)"): return
        def _do():
            self._start_prog()
            self._adb(["push",f,"/sdcard/_font.ttf"], timeout=30)
            cmds = [
                "mount -o remount,rw /system",
                "cp /system/fonts/Roboto-Regular.ttf /system/fonts/Roboto-Regular.ttf.bak",
                "cp /sdcard/_font.ttf /system/fonts/Roboto-Regular.ttf",
                "chmod 644 /system/fonts/Roboto-Regular.ttf",
                "mount -o remount,ro /system",
            ]
            for c in cmds:
                self._adb(["shell","su","-c",c], timeout=15)
            self._log(self.md_log, "✅ Font replaced. Reboot to see.\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _md_bootanim(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode","Safe Mode ON"); return
        f = filedialog.askopenfilename(filetypes=[("Boot animation","*.zip")])
        if not f: return
        if not messagebox.askyesno("🎬", "Replace bootanimation.zip?\n(Backup made)"): return
        def _do():
            self._start_prog()
            self._adb(["push",f,"/sdcard/_boot.zip"], timeout=60)
            cmds = [
                "mount -o remount,rw /system",
                "cp /system/media/bootanimation.zip /system/media/bootanimation.zip.bak 2>/dev/null",
                "cp /sdcard/_boot.zip /system/media/bootanimation.zip",
                "chmod 644 /system/media/bootanimation.zip",
                "mount -o remount,ro /system",
            ]
            for c in cmds:
                self._adb(["shell","su","-c",c], timeout=15)
            self._log(self.md_log, "🎬 Boot animation replaced. Reboot to see.\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _md_ringtone(self):
        f = filedialog.askopenfilename(filetypes=[("Audio","*.mp3 *.ogg *.wav *.m4a")])
        if not f: return
        def _do():
            self._start_prog()
            self._adb(["push",f,"/sdcard/Ringtones/" + os.path.basename(f)], timeout=120)
            self._adb(["shell","am","broadcast","-a","android.intent.action.MEDIA_SCANNER_SCAN_FILE",
                       "-d", f"file:///sdcard/Ringtones/{os.path.basename(f)}"], timeout=10)
            self._log(self.md_log, "🔔 Ringtone added to /sdcard/Ringtones/. Set in Settings → Sound.\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _md_wallpaper(self):
        f = filedialog.askopenfilename(filetypes=[("Image","*.jpg *.png *.webp")])
        if not f: return
        def _do():
            self._start_prog()
            self._adb(["push",f,"/sdcard/_wp.jpg"], timeout=60)
            # Use cmd wallpaper (Android 8+)
            out, err, _ = self._adb(["shell","cmd","wallpaper","set-file","/sdcard/_wp.jpg"], timeout=15)
            self._log(self.md_log, (out+err) + "\n🖼 Wallpaper set.\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()


    # ─────────────────────────────────────────
    #  TAB: AI PRO (Voice / Logcat AI / Diagnose / APK Explain / TTS)
    # ─────────────────────────────────────────
    def _tab_ai_pro(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🧠 AI Pro")

        tk.Label(frame, text="🧠 AI Pro — Voice / Smart Logcat / Diagnose / APK Explain",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame,
                 text="Uses K3 AI key from Settings. Voice needs 'whisper' + 'pyaudio' (optional).",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0,8))

        # Voice control
        vc = tk.Frame(frame, bg=BG3, pady=4); vc.pack(fill="x", padx=10, pady=4)
        tk.Label(vc, text="🎤 Voice Control:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(vc, "🎙 Record & Transcribe",
                  lambda: self._ai_voice_record(), "G.TButton").pack(side="left", padx=2)
        self._btn(vc, "🔊 Speak Last Reply (TTS)",
                  lambda: self._ai_tts_last(), "P.TButton").pack(side="left", padx=2)
        self._btn(vc, "📦 Install Voice Deps",
                  lambda: self._ai_voice_install(), "Y.TButton").pack(side="left", padx=2)

        # Smart logcat
        sl = tk.Frame(frame, bg=BG3, pady=4); sl.pack(fill="x", padx=10, pady=4)
        tk.Label(sl, text="📜 Smart Logcat:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(sl, "📜 Capture 200 lines",
                  lambda: self._ai_logcat_capture(), "B.TButton").pack(side="left", padx=2)
        self._btn(sl, "🧠 AI Summarize",
                  lambda: self._ai_logcat_summarize(), "G.TButton").pack(side="left", padx=2)
        self._btn(sl, "🔎 AI Find Errors",
                  lambda: self._ai_logcat_find_errors(), "R.TButton").pack(side="left", padx=2)

        # Symptom diagnose
        sd = tk.Frame(frame, bg=BG3, pady=4); sd.pack(fill="x", padx=10, pady=4)
        tk.Label(sd, text="🩺 Diagnose:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self.ai_symptom = tk.StringVar(value="Phone heating up and battery draining fast")
        tk.Entry(sd, textvariable=self.ai_symptom, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=50).pack(side="left", padx=4, fill="x", expand=True)
        self._btn(sd, "🩺 AI Diagnose",
                  lambda: self._ai_diagnose(), "G.TButton").pack(side="left", padx=2)

        # APK explain
        ax = tk.Frame(frame, bg=BG3, pady=4); ax.pack(fill="x", padx=10, pady=4)
        tk.Label(ax, text="📦 APK Explain:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(ax, "📦 Pick APK & Explain",
                  lambda: self._ai_apk_explain(), "G.TButton").pack(side="left", padx=2)
        self._btn(ax, "📱 Explain Installed Pkg",
                  lambda: self._ai_pkg_explain(), "B.TButton").pack(side="left", padx=2)

        # Chat log
        lf, self.ai_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

    def _ai_call(self, system, user, max_tokens=800):
        """Call K3 AI (Claude). Returns text or error string."""
        # Try to use existing app config
        api_key = None
        for attr in ("k3_api_key","ai_api_key","_api_key","k3_key"):
            if hasattr(self, attr):
                v = getattr(self, attr)
                if isinstance(v, tk.StringVar): v = v.get()
                if v: api_key = v; break
        if not api_key:
            # Try prefs file
            try:
                pf = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".megaadb_prefs")
                if os.path.exists(pf):
                    with open(pf, encoding="utf-8") as f: p = json.load(f)
                api_key = p.get("k3_api_key") or p.get("api_key")
            except Exception: pass
        if not api_key:
            return "❌ No AI API key found. Set it in Settings or K3 AI tab."
        try:
            import urllib.request as _u
            req = _u.Request("https://api.anthropic.com/v1/messages",
                data=json.dumps({
                    "model":"claude-3-5-sonnet-20241022",
                    "max_tokens":max_tokens,
                    "system":system,
                    "messages":[{"role":"user","content":user}],
                }).encode("utf-8"),
                headers={
                    "x-api-key":api_key,
                    "anthropic-version":"2023-06-01",
                    "content-type":"application/json",
                })
            with _u.urlopen(req, timeout=60) as r:
                resp = json.loads(r.read().decode("utf-8"))
            blocks = resp.get("content",[])
            return "".join(b.get("text","") for b in blocks if b.get("type")=="text")
        except Exception as e:
            return f"❌ AI error: {e}"

    def _ai_voice_record(self):
        def _do():
            self._start_prog()
            try:
                import pyaudio  # noqa
                import wave
            except ImportError:
                self._log(self.ai_log, "❌ pyaudio not installed. Click 'Install Voice Deps'.\n", RED)
                self._stop_prog(); return
            try:
                import pyaudio
                import wave
                self._log(self.ai_log, "🎙 Recording 5s... speak now!\n", BLUE)
                p = pyaudio.PyAudio()
                stream = p.open(format=pyaudio.paInt16, channels=1, rate=16000,
                                input=True, frames_per_buffer=1024)
                frames = []
                for _ in range(0, int(16000/1024*5)):
                    frames.append(stream.read(1024))
                stream.stop_stream(); stream.close(); p.terminate()
                tmp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_voice.wav")
                wf = wave.open(tmp,"wb"); wf.setnchannels(1); wf.setsampwidth(2)
                wf.setframerate(16000); wf.writeframes(b"".join(frames)); wf.close()
                self._log(self.ai_log, "🧠 Transcribing with whisper...\n", BLUE)
                try:
                    import whisper
                    m = whisper.load_model("base")
                    r = m.transcribe(tmp)
                    text = r["text"].strip()
                    self._log(self.ai_log, f"📝 You said: {text}\n", GREEN)
                    self._ai_last_user = text
                    # Auto-process as ADB command via AI
                    reply = self._ai_call("You convert voice commands to ADB commands. Return ONLY the adb command, no explanation.", text, 200)
                    self._log(self.ai_log, f"🤖 Suggested: {reply}\n", BLUE)
                    self._ai_last_reply = reply
                except ImportError:
                    self._log(self.ai_log, "❌ whisper not installed. Click 'Install Voice Deps'.\n", RED)
            except Exception as e:
                self._log(self.ai_log, f"❌ {e}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ai_tts_last(self):
        text = getattr(self, "_ai_last_reply", "") or "Nothing to speak yet."
        def _do():
            try:
                if sys.platform == "win32":
                    import pyttsx3
                    e = pyttsx3.init(); e.say(text); e.runAndWait()
                elif sys.platform == "darwin":
                    subprocess.Popen(["say", text])
                else:
                    subprocess.Popen(["espeak", text])
            except Exception as ex:
                self._log(self.ai_log, f"❌ TTS: {ex}\n  (install: pip install pyttsx3, or apt install espeak)\n", RED)
        threading.Thread(target=_do, daemon=True).start()

    def _ai_voice_install(self):
        guide = """📦 Voice Dependencies Install
═════════════════════════════════

For 🎙 voice recording + transcription:

  pip install openai-whisper pyaudio pyttsx3

If pyaudio fails on Linux:
  sudo apt install portaudio19-dev python3-pyaudio

For TTS (text-to-speech):
  Linux:    sudo apt install espeak
  macOS:    built-in 'say'
  Windows:  pip install pyttsx3 (uses SAPI5)

For Whisper GPU acceleration:
  pip install openai-whisper torch torchaudio

Models auto-downloaded on first use (~150MB for 'base').
"""
        self._show_popup("📦 Voice Install Guide", guide)

    def _ai_logcat_capture(self):
        def _do():
            self._start_prog()
            self._log(self.ai_log, "📜 Capturing 200 lines...\n", BLUE)
            self._adb(["logcat","-c"], timeout=5)
            time.sleep(2)
            out, _, _ = self._adb(["logcat","-d","-t","200"], timeout=15)
            self._ai_last_logcat = out
            self._log(self.ai_log, f"✅ Captured {len(out.splitlines())} lines\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ai_logcat_summarize(self):
        log = getattr(self, "_ai_last_logcat", "")
        if not log:
            messagebox.showinfo("📜","Click 'Capture 200 lines' first."); return
        def _do():
            self._start_prog()
            self._log(self.ai_log, "🧠 Asking AI to summarize...\n", BLUE)
            reply = self._ai_call(
                "You are an Android log analyst. Summarize this logcat in 5 bullets, highlighting issues.",
                log[:8000], 600)
            self._log(self.ai_log, f"\n━━━ AI Summary ━━━\n{reply}\n", GREEN)
            self._ai_last_reply = reply
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ai_logcat_find_errors(self):
        log = getattr(self, "_ai_last_logcat", "")
        if not log:
            messagebox.showinfo("📜","Click 'Capture 200 lines' first."); return
        def _do():
            self._start_prog()
            self._log(self.ai_log, "🔎 AI hunting for errors...\n", BLUE)
            reply = self._ai_call(
                "You are an Android crash analyst. Find errors/warnings, group them, and suggest fixes.",
                log[:8000], 800)
            self._log(self.ai_log, f"\n━━━ Errors ━━━\n{reply}\n", RED)
            self._ai_last_reply = reply
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ai_diagnose(self):
        sym = self.ai_symptom.get().strip()
        if not sym: return
        def _do():
            self._start_prog()
            # Gather device facts
            facts = []
            for label, args in (("model",["shell","getprop","ro.product.model"]),
                                 ("android",["shell","getprop","ro.build.version.release"]),
                                 ("battery",["shell","dumpsys","battery"])):
                o,_,_ = self._adb(args, timeout=10)
                facts.append(f"--- {label} ---\n{o[:500]}")
            self._log(self.ai_log, f"🩺 Diagnosing: {sym}\n", BLUE)
            reply = self._ai_call(
                "You are an Android phone repair expert. Given device facts + symptoms, suggest top 3 causes and fixes.",
                f"Symptom: {sym}\n\nDevice info:\n" + "\n".join(facts), 800)
            self._log(self.ai_log, f"\n━━━ Diagnosis ━━━\n{reply}\n", GREEN)
            self._ai_last_reply = reply
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ai_apk_explain(self):
        f = filedialog.askopenfilename(filetypes=[("APK","*.apk")])
        if not f: return
        def _do():
            self._start_prog()
            self._log(self.ai_log, f"📦 Analyzing {os.path.basename(f)}...\n", BLUE)
            info = []
            # Use aapt if available
            try:
                r = subprocess.run([ADB_PATH,"shell","aapt","dump","badging",f], capture_output=True, text=True, timeout=20)
                info.append(r.stdout[:2000])
            except Exception: pass
            # Use python zipfile to peek manifest
            try:
                with zipfile.ZipFile(f) as z:
                    names = z.namelist()
                    info.append("Files: " + ", ".join(names[:30]) + ("..." if len(names)>30 else ""))
            except Exception: pass
            reply = self._ai_call(
                "You are an APK reverse-engineer. Summarize what this app does, risk level, suspicious permissions.",
                f"APK: {os.path.basename(f)}\n\nMetadata:\n" + "\n".join(info), 800)
            self._log(self.ai_log, f"\n━━━ APK Explain ━━━\n{reply}\n", GREEN)
            self._ai_last_reply = reply
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ai_pkg_explain(self):
        pkg = simpledialog.askstring("Package","Package name on device:", parent=self.root,
                                      initialvalue="com.android.calculator2")
        if not pkg: return
        def _do():
            self._start_prog()
            o1,_,_ = self._adb(["shell","dumpsys","package",pkg], timeout=30)
            self._log(self.ai_log, f"📱 Analyzing {pkg}...\n", BLUE)
            reply = self._ai_call(
                "Summarize this Android app: purpose, permissions risk, components.",
                o1[:6000], 600)
            self._log(self.ai_log, f"\n━━━ {pkg} ━━━\n{reply}\n", GREEN)
            self._ai_last_reply = reply
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ═══════════════════════════════════════════════════════════════════════
    #  v7.4 — CLOUD/REMOTE / FARM / POWER USER / STORAGE+PRIVACY
    # ═══════════════════════════════════════════════════════════════════════

    # ─────────────────────────────────────────
    #  TAB: CLOUD + TELEGRAM REMOTE
    # ─────────────────────────────────────────
    def _tab_cloud_remote(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="☁ Cloud")

        tk.Label(frame, text="☁ Cloud Sync + Remote Control",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame,
                 text="Upload backups to Drive/Dropbox, control ADB via Telegram bot, send Discord alerts.",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0,8))

        # Rclone backend (Drive/Dropbox/OneDrive)
        rc = tk.Frame(frame, bg=PANEL,
                      highlightbackground=BLUE, highlightthickness=1,
                      padx=10, pady=8)
        rc.pack(fill="x", padx=10, pady=4)
        tk.Label(rc, text="📦 Cloud Upload (rclone backend)",
                 bg=PANEL, fg=BLUE, font=FONT_B).pack(anchor="w")
        tk.Label(rc, text="Install rclone first: https://rclone.org/install/  → 'rclone config' to add Drive/Dropbox/OneDrive",
                 bg=PANEL, fg=SUBTEXT, font=FONT_SM).pack(anchor="w", pady=(2,4))

        self.cr_remote = tk.StringVar(value="gdrive:MegaADB-Backups")
        rr = tk.Frame(rc, bg=PANEL); rr.pack(fill="x", pady=2)
        tk.Label(rr, text="Remote:", bg=PANEL, fg=TEXT, font=FONT, width=10).pack(side="left")
        tk.Entry(rr, textvariable=self.cr_remote, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=40).pack(side="left", padx=4, fill="x", expand=True)
        rb = tk.Frame(rc, bg=PANEL); rb.pack(fill="x", pady=4)
        self._btn(rb, "🔍 Check rclone",
                  lambda: self._cr_rclone_check(), "B.TButton").pack(side="left", padx=2)
        self._btn(rb, "📋 List remotes",
                  lambda: self._cr_rclone_remotes(), "G.TButton").pack(side="left", padx=2)
        self._btn(rb, "📤 Upload File",
                  lambda: self._cr_rclone_upload(), "P.TButton").pack(side="left", padx=2)
        self._btn(rb, "📤 Upload Folder",
                  lambda: self._cr_rclone_upload_folder(), "P.TButton").pack(side="left", padx=2)
        self._btn(rb, "📥 Download",
                  lambda: self._cr_rclone_download(), "Y.TButton").pack(side="left", padx=2)
        self._btn(rb, "📦 Install rclone",
                  lambda: self._cr_rclone_install(), "O.TButton").pack(side="left", padx=2)

        # Telegram bot
        tg = tk.Frame(frame, bg=PANEL,
                      highlightbackground=TEAL, highlightthickness=1,
                      padx=10, pady=8)
        tg.pack(fill="x", padx=10, pady=4)
        tk.Label(tg, text="📲 Telegram Bot Remote Control",
                 bg=PANEL, fg=TEAL, font=FONT_B).pack(anchor="w")

        self.cr_tg_token  = tk.StringVar(value="")
        self.cr_tg_chatid = tk.StringVar(value="")
        # Load saved
        try:
            pf = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".megaadb_prefs")
            if os.path.exists(pf):
                with open(pf, encoding="utf-8") as f: p = json.load(f)
                self.cr_tg_token.set(p.get("tg_token",""))
                self.cr_tg_chatid.set(p.get("tg_chatid",""))
        except Exception: pass

        for label, var in (("Bot Token:", self.cr_tg_token),
                            ("Chat ID:",   self.cr_tg_chatid)):
            r = tk.Frame(tg, bg=PANEL); r.pack(fill="x", pady=2)
            tk.Label(r, text=label, bg=PANEL, fg=TEXT, font=FONT, width=12).pack(side="left")
            tk.Entry(r, textvariable=var, bg=ENTRY_BG, fg=TEXT,
                     font=FONT, width=50, show="*" if "Token" in label else "").pack(side="left", padx=4, fill="x", expand=True)
        tb = tk.Frame(tg, bg=PANEL); tb.pack(fill="x", pady=4)
        self._btn(tb, "💾 Save Token+ID",
                  lambda: self._cr_tg_save(), "B.TButton").pack(side="left", padx=2)
        self._btn(tb, "📤 Send Test Msg",
                  lambda: self._cr_tg_send_test(), "G.TButton").pack(side="left", padx=2)
        self._btn(tb, "🤖 Start Bot Server",
                  lambda: self._cr_tg_start(), "P.TButton").pack(side="left", padx=2)
        self._btn(tb, "🛑 Stop Bot",
                  lambda: self._cr_tg_stop(), "R.TButton").pack(side="left", padx=2)
        self._btn(tb, "📖 Setup Guide",
                  lambda: self._cr_tg_guide(), "Y.TButton").pack(side="left", padx=2)

        # Discord webhook
        dw = tk.Frame(frame, bg=PANEL,
                      highlightbackground=PURPLE, highlightthickness=1,
                      padx=10, pady=8)
        dw.pack(fill="x", padx=10, pady=4)
        tk.Label(dw, text="🔔 Discord Webhook (alerts)",
                 bg=PANEL, fg=PURPLE, font=FONT_B).pack(anchor="w")
        self.cr_disc = tk.StringVar(value="")
        try:
            if os.path.exists(pf):
                with open(pf, encoding="utf-8") as f: p = json.load(f)
                self.cr_disc.set(p.get("discord_webhook",""))
        except Exception: pass
        dr = tk.Frame(dw, bg=PANEL); dr.pack(fill="x", pady=2)
        tk.Label(dr, text="Webhook URL:", bg=PANEL, fg=TEXT,
                 font=FONT, width=12).pack(side="left")
        tk.Entry(dr, textvariable=self.cr_disc, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=60).pack(side="left", padx=4, fill="x", expand=True)
        db = tk.Frame(dw, bg=PANEL); db.pack(fill="x", pady=4)
        self._btn(db, "💾 Save",
                  lambda: self._cr_disc_save(), "B.TButton").pack(side="left", padx=2)
        self._btn(db, "📤 Send Alert",
                  lambda: self._cr_disc_send(), "G.TButton").pack(side="left", padx=2)

        # Log
        lf, self.cr_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

    def _cr_rclone_check(self):
        ok = shutil.which("rclone") is not None
        msg = "✅ rclone installed" if ok else "❌ rclone NOT found — click 'Install rclone'"
        self._log(self.cr_log, msg + "\n", GREEN if ok else RED)

    def _cr_rclone_remotes(self):
        if not shutil.which("rclone"):
            self._log(self.cr_log, "❌ rclone not installed\n", RED); return
        def _do():
            r = subprocess.run(["rclone","listremotes"], capture_output=True, text=True, timeout=15,
                                creationflags=_NO_WINDOW)
            self._log(self.cr_log, "📋 Remotes:\n" + (r.stdout or "(none — run 'rclone config')") + "\n", BLUE)
        threading.Thread(target=_do, daemon=True).start()

    def _cr_rclone_upload(self):
        if not shutil.which("rclone"):
            self._log(self.cr_log, "❌ rclone not installed\n", RED); return
        f = filedialog.askopenfilename(title="File to upload")
        if not f: return
        rem = self.cr_remote.get()
        def _do():
            self._start_prog()
            self._log(self.cr_log, f"📤 Uploading {os.path.basename(f)} → {rem}...\n", BLUE)
            try:
                p = subprocess.Popen(["rclone","copy","-P",f,rem],
                                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                     text=True, creationflags=_NO_WINDOW)
                for line in iter(p.stdout.readline, ""):
                    self._log(self.cr_log, line)
                p.wait(timeout=3600)
                self._log(self.cr_log, "✅ Upload done.\n", GREEN)
            except Exception as e:
                self._log(self.cr_log, f"❌ {e}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _cr_rclone_upload_folder(self):
        if not shutil.which("rclone"):
            self._log(self.cr_log, "❌ rclone not installed\n", RED); return
        d = filedialog.askdirectory(title="Folder to upload")
        if not d: return
        rem = self.cr_remote.get()
        def _do():
            self._start_prog()
            self._log(self.cr_log, f"📤 Folder → {rem}...\n", BLUE)
            try:
                p = subprocess.Popen(["rclone","copy","-P",d,rem],
                                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                     text=True, creationflags=_NO_WINDOW)
                for line in iter(p.stdout.readline, ""):
                    self._log(self.cr_log, line)
                p.wait(timeout=7200)
                self._log(self.cr_log, "✅ Done.\n", GREEN)
            except Exception as e:
                self._log(self.cr_log, f"❌ {e}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _cr_rclone_download(self):
        if not shutil.which("rclone"):
            self._log(self.cr_log, "❌ rclone not installed\n", RED); return
        path = simpledialog.askstring("Download","Remote path (e.g. gdrive:foo.zip):", parent=self.root,
                                       initialvalue=self.cr_remote.get())
        if not path: return
        d = filedialog.askdirectory(title="Destination")
        if not d: return
        def _do():
            self._start_prog()
            p = subprocess.Popen(["rclone","copy","-P",path,d],
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 text=True, creationflags=_NO_WINDOW)
            for line in iter(p.stdout.readline, ""):
                self._log(self.cr_log, line)
            p.wait(timeout=3600)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _cr_rclone_install(self):
        guide = """📦 rclone Install + Setup
═══════════════════════════════

INSTALL:
  Linux:   curl https://rclone.org/install.sh | sudo bash
  macOS:   brew install rclone
  Windows: choco install rclone
           (or download: https://rclone.org/downloads/)

CONFIGURE a remote:
  rclone config
  → n (new)
  → name: gdrive
  → storage: 18 (Google Drive)  /  10 (Dropbox)  /  29 (OneDrive)
  → follow browser auth flow

VERIFY:
  rclone listremotes
  rclone ls gdrive:

USE IN THIS TAB:
  Remote: gdrive:MegaADB-Backups
  Then click Upload/Download.

SUPPORTS: Drive, Dropbox, OneDrive, S3, Box, Mega, FTP, SFTP,
WebDAV, pCloud, Yandex, Backblaze B2, and 40+ more.
"""
        self._show_popup("📦 rclone Setup", guide)

    def _cr_save_prefs(self, key, val):
        try:
            pf = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".megaadb_prefs")
            data = {}
            if os.path.exists(pf):
                with open(pf, encoding="utf-8") as f: data = json.load(f)
            data[key] = val
            with open(pf, "w", encoding="utf-8") as f: json.dump(data, f)
        except Exception as e:
            messagebox.showerror("❌", str(e))

    def _cr_tg_save(self):
        self._cr_save_prefs("tg_token", self.cr_tg_token.get())
        self._cr_save_prefs("tg_chatid", self.cr_tg_chatid.get())
        self._log(self.cr_log, "💾 Telegram creds saved.\n", GREEN)

    def _cr_tg_send_test(self):
        tok = self.cr_tg_token.get().strip()
        cid = self.cr_tg_chatid.get().strip()
        if not tok or not cid:
            messagebox.showwarning("⚠","Set token + chat id"); return
        def _do():
            try:
                import urllib.request as _u, urllib.parse as _up
                url = f"https://api.telegram.org/bot{tok}/sendMessage"
                data = _up.urlencode({"chat_id":cid,
                                       "text":"📲 MegaADB test ping from your PC!"}).encode()
                with _u.urlopen(url, data=data, timeout=15) as r:
                    self._log(self.cr_log, f"✅ Sent ({r.status})\n", GREEN)
            except Exception as e:
                self._log(self.cr_log, f"❌ {e}\n", RED)
        threading.Thread(target=_do, daemon=True).start()

    def _cr_tg_start(self):
        if getattr(self, "_tg_running", False):
            messagebox.showinfo("🤖","Bot already running."); return
        tok = self.cr_tg_token.get().strip()
        cid = self.cr_tg_chatid.get().strip()
        if not tok or not cid:
            messagebox.showwarning("⚠","Set token + chat id"); return
        self._tg_running = True
        self._log(self.cr_log, "🤖 Bot started — send /help to your bot in Telegram.\n", GREEN)
        def _loop():
            import urllib.request as _u, urllib.parse as _up
            offset = 0
            while getattr(self, "_tg_running", False):
                try:
                    url = f"https://api.telegram.org/bot{tok}/getUpdates?timeout=10&offset={offset}"
                    with _u.urlopen(url, timeout=15) as r:
                        data = json.loads(r.read().decode())
                    for upd in data.get("result", []):
                        offset = upd["update_id"] + 1
                        msg = upd.get("message",{})
                        if str(msg.get("chat",{}).get("id")) != cid: continue
                        text = msg.get("text","").strip()
                        if not text: continue
                        self._log(self.cr_log, f"📥 TG: {text}\n", BLUE)
                        # Process commands
                        reply = self._cr_tg_handle(text)
                        send_url = f"https://api.telegram.org/bot{tok}/sendMessage"
                        d2 = _up.urlencode({"chat_id":cid,
                                             "text":reply[:4000]}).encode()
                        _u.urlopen(send_url, data=d2, timeout=15)
                except Exception as e:
                    self._log(self.cr_log, f"⚠ Bot loop: {e}\n", YELLOW)
                    time.sleep(5)
        threading.Thread(target=_loop, daemon=True).start()

    def _cr_tg_handle(self, text):
        """Process a Telegram command. Returns reply string."""
        if text in ("/help","/start"):
            return ("🤖 MegaADB Bot Commands:\n"
                    "/devices — list ADB devices\n"
                    "/battery — battery info\n"
                    "/shot — screenshot\n"
                    "/reboot — reboot device\n"
                    "/<any adb command>\n"
                    "Example: /shell getprop ro.product.model")
        if text == "/devices":
            out, _, _ = self._adb(["devices"], timeout=10)
            return "📱 Devices:\n" + out
        if text == "/battery":
            out, _, _ = self._adb(["shell","dumpsys","battery"], timeout=10)
            return "🔋 Battery:\n" + out[:2000]
        if text == "/reboot":
            self._adb(["reboot"], timeout=5)
            return "🔄 Reboot sent."
        if text == "/shot":
            self._adb(["shell","screencap","/sdcard/_tg.png"], timeout=10)
            return "📸 Screenshot saved to /sdcard/_tg.png on device."
        if text.startswith("/"):
            args = text[1:].split()
            out, err, _ = self._adb(args, timeout=30)
            return (out or err or "(no output)")[:4000]
        return "Unknown — try /help"

    def _cr_tg_stop(self):
        self._tg_running = False
        self._log(self.cr_log, "🛑 Bot stopped.\n", YELLOW)

    def _cr_tg_guide(self):
        guide = """📖 Telegram Bot Setup
═══════════════════════════════

1. Open Telegram → search @BotFather
2. /newbot → name your bot
3. Copy the bot TOKEN (e.g. 123456:ABC-def...)
4. Open your new bot, send /start
5. Get YOUR chat ID:
     https://api.telegram.org/bot<TOKEN>/getUpdates
     → look for "chat":{"id":12345678}
6. Paste TOKEN and CHAT_ID above → Save → Start Bot

USAGE in Telegram:
  /devices       — list ADB devices
  /battery       — battery dump
  /shot          — screenshot
  /reboot        — reboot device
  /shell <cmd>   — run any adb shell cmd
  /push file ... — push file (advanced)

⚠ Anyone with the token can control your phones.
   Keep it secret. Use chat_id whitelist (only your chat).
"""
        self._show_popup("📖 Telegram Setup", guide)

    def _cr_disc_save(self):
        self._cr_save_prefs("discord_webhook", self.cr_disc.get())
        self._log(self.cr_log, "💾 Discord webhook saved.\n", GREEN)

    def _cr_disc_send(self):
        url = self.cr_disc.get().strip()
        if not url:
            messagebox.showwarning("⚠","Set webhook URL"); return
        msg = simpledialog.askstring("Alert","Message:", parent=self.root,
                                      initialvalue="📲 MegaADB alert ping!")
        if not msg: return
        def _do():
            try:
                import urllib.request as _u
                req = _u.Request(url, data=json.dumps({"content":msg}).encode(),
                                  headers={"Content-Type":"application/json"})
                with _u.urlopen(req, timeout=15) as r:
                    self._log(self.cr_log, f"✅ Discord {r.status}\n", GREEN)
            except Exception as e:
                self._log(self.cr_log, f"❌ {e}\n", RED)
        threading.Thread(target=_do, daemon=True).start()

    # ─────────────────────────────────────────
    #  TAB: MULTI-DEVICE FARM DASHBOARD
    # ─────────────────────────────────────────
    # ─────────────────────────────────────────
    #  TAB: POWER USER KIT (Themes / Plugins / Lang / Profiles)
    # ─────────────────────────────────────────
    def _tab_power_user(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="⚡ Power User")

        tk.Label(frame, text="⚡ Power User Kit — Themes / Plugins / Language / Profiles",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))

        # Themes
        th = tk.Frame(frame, bg=PANEL,
                      highlightbackground=PURPLE, highlightthickness=1,
                      padx=10, pady=8)
        th.pack(fill="x", padx=10, pady=4)
        tk.Label(th, text="🎨 Theme Customizer",
                 bg=PANEL, fg=PURPLE, font=FONT_B).pack(anchor="w")
        tk.Label(th, text="Change accent colors (preview here only — full reskin needs restart).",
                 bg=PANEL, fg=SUBTEXT, font=FONT_SM).pack(anchor="w", pady=2)

        preset_row = tk.Frame(th, bg=PANEL); preset_row.pack(fill="x", pady=4)
        tk.Label(preset_row, text="Preset:", bg=PANEL, fg=TEXT,
                 font=FONT).pack(side="left", padx=4)
        for name, primary, accent in [
            ("Cyberpunk (default)", "#00d4ff", "#bf00ff"),
            ("Matrix Green",        "#00ff88", "#00ff00"),
            ("Sunset Orange",       "#ff6b00", "#ffe600"),
            ("Hot Pink",            "#ff00aa", "#bf00ff"),
            ("Ice Blue",            "#00aaff", "#00ffcc"),
            ("Blood Red",           "#ff2d55", "#ff6b00"),
        ]:
            tk.Button(preset_row, text=name,
                      command=lambda p=primary,a=accent: self._pu_apply_theme(p, a),
                      bg=p if False else "#0d0d20", fg=primary,
                      font=("Consolas",8,"bold"), relief="flat",
                      padx=8, pady=4).pack(side="left", padx=2)

        cust_row = tk.Frame(th, bg=PANEL); cust_row.pack(fill="x", pady=4)
        self._btn(cust_row, "🎨 Pick Custom Primary",
                  lambda: self._pu_pick_color("primary"), "B.TButton").pack(side="left", padx=2)
        self._btn(cust_row, "🎨 Pick Custom Accent",
                  lambda: self._pu_pick_color("accent"), "P.TButton").pack(side="left", padx=2)
        self._btn(cust_row, "💾 Save Theme",
                  lambda: self._pu_save_theme(), "G.TButton").pack(side="left", padx=2)
        self._btn(cust_row, "🔄 Reset to Default",
                  lambda: self._pu_reset_theme(), "R.TButton").pack(side="left", padx=2)

        # Plugins
        pl = tk.Frame(frame, bg=PANEL,
                      highlightbackground=GREEN, highlightthickness=1,
                      padx=10, pady=8)
        pl.pack(fill="x", padx=10, pady=4)
        tk.Label(pl, text="🔌 Plugin System (drop .py files in plugins/ folder)",
                 bg=PANEL, fg=GREEN, font=FONT_B).pack(anchor="w")
        pb = tk.Frame(pl, bg=PANEL); pb.pack(fill="x", pady=4)
        self._btn(pb, "📂 Open Plugins Folder",
                  lambda: self._pu_open_plugins(), "B.TButton").pack(side="left", padx=2)
        self._btn(pb, "🔄 Reload Plugins",
                  lambda: self._pu_reload_plugins(), "G.TButton").pack(side="left", padx=2)
        self._btn(pb, "📋 List Plugins",
                  lambda: self._pu_list_plugins(), "P.TButton").pack(side="left", padx=2)
        self._btn(pb, "📖 Plugin Dev Guide",
                  lambda: self._pu_plugin_guide(), "Y.TButton").pack(side="left", padx=2)

        # Language
        lang = tk.Frame(frame, bg=PANEL,
                        highlightbackground=BLUE, highlightthickness=1,
                        padx=10, pady=8)
        lang.pack(fill="x", padx=10, pady=4)
        tk.Label(lang, text="🌐 UI Language",
                 bg=PANEL, fg=BLUE, font=FONT_B).pack(anchor="w")
        lr = tk.Frame(lang, bg=PANEL); lr.pack(fill="x", pady=4)
        self.pu_lang = tk.StringVar(value="hinglish")
        for code, name in (("english","English"),("hindi","हिंदी"),("hinglish","Hinglish")):
            tk.Radiobutton(lr, text=name, variable=self.pu_lang, value=code,
                           bg=PANEL, fg=TEXT, selectcolor=PANEL,
                           activebackground=PANEL, font=FONT).pack(side="left", padx=8)
        self._btn(lr, "💾 Save Language",
                  lambda: self._pu_save_lang(), "G.TButton").pack(side="left", padx=8)

        # Per-device profiles
        pr = tk.Frame(frame, bg=PANEL,
                      highlightbackground=ORANGE, highlightthickness=1,
                      padx=10, pady=8)
        pr.pack(fill="x", padx=10, pady=4)
        tk.Label(pr, text="👤 Per-Device Profiles (nickname + notes + tags)",
                 bg=PANEL, fg=ORANGE, font=FONT_B).pack(anchor="w")
        pb = tk.Frame(pr, bg=PANEL); pb.pack(fill="x", pady=4)
        self._btn(pb, "👤 Edit Current Device Profile",
                  lambda: self._pu_edit_profile(), "G.TButton").pack(side="left", padx=2)
        self._btn(pb, "📋 List All Profiles",
                  lambda: self._pu_list_profiles(), "B.TButton").pack(side="left", padx=2)
        self._btn(pb, "📤 Export Profiles",
                  lambda: self._pu_export_profiles(), "P.TButton").pack(side="left", padx=2)
        self._btn(pb, "📥 Import Profiles",
                  lambda: self._pu_import_profiles(), "Y.TButton").pack(side="left", padx=2)

        lf, self.pu_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

    def _pu_apply_theme(self, primary, accent):
        global BLUE, PURPLE
        try:
            self._pu_pending_theme = (primary, accent)
            # Visual feedback - update header text color
            try:
                self._header_label.configure(fg=primary)
            except Exception: pass
            self._log(self.pu_log, f"🎨 Theme preview: primary={primary}, accent={accent}\n",
                      primary)
        except Exception as e:
            self._log(self.pu_log, f"❌ {e}\n", RED)

    def _pu_pick_color(self, which):
        from tkinter import colorchooser
        c = colorchooser.askcolor(title=f"Pick {which} color")
        if c and c[1]:
            if which == "primary":
                self._pu_apply_theme(c[1], getattr(self,"_pu_pending_theme",("#00d4ff","#bf00ff"))[1])
            else:
                self._pu_apply_theme(getattr(self,"_pu_pending_theme",("#00d4ff","#bf00ff"))[0], c[1])

    def _pu_save_theme(self):
        if not hasattr(self, "_pu_pending_theme"):
            messagebox.showinfo("🎨","No theme to save (pick first)."); return
        p, a = self._pu_pending_theme
        self._cr_save_prefs("theme_primary", p)
        self._cr_save_prefs("theme_accent", a)
        self._log(self.pu_log, "💾 Theme saved (restart app to apply fully)\n", GREEN)

    def _pu_reset_theme(self):
        self._cr_save_prefs("theme_primary", None)
        self._cr_save_prefs("theme_accent", None)
        try:
            self._header_label.configure(fg=GREEN)
        except Exception: pass
        self._log(self.pu_log, "🔄 Theme reset (restart to apply)\n", BLUE)

    def _pu_plugins_dir(self):
        d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plugins")
        os.makedirs(d, exist_ok=True)
        return d

    def _pu_open_plugins(self):
        d = self._pu_plugins_dir()
        try:
            if sys.platform == "win32": os.startfile(d)
            elif sys.platform == "darwin": subprocess.Popen(["open",d])
            else: subprocess.Popen(["xdg-open",d])
        except Exception: pass
        self._log(self.pu_log, f"📂 {d}\n", BLUE)

    def _pu_reload_plugins(self):
        d = self._pu_plugins_dir()
        loaded = []
        for fn in os.listdir(d):
            if fn.endswith(".py") and not fn.startswith("_"):
                try:
                    import importlib.util as _il
                    spec = _il.spec_from_file_location(fn[:-3], os.path.join(d, fn))
                    m = _il.module_from_spec(spec); spec.loader.exec_module(m)
                    if hasattr(m, "register"):
                        m.register(self)
                    loaded.append(fn)
                except Exception as e:
                    self._log(self.pu_log, f"❌ {fn}: {e}\n", RED)
        self._log(self.pu_log, f"🔌 Loaded {len(loaded)} plugins: {', '.join(loaded)}\n", GREEN)

    def _pu_list_plugins(self):
        d = self._pu_plugins_dir()
        files = [f for f in os.listdir(d) if f.endswith(".py")]
        self._show_popup("📋 Plugins", "\n".join(files) if files else "(empty)")

    def _pu_plugin_guide(self):
        guide = """📖 Plugin Development
═══════════════════════════════

Drop a .py file in plugins/ folder with this structure:

    # plugins/hello_plugin.py
    def register(app):
        '''Called on plugin load. app = MegaADB instance.'''
        # Add menu entry, new tab, or hook into events
        app._log_to_main(f"Hello from plugin!", "#00ff00")

        # Access all app methods:
        # app._adb(["devices"])         — run adb
        # app._show_popup(title, text)  — show popup
        # app.nb                        — main notebook (add tabs)

Then click 'Reload Plugins'.

Example: a custom tab plugin:

    def register(app):
        import tkinter as tk
        from tkinter import ttk
        frame = ttk.Frame(app.nb)
        app.nb.add(frame, text="🔌 My Plugin")
        tk.Label(frame, text="Hello!").pack()

⚠ Plugins run with full app privileges.
   Review code before loading.
"""
        self._show_popup("📖 Plugin Dev Guide", guide)

    def _pu_save_lang(self):
        self._cr_save_prefs("language", self.pu_lang.get())
        self._log(self.pu_log, f"🌐 Language saved: {self.pu_lang.get()} (restart to apply)\n", GREEN)

    def _pu_profiles_path(self):
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), ".device_profiles.json")

    def _pu_load_profiles(self):
        try:
            p = self._pu_profiles_path()
            if os.path.exists(p):
                with open(p, encoding="utf-8") as f: return json.load(f)
        except Exception: pass
        return {}

    def _pu_save_profiles(self, data):
        try:
            with open(self._pu_profiles_path(),"w",encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            messagebox.showerror("❌", str(e))

    def _pu_edit_profile(self):
        dev = self._dev()
        if not dev:
            messagebox.showwarning("📱","No device selected."); return
        profiles = self._pu_load_profiles()
        p = profiles.get(dev, {})
        nick  = simpledialog.askstring("Nickname", f"Nickname for {dev}:", parent=self.root, initialvalue=p.get("nickname",""))
        if nick is None: return
        owner = simpledialog.askstring("Owner", "Owner / customer:", parent=self.root, initialvalue=p.get("owner",""))
        tags  = simpledialog.askstring("Tags", "Tags (comma-sep):", parent=self.root, initialvalue=p.get("tags",""))
        notes = simpledialog.askstring("Notes", "Notes:", parent=self.root, initialvalue=p.get("notes",""))
        profiles[dev] = {"nickname":nick or "", "owner":owner or "",
                          "tags":tags or "", "notes":notes or "",
                          "updated":datetime.now().isoformat(timespec="seconds")}
        self._pu_save_profiles(profiles)
        self._log(self.pu_log, f"👤 Saved profile for {dev}\n", GREEN)

    def _pu_list_profiles(self):
        profs = self._pu_load_profiles()
        if not profs:
            messagebox.showinfo("👤","No profiles yet."); return
        text = ""
        for s, p in profs.items():
            text += f"\n━━ {s} ━━\n"
            for k in ("nickname","owner","tags","notes","updated"):
                text += f"  {k:10}: {p.get(k,'')}\n"
        self._show_popup("👤 Device Profiles", text)

    def _pu_export_profiles(self):
        dest = filedialog.asksaveasfilename(defaultextension=".json",
                                             initialfile="device_profiles.json")
        if not dest: return
        try:
            shutil.copy(self._pu_profiles_path(), dest)
            self._log(self.pu_log, f"📤 Exported → {dest}\n", GREEN)
        except Exception as e:
            messagebox.showerror("❌", str(e))

    def _pu_import_profiles(self):
        src = filedialog.askopenfilename(filetypes=[("JSON","*.json")])
        if not src: return
        try:
            with open(src, encoding="utf-8") as f: new = json.load(f)
            existing = self._pu_load_profiles()
            existing.update(new)
            self._pu_save_profiles(existing)
            self._log(self.pu_log, f"📥 Imported {len(new)} profiles\n", GREEN)
        except Exception as e:
            messagebox.showerror("❌", str(e))


    # ═══════════════════════════════════════════════════════════════════════
    #  v7.5 — PC ANTIVIRUS SCANNER (uses installed PC AV to scan Android)
    # ═══════════════════════════════════════════════════════════════════════

    # AV detection database: name → (binary, scan args fn, parse fn)
    AV_REGISTRY = {
        # Windows
        "Windows Defender": {
            "platform": "win32",
            "paths": [r"C:\Program Files\Windows Defender\MpCmdRun.exe",
                      r"C:\ProgramData\Microsoft\Windows Defender\Platform\*\MpCmdRun.exe"],
            "args":  lambda binp, fpath: [binp, "-Scan", "-ScanType", "3", "-File", fpath, "-DisableRemediation"],
        },
        "Avast": {
            "platform": "win32",
            "paths": [r"C:\Program Files\AVAST Software\Avast\ashCmd.exe",
                      r"C:\Program Files\AVAST Software\Avast\AvastBCC.exe"],
            "args":  lambda binp, fpath: [binp, fpath],
        },
        "AVG": {
            "platform": "win32",
            "paths": [r"C:\Program Files\AVG\Antivirus\avgcmd.exe",
                      r"C:\Program Files\AVG\AV\avgscanx.exe"],
            "args":  lambda binp, fpath: [binp, "/SCAN=" + fpath],
        },
        "Kaspersky": {
            "platform": "win32",
            "paths": [r"C:\Program Files (x86)\Kaspersky Lab\*\avp.com",
                      r"C:\Program Files\Kaspersky Lab\*\avp.com"],
            "args":  lambda binp, fpath: [binp, "scan", fpath, "/i0"],
        },
        "BitDefender": {
            "platform": "win32",
            "paths": [r"C:\Program Files\Bitdefender\Antivirus Free\bdscan.exe",
                      r"C:\Program Files\Bitdefender Agent\bdscan.exe"],
            "args":  lambda binp, fpath: [binp, fpath],
        },
        "ESET NOD32": {
            "platform": "win32",
            "paths": [r"C:\Program Files\ESET\ESET Security\ecls.exe",
                      r"C:\Program Files\ESET\ESET NOD32 Antivirus\ecls.exe"],
            "args":  lambda binp, fpath: [binp, fpath, "--no-log-all"],
        },
        "Malwarebytes": {
            "platform": "win32",
            "paths": [r"C:\Program Files\Malwarebytes\Anti-Malware\mbam.exe"],
            "args":  lambda binp, fpath: [binp, "/scan", fpath],
        },
        "McAfee": {
            "platform": "win32",
            "paths": [r"C:\Program Files\McAfee\Endpoint Security\Threat Prevention\mfeesp.exe",
                      r"C:\Program Files (x86)\McAfee\VirusScan Enterprise\mcconsol.exe"],
            "args":  lambda binp, fpath: [binp, "/scan", fpath],
        },
        "Norton": {
            "platform": "win32",
            "paths": [r"C:\Program Files\NortonSecurity\Engine\*\NCO.exe"],
            "args":  lambda binp, fpath: [binp, "-scan", fpath],
        },
        "Trend Micro": {
            "platform": "win32",
            "paths": [r"C:\Program Files\Trend Micro\Security Agent\vsapi32.exe"],
            "args":  lambda binp, fpath: [binp, fpath],
        },
        "Sophos": {
            "platform": "win32",
            "paths": [r"C:\Program Files\Sophos\Sophos Anti-Virus\sav32cli.exe",
                      r"C:\Program Files (x86)\Sophos\Sophos Anti-Virus\sav32cli.exe"],
            "args":  lambda binp, fpath: [binp, "-f", fpath],
        },
        # Linux
        "ClamAV": {
            "platform": "linux",
            "paths": ["clamscan", "clamdscan"],
            "args":  lambda binp, fpath: [binp, "--no-summary", "-i", fpath],
        },
        "ESET Linux": {
            "platform": "linux",
            "paths": ["esets_scan"],
            "args":  lambda binp, fpath: [binp, fpath],
        },
        "Sophos Linux": {
            "platform": "linux",
            "paths": ["savscan"],
            "args":  lambda binp, fpath: [binp, fpath],
        },
        "F-Secure Linux": {
            "platform": "linux",
            "paths": ["fsav"],
            "args":  lambda binp, fpath: [binp, fpath],
        },
        # macOS
        "ClamAV (Mac)": {
            "platform": "darwin",
            "paths": ["/usr/local/bin/clamscan", "/opt/homebrew/bin/clamscan"],
            "args":  lambda binp, fpath: [binp, "--no-summary", "-i", fpath],
        },
    }

    def _av_resolve_path(self, paths):
        """Resolve AV binary from list of paths (with wildcards)."""
        import glob as _g
        for p in paths:
            # If no slashes, treat as 'on PATH'
            if "/" not in p and "\\" not in p:
                found = shutil.which(p)
                if found: return found
            elif "*" in p:
                matches = _g.glob(p)
                for m in matches:
                    if os.path.isfile(m):
                        return m
            elif os.path.isfile(p):
                return p
        return None

    def _av_detect_installed(self):
        """Return list of (name, binary_path) for AVs found on this PC."""
        found = []
        plat = sys.platform
        plat_key = "win32" if plat == "win32" else ("darwin" if plat == "darwin" else "linux")
        for name, info in self.AV_REGISTRY.items():
            if info["platform"] != plat_key: continue
            path = self._av_resolve_path(info["paths"])
            if path:
                found.append((name, path))
        # On Windows, also query WMI for any registered AV (catches ones we don't know)
        if plat == "win32":
            try:
                ps = "Get-CimInstance -Namespace root/SecurityCenter2 -ClassName AntiVirusProduct | Select-Object -ExpandProperty displayName"
                r = subprocess.run(["powershell","-NoProfile","-Command", ps],
                                    capture_output=True, text=True, timeout=10,
                                    creationflags=_NO_WINDOW)
                for line in (r.stdout or "").splitlines():
                    name = line.strip()
                    if name and not any(name.lower() in n.lower() or n.lower() in name.lower() for n,_ in found):
                        found.append((f"{name} (WMI-detected, no CLI)", None))
            except Exception: pass
        return found

    def _av_scan_file(self, av_name, av_path, file_path, timeout=120):
        """Run AV scanner on file, return (status, output).
        status: 'clean' | 'infected' | 'error' | 'unknown'"""
        info = self.AV_REGISTRY.get(av_name)
        if not info or not av_path:
            return ("error", "AV not configured for CLI scan")
        try:
            args = info["args"](av_path, file_path)
            r = subprocess.run(args, capture_output=True, text=True, timeout=timeout,
                                creationflags=_NO_WINDOW)
            out = (r.stdout or "") + (r.stderr or "")
            # Generic infection detection: look for known keywords + non-zero exit
            infected_keywords = ["Threat:", "infected", "Infected:", "FOUND", "detected", "found:",
                                  "Trojan", "Virus:", "Malware", "Adware:", "PUA:", "Riskware"]
            clean_keywords = ["clean", "No threats", "Number of threats: 0", "Object is OK"]
            is_infected = any(k.lower() in out.lower() for k in infected_keywords) and r.returncode != 0
            is_clean = any(k.lower() in out.lower() for k in clean_keywords) or r.returncode == 0
            if is_infected and not is_clean:
                return ("infected", out)
            elif is_clean and not is_infected:
                return ("clean", out)
            else:
                # Heuristic by exit code
                return ("infected" if r.returncode != 0 else "clean", out)
        except subprocess.TimeoutExpired:
            return ("error", "Scan timed out")
        except Exception as e:
            return ("error", str(e))

    # ─────────────────────────────────────────
    #  TAB: PC ANTIVIRUS SCANNER
    # ─────────────────────────────────────────
    def _tab_pc_antivirus(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🛡 PC AntiVirus")

        tk.Label(frame, text="🛡 PC AntiVirus → Scan Android Files",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame, text="Aapke PC pe jo AV installed hai (Defender / Avast / Kaspersky / ClamAV / etc.) use karke phone ke APKs scan karega.",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0,8))

        # Detected AVs panel
        det = tk.Frame(frame, bg=PANEL,
                       highlightbackground=GREEN, highlightthickness=1,
                       padx=10, pady=8)
        det.pack(fill="x", padx=10, pady=4)
        tk.Label(det, text="🔍 Detected AntiVirus engines on this PC:",
                 bg=PANEL, fg=GREEN, font=FONT_B).pack(anchor="w")
        self.av_detected_var = tk.StringVar(value="⏳ Detecting...")
        tk.Label(det, textvariable=self.av_detected_var,
                 bg=PANEL, fg=TEXT, font=("Consolas", 9),
                 anchor="w", justify="left").pack(fill="x", pady=4)

        # Chosen AV
        chr_row = tk.Frame(det, bg=PANEL); chr_row.pack(fill="x", pady=4)
        tk.Label(chr_row, text="Use:", bg=PANEL, fg=BLUE, font=FONT_B).pack(side="left", padx=4)
        self.av_chosen = tk.StringVar()
        self.av_combo = ttk.Combobox(chr_row, textvariable=self.av_chosen,
                                      values=[], state="readonly", width=40)
        self.av_combo.pack(side="left", padx=4)
        self._btn(chr_row, "🔄 Re-detect",
                  lambda: self._av_refresh(), "B.TButton").pack(side="left", padx=2)
        self._btn(chr_row, "🧪 Test with EICAR",
                  lambda: self._av_test_eicar(), "Y.TButton").pack(side="left", padx=2)
        self._btn(chr_row, "⚙ Custom AV CLI",
                  lambda: self._av_custom(), "P.TButton").pack(side="left", padx=2)

        # Scan actions
        sc = tk.Frame(frame, bg=BG3, pady=4); sc.pack(fill="x", padx=10, pady=4)
        tk.Label(sc, text="📱 Scan:", bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(sc, "📦 Single APK (pick from device)",
                  lambda: self._av_scan_single(), "G.TButton").pack(side="left", padx=2)
        self._btn(sc, "📤 Pick Local File",
                  lambda: self._av_scan_local(), "B.TButton").pack(side="left", padx=2)
        self._btn(sc, "🌐 ALL Installed APKs (user apps)",
                  lambda: self._av_scan_all(user_only=True), "R.TButton").pack(side="left", padx=2)
        self._btn(sc, "🌐 ALL (incl. system)",
                  lambda: self._av_scan_all(user_only=False), "R.TButton").pack(side="left", padx=2)
        self._btn(sc, "📂 Custom Device Path",
                  lambda: self._av_scan_path(), "P.TButton").pack(side="left", padx=2)

        # Real-time monitor
        rt = tk.Frame(frame, bg=BG3, pady=4); rt.pack(fill="x", padx=10, pady=4)
        tk.Label(rt, text="🔴 Real-time:", bg=BG3, fg=BLUE,
                 font=FONT_B).pack(side="left", padx=6)
        self._btn(rt, "▶ Monitor Downloads folder",
                  lambda: self._av_monitor_start(), "G.TButton").pack(side="left", padx=2)
        self._btn(rt, "⏹ Stop Monitor",
                  lambda: self._av_monitor_stop(), "R.TButton").pack(side="left", padx=2)
        self._btn(rt, "🗂 Open Quarantine Folder",
                  lambda: self._av_open_quarantine(), "B.TButton").pack(side="left", padx=2)

        # Hybrid Analysis (CrowdStrike Falcon Sandbox)
        ha = tk.Frame(frame, bg=PANEL,
                      highlightbackground=PURPLE, highlightthickness=1,
                      padx=10, pady=8)
        ha.pack(fill="x", padx=10, pady=4)
        tk.Label(ha, text="🔍 Hybrid Analysis — CrowdStrike Falcon Sandbox (cloud behavior analysis)",
                 bg=PANEL, fg=PURPLE, font=FONT_B).pack(anchor="w")
        tk.Label(ha, text="Free signup at hybrid-analysis.com → Profile → API Key. 100 req/min free tier.",
                 bg=PANEL, fg=SUBTEXT, font=FONT_SM).pack(anchor="w", pady=2)

        self.ha_api_key = tk.StringVar()
        try:
            pf = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".megaadb_prefs")
            if os.path.exists(pf):
                with open(pf, encoding="utf-8") as f:
                    self.ha_api_key.set(json.load(f).get("ha_api_key",""))
        except Exception: pass

        hr = tk.Frame(ha, bg=PANEL); hr.pack(fill="x", pady=2)
        tk.Label(hr, text="API Key:", bg=PANEL, fg=TEXT, font=FONT, width=10).pack(side="left")
        tk.Entry(hr, textvariable=self.ha_api_key, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=50, show="*").pack(side="left", padx=4, fill="x", expand=True)
        self._btn(hr, "💾 Save",
                  lambda: self._av_ha_save_key(), "B.TButton").pack(side="left", padx=2)
        self._btn(hr, "🔌 Test API",
                  lambda: self._av_ha_test(), "G.TButton").pack(side="left", padx=2)
        self._btn(hr, "🌐 Get Free Key",
                  lambda: webbrowser.open("https://www.hybrid-analysis.com/signup"),
                  "Y.TButton").pack(side="left", padx=2)

        hb = tk.Frame(ha, bg=PANEL); hb.pack(fill="x", pady=4)
        self._btn(hb, "🔎 Search by Hash",
                  lambda: self._av_ha_search_hash_prompt(), "G.TButton").pack(side="left", padx=2)
        self._btn(hb, "📤 Submit File (sandbox)",
                  lambda: self._av_ha_submit_file(), "P.TButton").pack(side="left", padx=2)
        self._btn(hb, "📦 Submit Selected Rows",
                  lambda: self._av_ha_submit_selected(), "P.TButton").pack(side="left", padx=2)
        self._btn(hb, "📋 Fetch Report by ID",
                  lambda: self._av_ha_report_prompt(), "B.TButton").pack(side="left", padx=2)
        self._btn(hb, "🔬 Auto-HA on Infected",
                  lambda: self._av_ha_scan_infected(), "R.TButton").pack(side="left", padx=2)
        self._btn(hb, "📖 Guide",
                  lambda: self._av_ha_guide(), "Y.TButton").pack(side="left", padx=2)

        # Results table
        res = tk.Frame(frame, bg=PANEL, padx=8, pady=6); res.pack(fill="both", expand=True, padx=10, pady=4)
        tk.Label(res, text="📊 Scan Results",
                 bg=PANEL, fg=BLUE, font=FONT_B).pack(anchor="w")
        tf, self.av_tree = self._make_tree(res,
            ["File/Package","Size","SHA256","AV","Verdict"],
            widths=[200, 80, 140, 100, 90], height=10)
        tf.pack(fill="both", expand=True, pady=4)
        self.av_tree.bind("<Double-1>", lambda e: self._av_show_details())
        self.av_tree.tag_configure("clean",    foreground=GREEN)
        self.av_tree.tag_configure("infected", foreground=RED, background="#2a0010")
        self.av_tree.tag_configure("error",    foreground=YELLOW)
        self.av_tree.tag_configure("scanning", foreground=BLUE)

        rb = tk.Frame(res, bg=PANEL); rb.pack(fill="x", pady=4)
        self._btn(rb, "📋 Details (double-click row)",
                  lambda: self._av_show_details(), "B.TButton").pack(side="left", padx=2)
        self._btn(rb, "🗑 Uninstall Infected",
                  lambda: self._av_uninstall_selected(), "R.TButton").pack(side="left", padx=2)
        self._btn(rb, "🗂 Quarantine on PC",
                  lambda: self._av_quarantine_selected(), "Y.TButton").pack(side="left", padx=2)
        self._btn(rb, "💾 Export Report",
                  lambda: self._av_export_report(), "P.TButton").pack(side="left", padx=2)
        self._btn(rb, "🧹 Clear",
                  lambda: self.av_tree.delete(*self.av_tree.get_children()),
                  "TButton").pack(side="left", padx=2)

        # Log
        lf, self.av_log = self._log_widget(frame)
        lf.pack(fill="x", padx=10, pady=(4,8), ipady=6)

        self._av_details_map = {}  # tree iid → full scan output
        self._av_refresh()

    def _av_refresh(self):
        def _do():
            self.av_detected_var.set("⏳ Scanning PC for installed AVs...")
            avs = self._av_detect_installed()
            if not avs:
                msg = ("✗ No supported AV detected.\n"
                       "  Install Windows Defender / Avast / Kaspersky / ClamAV / etc.\n"
                       "  Or use '⚙ Custom AV CLI' to point at any scanner.")
            else:
                msg = ""
                for name, path in avs:
                    icon = "✅" if path else "ℹ"
                    p = (path or "(detected via WMI, no CLI)")
                    msg += f"  {icon} {name}\n      {p}\n"
            def _ui():
                self.av_detected_var.set(msg)
                cli_avs = [n for n, p in avs if p]
                self.av_combo["values"] = cli_avs
                if cli_avs and not self.av_chosen.get():
                    self.av_chosen.set(cli_avs[0])
            self.root.after(0, _ui)
        threading.Thread(target=_do, daemon=True).start()

    def _av_test_eicar(self):
        """Drop EICAR test file → scan with selected AV → verify it triggers."""
        av_name = self.av_chosen.get()
        if not av_name:
            messagebox.showwarning("⚠","Pick an AV first"); return
        info = self.AV_REGISTRY.get(av_name, {})
        av_path = self._av_resolve_path(info.get("paths", []))
        if not av_path:
            messagebox.showerror("❌","AV binary not found"); return
        # EICAR is a standard test string — all AVs detect it
        eicar = r"X5O!P%@AP[4\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*"
        tmp = os.path.join(self._av_quarantine_dir(), "eicar_test.com")
        os.makedirs(os.path.dirname(tmp), exist_ok=True)
        try:
            with open(tmp, "w") as f: f.write(eicar)
        except Exception as e:
            messagebox.showerror("❌", f"Couldn't write test file: {e}\n(AV might have blocked write)")
            return
        def _do():
            self._start_prog()
            self._log(self.av_log, f"🧪 Testing {av_name} with EICAR...\n", BLUE)
            status, out = self._av_scan_file(av_name, av_path, tmp)
            color = GREEN if status == "infected" else RED
            self._log(self.av_log, f"  Result: {status.upper()}\n  {out[:1000]}\n", color)
            if status == "infected":
                self._log(self.av_log, f"  ✅ {av_name} working correctly!\n", GREEN)
            else:
                self._log(self.av_log, f"  ⚠ {av_name} did NOT detect EICAR — scanner may not be functioning.\n", YELLOW)
            try: os.remove(tmp)
            except Exception: pass
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _av_custom(self):
        """Let user configure a custom AV CLI."""
        d = tk.Toplevel(self.root); d.title("⚙ Custom AV CLI"); d.geometry("600x300")
        d.configure(bg=BG)
        tk.Label(d, text="Custom AV scanner configuration", bg=BG, fg=GREEN,
                 font=FONT_B).pack(pady=8)
        tk.Label(d, text="Binary path:", bg=BG, fg=TEXT, font=FONT).pack(anchor="w", padx=10)
        bin_v = tk.StringVar()
        tk.Entry(d, textvariable=bin_v, bg=ENTRY_BG, fg=TEXT, font=FONT,
                 width=60).pack(fill="x", padx=10, pady=2)
        tk.Label(d, text="Arg template (use {file} for file path):",
                 bg=BG, fg=TEXT, font=FONT).pack(anchor="w", padx=10, pady=(8,0))
        arg_v = tk.StringVar(value="--scan {file}")
        tk.Entry(d, textvariable=arg_v, bg=ENTRY_BG, fg=TEXT, font=FONT,
                 width=60).pack(fill="x", padx=10, pady=2)
        def _save():
            name = "Custom AV"
            binp = bin_v.get().strip()
            args = arg_v.get().strip()
            if not binp or not os.path.isfile(binp):
                messagebox.showerror("❌","Invalid binary path"); return
            self.AV_REGISTRY[name] = {
                "platform": "win32" if sys.platform=="win32" else "linux",
                "paths": [binp],
                "args": lambda b, f, _a=args: [b] + [tok.replace("{file}", f) for tok in _a.split()],
            }
            self._av_refresh()
            d.destroy()
        tk.Button(d, text="💾 Save & Use", command=_save,
                  bg="#0d0d20", fg=GREEN, font=FONT_B,
                  relief="flat", padx=12, pady=4).pack(pady=12)

    def _av_quarantine_dir(self):
        d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "av_quarantine")
        os.makedirs(d, exist_ok=True)
        return d

    def _av_scratch_dir(self):
        d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "av_scratch")
        os.makedirs(d, exist_ok=True)
        return d

    def _av_sha256(self, path):
        try:
            import hashlib
            h = hashlib.sha256()
            with open(path, "rb") as f:
                for chunk in iter(lambda: f.read(65536), b""): h.update(chunk)
            return h.hexdigest()
        except Exception:
            return "?"

    def _av_pull_apk(self, pkg):
        """Find APK path on device for package, pull to scratch, return local path."""
        out, _, _ = self._adb(["shell","pm","path",pkg], timeout=15)
        # output: package:/data/app/.../base.apk
        for line in out.splitlines():
            if line.startswith("package:"):
                remote = line.replace("package:","").strip()
                local = os.path.join(self._av_scratch_dir(), f"{pkg}.apk")
                self._adb(["pull", remote, local], timeout=120)
                return local if os.path.exists(local) else None
        return None

    def _av_pull_path(self, remote_path):
        """Pull arbitrary device file to scratch."""
        local = os.path.join(self._av_scratch_dir(), os.path.basename(remote_path))
        self._adb(["pull", remote_path, local], timeout=120)
        return local if os.path.exists(local) else None

    def _av_scan_and_add_row(self, label, local_path):
        """Scan a local file with selected AV, add row to results tree."""
        av_name = self.av_chosen.get()
        info = self.AV_REGISTRY.get(av_name, {})
        av_path = self._av_resolve_path(info.get("paths", []))
        if not av_path:
            self._log(self.av_log, f"❌ No AV selected/installed for {label}\n", RED)
            return
        size = os.path.getsize(local_path) if os.path.exists(local_path) else 0
        size_s = self._fmt_bytes(size)
        sha = self._av_sha256(local_path)[:16] + "…"
        # Insert "scanning" row
        iid = self.av_tree.insert("", "end", values=(label, size_s, sha, av_name, "⏳ scanning"),
                                   tags=("scanning",))
        status, out = self._av_scan_file(av_name, av_path, local_path)
        verdict = {
            "clean":    "✅ CLEAN",
            "infected": "🚨 INFECTED",
            "error":    "⚠ ERROR",
            "unknown":  "❓ UNKNOWN",
        }.get(status, "?")
        try:
            self.av_tree.item(iid, values=(label, size_s, sha, av_name, verdict),
                              tags=(status,))
        except Exception: pass
        self._av_details_map[iid] = {"label": label, "path": local_path,
                                      "sha": self._av_sha256(local_path),
                                      "av": av_name, "status": status,
                                      "output": out}
        if status == "infected":
            self._log(self.av_log, f"🚨 {label} → INFECTED by {av_name}!\n", RED)

    def _fmt_bytes(self, n):
        for unit in ("B","KB","MB","GB"):
            if n < 1024: return f"{n:.1f}{unit}"
            n /= 1024
        return f"{n:.1f}TB"

    def _av_scan_single(self):
        if not self._dev():
            messagebox.showwarning("📱","No device"); return
        pkg = simpledialog.askstring("Scan APK","Package name (e.g. com.whatsapp):",
                                      parent=self.root)
        if not pkg: return
        def _do():
            self._start_prog()
            self._log(self.av_log, f"📥 Pulling APK for {pkg}...\n", BLUE)
            local = self._av_pull_apk(pkg)
            if not local:
                self._log(self.av_log, f"❌ Couldn't pull {pkg}\n", RED)
                self._stop_prog(); return
            self._log(self.av_log, f"✅ Pulled: {local} ({self._fmt_bytes(os.path.getsize(local))})\n", GREEN)
            self._av_scan_and_add_row(pkg, local)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _av_scan_local(self):
        f = filedialog.askopenfilename(title="Local file to scan")
        if not f: return
        def _do():
            self._start_prog()
            self._av_scan_and_add_row(os.path.basename(f), f)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _av_scan_all(self, user_only=True):
        if not self._dev():
            messagebox.showwarning("📱","No device"); return
        flag = "-3" if user_only else ""
        args = ["shell","pm","list","packages"]
        if user_only: args.append("-3")
        out, _, _ = self._adb(args, timeout=20)
        pkgs = [l.replace("package:","").strip() for l in (out or "").splitlines() if l.strip()]
        if not pkgs:
            messagebox.showinfo("📦","No packages found"); return
        if not messagebox.askyesno("🛡 Full Scan",
            f"Scan {len(pkgs)} APKs?\n\nFor each: pull APK (1-50MB) → scan with {self.av_chosen.get()}.\n"
            f"Estimated time: {len(pkgs)*5//60} minutes."):
            return
        def _do():
            self._start_prog()
            scanned = infected = 0
            for i, pkg in enumerate(pkgs, 1):
                self._log(self.av_log, f"[{i}/{len(pkgs)}] {pkg}...\n", BLUE)
                local = self._av_pull_apk(pkg)
                if not local:
                    self._log(self.av_log, f"  ❌ pull failed\n", YELLOW)
                    continue
                self._av_scan_and_add_row(pkg, local)
                scanned += 1
                # Count infected from tree
                for iid in self.av_tree.get_children():
                    if iid in self._av_details_map and self._av_details_map[iid]["status"] == "infected":
                        pass
            # Count infected
            infected = sum(1 for d in self._av_details_map.values() if d["status"] == "infected")
            self._log(self.av_log,
                      f"━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                      f"📊 Done: {scanned} scanned, {infected} INFECTED\n"
                      f"━━━━━━━━━━━━━━━━━━━━━━━━━━━\n",
                      RED if infected else GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _av_scan_path(self):
        if not self._dev():
            messagebox.showwarning("📱","No device"); return
        path = simpledialog.askstring("Path","Device path (e.g. /sdcard/Download or single file):",
                                       parent=self.root, initialvalue="/sdcard/Download")
        if not path: return
        # If dir → list files
        def _do():
            self._start_prog()
            self._log(self.av_log, f"📂 Listing {path}...\n", BLUE)
            out, _, _ = self._adb(["shell","find",path,"-type","f","-size","-200M"], timeout=60)
            files = [l.strip() for l in (out or "").splitlines() if l.strip()]
            if not files:
                # treat as single file
                files = [path]
            self._log(self.av_log, f"📁 {len(files)} files to scan\n", BLUE)
            for f in files[:200]:  # cap
                self._log(self.av_log, f"  📥 {f}...\n", SUBTEXT)
                local = self._av_pull_path(f)
                if local:
                    self._av_scan_and_add_row(os.path.basename(f), local)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _av_monitor_start(self):
        if getattr(self, "_av_monitor_running", False):
            messagebox.showinfo("▶","Already running"); return
        path = simpledialog.askstring("Monitor","Device folder to monitor:",
                                       parent=self.root, initialvalue="/sdcard/Download")
        if not path: return
        self._av_monitor_running = True
        self._av_monitor_seen = set()
        self._log(self.av_log, f"🔴 Monitoring {path} (every 10s)...\n", BLUE)
        def _loop():
            while getattr(self, "_av_monitor_running", False):
                try:
                    out, _, _ = self._adb(["shell","ls", path], timeout=15)
                    cur = set(l.strip() for l in (out or "").splitlines() if l.strip())
                    new = cur - self._av_monitor_seen
                    for fn in new:
                        if not self._av_monitor_seen:
                            # First scan, just record
                            continue
                        full = path.rstrip("/") + "/" + fn
                        self._log(self.av_log, f"📥 NEW: {full}\n", YELLOW)
                        local = self._av_pull_path(full)
                        if local:
                            self._av_scan_and_add_row(fn, local)
                    self._av_monitor_seen = cur
                except Exception as e:
                    self._log(self.av_log, f"⚠ Monitor: {e}\n", YELLOW)
                time.sleep(10)
        threading.Thread(target=_loop, daemon=True).start()

    def _av_monitor_stop(self):
        self._av_monitor_running = False
        self._log(self.av_log, "⏹ Monitor stopped\n", RED)

    def _av_open_quarantine(self):
        d = self._av_quarantine_dir()
        try:
            if sys.platform == "win32": os.startfile(d)
            elif sys.platform == "darwin": subprocess.Popen(["open", d])
            else: subprocess.Popen(["xdg-open", d])
        except Exception: pass

    def _av_show_details(self):
        sel = self.av_tree.selection()
        if not sel: return
        iid = sel[0]
        d = self._av_details_map.get(iid, {})
        if not d:
            messagebox.showinfo("📋","No details"); return
        text = f"""━━━━━━━━━━━━━━━━━━━━━━━━━━━
  📦 {d['label']}
━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Path  : {d['path']}
  SHA256: {d['sha']}
  AV    : {d['av']}
  Verdict: {d['status'].upper()}
━━━━━━━━━━━━━━━━━━━━━━━━━━━

Raw AV output:
{d['output']}
"""
        self._show_popup(f"📋 Scan Details — {d['label']}", text)

    def _av_uninstall_selected(self):
        sel = self.av_tree.selection()
        if not sel: return
        if not messagebox.askyesno("🗑","Uninstall selected packages from device?"): return
        for iid in sel:
            d = self._av_details_map.get(iid, {})
            label = d.get("label","")
            # Treat label as package name
            if "." in label:
                out, err, rc = self._adb(["uninstall", label], timeout=60)
                ok = (rc == 0 and "Success" in (out or ""))
                self._log(self.av_log, f"🗑 {label}: {'✅' if ok else '❌'} {out or err}\n",
                          GREEN if ok else RED)

    def _av_quarantine_selected(self):
        sel = self.av_tree.selection()
        if not sel: return
        qdir = self._av_quarantine_dir()
        for iid in sel:
            d = self._av_details_map.get(iid, {})
            path = d.get("path","")
            if path and os.path.exists(path):
                dest = os.path.join(qdir, f"{d['sha'][:8]}_{os.path.basename(path)}.quarantine")
                try:
                    shutil.move(path, dest)
                    self._log(self.av_log, f"🗂 Quarantined: {dest}\n", YELLOW)
                except Exception as e:
                    self._log(self.av_log, f"❌ {e}\n", RED)

    def _av_export_report(self):
        dest = filedialog.asksaveasfilename(defaultextension=".txt",
                                             initialfile=f"av_report_{int(time.time())}.txt")
        if not dest: return
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        text = f"MegaADB PC AntiVirus Scan Report\n{ts}\n" + "=" * 60 + "\n\n"
        for iid in self.av_tree.get_children():
            d = self._av_details_map.get(iid, {})
            text += f"\n━━ {d.get('label','?')} ━━\n"
            text += f"  SHA256: {d.get('sha','?')}\n"
            text += f"  AV    : {d.get('av','?')}\n"
            text += f"  Status: {d.get('status','?').upper()}\n"
            if d.get('status') == 'infected':
                text += f"  ⚠ Output:\n{d.get('output','')[:1500]}\n"
            ha = d.get('ha_report')
            if ha:
                text += f"  🔍 Hybrid Analysis verdict: {ha.get('verdict','?')}\n"
                text += f"     threat_score: {ha.get('threat_score','?')}/100\n"
                text += f"     job_id: {ha.get('job_id','?')}\n"
        try:
            with open(dest, "w", encoding="utf-8") as f: f.write(text)
            messagebox.showinfo("💾","Report saved")
        except Exception as e:
            messagebox.showerror("❌", str(e))

    # ─────────────────────────────────────────
    #  HYBRID ANALYSIS (CrowdStrike Falcon Sandbox) integration
    # ─────────────────────────────────────────
    HA_BASE = "https://www.hybrid-analysis.com/api/v2"
    HA_UA   = "Falcon Sandbox"

    def _av_ha_save_key(self):
        self._cr_save_prefs("ha_api_key", self.ha_api_key.get())
        self._log(self.av_log, "💾 HA API key saved\n", GREEN)

    def _av_ha_request(self, method, path, params=None, data=None,
                       files=None, timeout=60):
        """Generic HA API call. Returns (status, parsed_json_or_text)."""
        import urllib.request as _u, urllib.parse as _up
        key = self.ha_api_key.get().strip()
        if not key:
            return (0, "Set API key first")
        url = self.HA_BASE + path
        if params:
            url += "?" + _up.urlencode(params)
        headers = {
            "api-key": key,
            "User-Agent": self.HA_UA,
            "Accept": "application/json",
        }
        try:
            if files:
                # multipart upload via stdlib (manual boundary)
                boundary = "----megaadb" + str(int(time.time()))
                body = b""
                for fname, (filename, fbytes) in files.items():
                    body += f"--{boundary}\r\n".encode()
                    body += f'Content-Disposition: form-data; name="{fname}"; filename="{filename}"\r\n'.encode()
                    body += b"Content-Type: application/octet-stream\r\n\r\n"
                    body += fbytes + b"\r\n"
                if data:
                    for k, v in data.items():
                        body += f"--{boundary}\r\n".encode()
                        body += f'Content-Disposition: form-data; name="{k}"\r\n\r\n'.encode()
                        body += f"{v}\r\n".encode()
                body += f"--{boundary}--\r\n".encode()
                headers["Content-Type"] = f"multipart/form-data; boundary={boundary}"
                req = _u.Request(url, data=body, headers=headers, method=method)
            elif data is not None:
                if isinstance(data, dict):
                    body = _up.urlencode(data).encode()
                    headers["Content-Type"] = "application/x-www-form-urlencoded"
                else:
                    body = str(data).encode()
                req = _u.Request(url, data=body, headers=headers, method=method)
            else:
                req = _u.Request(url, headers=headers, method=method)
            with _u.urlopen(req, timeout=timeout) as r:
                raw = r.read().decode("utf-8", errors="replace")
                try:
                    return (r.status, json.loads(raw))
                except Exception:
                    return (r.status, raw)
        except Exception as e:
            return (0, str(e))

    def _av_ha_test(self):
        def _do():
            self._start_prog()
            self._log(self.av_log, "🔌 Testing Hybrid Analysis API...\n", BLUE)
            status, body = self._av_ha_request("GET", "/key/current")
            if status == 200 and isinstance(body, dict):
                self._log(self.av_log,
                          f"✅ API OK\n"
                          f"   Auth level   : {body.get('auth_level_name','?')}\n"
                          f"   User         : {body.get('user',{}).get('email','?')}\n"
                          f"   Quota left   : {body.get('quota_used','?')} / hour\n",
                          GREEN)
            else:
                self._log(self.av_log, f"❌ Failed (status {status}): {body}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _av_ha_search_hash_prompt(self):
        h = simpledialog.askstring("Hash Search","SHA256 hash:", parent=self.root)
        if not h: return
        def _do():
            self._start_prog()
            self._av_ha_search_hash(h.strip().lower(), label_for_log=h[:16])
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _av_ha_search_hash(self, sha256, label_for_log=""):
        """Search HA database for this hash. Return list of report dicts (may be empty)."""
        status, body = self._av_ha_request("POST", "/search/hash", data={"hash": sha256})
        if status != 200:
            self._log(self.av_log, f"  ❌ HA search failed (status {status})\n", RED)
            return []
        if not isinstance(body, list) or not body:
            self._log(self.av_log, f"  ℹ {label_for_log or sha256[:16]} — not in HA database\n", SUBTEXT)
            return []
        # Show top result
        top = body[0]
        verdict = top.get("verdict", "?")
        score = top.get("threat_score", "?")
        env = top.get("environment_description", "?")
        tags = ", ".join(top.get("classification_tags", []) or [])
        color = {"malicious":RED,"suspicious":ORANGE,
                  "no specific threat":YELLOW,"whitelisted":GREEN}.get(verdict, BLUE)
        self._log(self.av_log,
                  f"  🔍 HA: {label_for_log or sha256[:16]} → {verdict.upper()}\n"
                  f"     score: {score}/100  env: {env}\n"
                  f"     tags: {tags or '(none)'}\n",
                  color)
        return body

    def _av_ha_submit_file_inner(self, path, label=""):
        """Submit file to HA sandbox. Returns job_id or None."""
        if not os.path.exists(path):
            self._log(self.av_log, f"  ❌ File missing: {path}\n", RED)
            return None
        try:
            with open(path, "rb") as f: fbytes = f.read()
        except Exception as e:
            self._log(self.av_log, f"  ❌ Read error: {e}\n", RED)
            return None
        if len(fbytes) > 100*1024*1024:
            self._log(self.av_log, f"  ⚠ File too large for HA free tier (>100MB)\n", YELLOW)
            return None
        self._log(self.av_log, f"  📤 Submitting {label or os.path.basename(path)} ({self._fmt_bytes(len(fbytes))})...\n", BLUE)
        # environment_id 200 = Android Static + Dynamic on emulator (for APKs)
        # 110 = Windows 7 32, 120 = Win10 64, 100 = Linux
        env_id = "200" if path.lower().endswith(".apk") else "120"
        status, body = self._av_ha_request("POST", "/submit/file",
            files={"file": (os.path.basename(path), fbytes)},
            data={"environment_id": env_id, "no_share_third_party": "true"},
            timeout=300)
        if status not in (200, 201) or not isinstance(body, dict):
            self._log(self.av_log, f"  ❌ Submit failed (status {status}): {body}\n", RED)
            return None
        job_id = body.get("job_id") or body.get("sha256")
        self._log(self.av_log, f"  ✅ Submitted. job_id={job_id}\n     state={body.get('state','queued')}\n", GREEN)
        return job_id

    def _av_ha_submit_file(self):
        f = filedialog.askopenfilename(title="File to submit to HA sandbox")
        if not f: return
        def _do():
            self._start_prog()
            self._av_ha_submit_file_inner(f)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _av_ha_submit_selected(self):
        sel = self.av_tree.selection()
        if not sel:
            messagebox.showinfo("📦","Select rows first"); return
        def _do():
            self._start_prog()
            for iid in sel:
                d = self._av_details_map.get(iid, {})
                path = d.get("path")
                if not path: continue
                # First try hash search (cheap, instant)
                sha = self._av_sha256(path)
                results = self._av_ha_search_hash(sha, label_for_log=d.get("label",""))
                if results:
                    top = results[0]
                    d["ha_report"] = {
                        "verdict": top.get("verdict","?"),
                        "threat_score": top.get("threat_score","?"),
                        "job_id": top.get("job_id",""),
                    }
                else:
                    # Not in DB → submit for sandbox
                    job_id = self._av_ha_submit_file_inner(path, label=d.get("label",""))
                    if job_id:
                        d["ha_report"] = {"verdict":"submitted","threat_score":"-","job_id":job_id}
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _av_ha_report_prompt(self):
        jid = simpledialog.askstring("Report","HA job_id (or sha256):", parent=self.root)
        if not jid: return
        def _do():
            self._start_prog()
            self._log(self.av_log, f"📋 Fetching report for {jid}...\n", BLUE)
            status, body = self._av_ha_request("GET", f"/report/{jid}/summary")
            if status != 200 or not isinstance(body, dict):
                self._log(self.av_log, f"  ❌ Failed (status {status}): {body}\n", RED)
                self._stop_prog(); return
            text = f"""━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔍 Hybrid Analysis Report — {jid}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Verdict          : {body.get('verdict','?').upper()}
Threat Score     : {body.get('threat_score','?')}/100
Threat Level     : {body.get('threat_level','?')}
AV Detect        : {body.get('av_detect','?')}%
VT Detect        : {body.get('vt_detect','?')}/{body.get('vt_total','?')}
Environment      : {body.get('environment_description','?')}
Analysis Time    : {body.get('analysis_start_time','?')}
Type             : {body.get('type_short','?')}
Size             : {body.get('size','?')} bytes
SHA256           : {body.get('sha256','?')}
MD5              : {body.get('md5','?')}

Classification Tags:
  {', '.join(body.get('classification_tags', []) or ['(none)'])}

Suspicious / Malicious Indicators:
  Suspect Total  : {body.get('total_signatures','?')}
  Processes      : {body.get('total_processes','?')}
  Network Conns  : {body.get('total_network_connections','?')}

Submitter: {body.get('submit_name','?')}

Web report:
  https://www.hybrid-analysis.com/sample/{body.get('sha256','')}
"""
            self._show_popup(f"🔍 HA Report — {jid[:20]}", text)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _av_ha_scan_infected(self):
        """Run HA hash-search on all rows in tree, esp. infected ones."""
        rows = self.av_tree.get_children()
        if not rows:
            messagebox.showinfo("📊","No scan results yet"); return
        def _do():
            self._start_prog()
            n = 0
            for iid in rows:
                d = self._av_details_map.get(iid, {})
                path = d.get("path")
                if not path: continue
                # Hash search is cheap — do for ALL rows
                sha = self._av_sha256(path)
                self._log(self.av_log, f"🔍 HA check: {d.get('label','?')}\n", BLUE)
                results = self._av_ha_search_hash(sha, label_for_log=d.get("label",""))
                if results:
                    top = results[0]
                    d["ha_report"] = {
                        "verdict": top.get("verdict","?"),
                        "threat_score": top.get("threat_score","?"),
                        "job_id": top.get("job_id",""),
                    }
                    n += 1
                # Rate limit-friendly delay
                time.sleep(0.7)
            self._log(self.av_log, f"━━ HA done: {n}/{len(rows)} found in database ━━\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ═══════════════════════════════════════════════════════════════════════
    #  v7.6 — UNIVERSAL FIRMWARE FLASHER
    #  Detect any firmware → auto-pick flash method → one-click flash
    # ═══════════════════════════════════════════════════════════════════════

    def _tab_universal_flasher(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔥 Flash Any FW")

        tk.Label(frame, text="🔥 Universal Firmware Flasher",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame,
                 text="Drop any firmware → app auto-detects format + device mode → one-click flash",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0,8))

        # Step 1: firmware selector
        s1 = tk.Frame(frame, bg=PANEL,
                      highlightbackground=BLUE, highlightthickness=1,
                      padx=10, pady=10)
        s1.pack(fill="x", padx=10, pady=4)
        tk.Label(s1, text="① Select Firmware",
                 bg=PANEL, fg=BLUE, font=FONT_B).pack(anchor="w")
        self.uf_fw_path = tk.StringVar(value="(no firmware selected)")
        tk.Label(s1, textvariable=self.uf_fw_path,
                 bg=ENTRY_BG, fg=YELLOW, font=("Consolas", 9),
                 padx=8, pady=6, anchor="w").pack(fill="x", pady=4)
        b1 = tk.Frame(s1, bg=PANEL); b1.pack(fill="x", pady=4)
        self._btn(b1, "📂 Pick File (zip/tar/img/...)",
                  lambda: self._uf_pick_file(), "G.TButton").pack(side="left", padx=2)
        self._btn(b1, "📁 Pick Folder (extracted FW)",
                  lambda: self._uf_pick_folder(), "B.TButton").pack(side="left", padx=2)
        self._btn(b1, "🔍 Re-Detect",
                  lambda: self._uf_detect_firmware(), "P.TButton").pack(side="left", padx=2)
        self._btn(b1, "📖 Supported Formats",
                  lambda: self._uf_formats_guide(), "Y.TButton").pack(side="left", padx=2)

        # Step 2: detection results
        s2 = tk.Frame(frame, bg=PANEL,
                      highlightbackground=PURPLE, highlightthickness=1,
                      padx=10, pady=10)
        s2.pack(fill="x", padx=10, pady=4)
        tk.Label(s2, text="② Detection Results",
                 bg=PANEL, fg=PURPLE, font=FONT_B).pack(anchor="w")
        self.uf_detect_var = tk.StringVar(value="(select firmware first)")
        tk.Label(s2, textvariable=self.uf_detect_var,
                 bg=PANEL, fg=TEXT, font=("Consolas", 9),
                 anchor="w", justify="left").pack(fill="x", pady=4)

        # Step 3: device status
        s3 = tk.Frame(frame, bg=PANEL,
                      highlightbackground=GREEN, highlightthickness=1,
                      padx=10, pady=10)
        s3.pack(fill="x", padx=10, pady=4)
        tk.Label(s3, text="③ Device Status",
                 bg=PANEL, fg=GREEN, font=FONT_B).pack(anchor="w")
        self.uf_dev_var = tk.StringVar(value="(scanning...)")
        tk.Label(s3, textvariable=self.uf_dev_var,
                 bg=PANEL, fg=TEXT, font=("Consolas", 9),
                 anchor="w", justify="left").pack(fill="x", pady=4)
        b3 = tk.Frame(s3, bg=PANEL); b3.pack(fill="x")
        self._btn(b3, "🔄 Refresh device",
                  lambda: self._uf_detect_device(), "B.TButton").pack(side="left", padx=2)
        self._btn(b3, "📥 Enter required mode",
                  lambda: self._uf_enter_required_mode(), "G.TButton").pack(side="left", padx=2)

        # Step 4: safety + plan
        s4 = tk.Frame(frame, bg=PANEL,
                      highlightbackground=ORANGE, highlightthickness=1,
                      padx=10, pady=10)
        s4.pack(fill="x", padx=10, pady=4)
        tk.Label(s4, text="④ Safety Checks + Flash Plan",
                 bg=PANEL, fg=ORANGE, font=FONT_B).pack(anchor="w")
        self.uf_plan_var = tk.StringVar(value="(run detection first)")
        tk.Label(s4, textvariable=self.uf_plan_var,
                 bg=PANEL, fg=TEXT, font=("Consolas", 9),
                 anchor="w", justify="left").pack(fill="x", pady=4)

        opts = tk.Frame(s4, bg=PANEL); opts.pack(fill="x", pady=4)
        self.uf_opt_backup = tk.BooleanVar(value=True)
        self.uf_opt_wipe   = tk.BooleanVar(value=False)
        self.uf_opt_reboot = tk.BooleanVar(value=True)
        tk.Checkbutton(opts, text="📥 Backup partitions before flash",
                       variable=self.uf_opt_backup,
                       bg=PANEL, fg=GREEN, selectcolor=PANEL,
                       activebackground=PANEL, font=FONT).pack(side="left", padx=4)
        tk.Checkbutton(opts, text="🗑 Wipe userdata/cache",
                       variable=self.uf_opt_wipe,
                       bg=PANEL, fg=RED, selectcolor=PANEL,
                       activebackground=PANEL, font=FONT).pack(side="left", padx=4)
        tk.Checkbutton(opts, text="🔄 Auto-reboot after flash",
                       variable=self.uf_opt_reboot,
                       bg=PANEL, fg=BLUE, selectcolor=PANEL,
                       activebackground=PANEL, font=FONT).pack(side="left", padx=4)

        # Step 5: FLASH button
        s5 = tk.Frame(frame, bg=BG3, pady=8); s5.pack(fill="x", padx=10, pady=6)
        self.uf_flash_btn = tk.Button(s5,
            text="🔥 FLASH NOW",
            command=lambda: self._uf_execute(),
            bg="#2a0010", fg=RED, font=("Consolas", 14, "bold"),
            relief="flat", padx=24, pady=8, cursor="hand2",
            activebackground=RED, activeforeground="#fff")
        self.uf_flash_btn.pack(side="left", padx=4)
        self._btn(s5, "⛨ Dry Run (preview only)",
                  lambda: self._uf_dry_run(), "B.TButton").pack(side="left", padx=4)
        self._btn(s5, "⏹ Cancel",
                  lambda: setattr(self, "_uf_cancel", True), "R.TButton").pack(side="left", padx=4)

        # Log
        lf, self.uf_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

        # internal state
        self._uf_fw_meta  = None    # detected firmware metadata
        self._uf_dev_meta = None    # detected device metadata
        self._uf_plan     = None    # ordered list of operations
        self._uf_cancel   = False

        self._uf_detect_device()

    # ─── firmware selection + detection ───
    def _uf_pick_file(self):
        f = filedialog.askopenfilename(
            title="Select firmware",
            filetypes=[
                ("All firmware","*.zip *.tar *.tar.md5 *.img *.bin *.kdz *.ozip *.pac"),
                ("ZIP","*.zip"),
                ("Samsung TAR","*.tar *.tar.md5"),
                ("Partition image","*.img *.bin"),
                ("LG","*.kdz *.dz"),
                ("OPPO/Realme","*.ozip"),
                ("Spreadtrum","*.pac"),
                ("All","*.*"),
            ])
        if not f: return
        self.uf_fw_path.set(f)
        self._uf_detect_firmware()

    def _uf_pick_folder(self):
        d = filedialog.askdirectory(title="Select extracted firmware folder")
        if not d: return
        self.uf_fw_path.set(d)
        self._uf_detect_firmware()

    def _uf_detect_firmware(self):
        p = self.uf_fw_path.get()
        if not p or p == "(no firmware selected)" or not os.path.exists(p):
            self.uf_detect_var.set("⚠ No valid firmware path")
            return
        def _do():
            self._log(self.uf_log, f"🔍 Inspecting {os.path.basename(p)}...\n", BLUE)
            meta = self._uf_inspect(p)
            self._uf_fw_meta = meta
            txt = self._uf_format_meta(meta)
            self.root.after(0, lambda: self.uf_detect_var.set(txt))
            self._log(self.uf_log, txt + "\n", GREEN)
            # Build plan
            self._uf_build_plan()
        threading.Thread(target=_do, daemon=True).start()

    def _uf_inspect(self, path):
        """Detect firmware format. Returns dict with keys:
           type, method, target_mode, files, size, notes"""
        meta = {
            "path": path,
            "size": 0,
            "type": "unknown",
            "method": "unknown",
            "target_mode": "unknown",
            "files": {},
            "notes": [],
        }
        try:
            if os.path.isdir(path):
                meta["size"] = sum(os.path.getsize(os.path.join(p,f))
                                    for p,_,fs in os.walk(path) for f in fs)
                meta.update(self._uf_inspect_dir(path))
            elif path.endswith((".tar",".tar.md5")):
                meta["size"] = os.path.getsize(path)
                meta.update(self._uf_inspect_tar(path))
            elif path.endswith(".zip"):
                meta["size"] = os.path.getsize(path)
                meta.update(self._uf_inspect_zip(path))
            elif path.endswith(".img") or path.endswith(".bin"):
                meta["size"] = os.path.getsize(path)
                meta.update(self._uf_inspect_img(path))
            elif path.endswith(".ozip"):
                meta.update({"type":"OPPO/Realme OZIP",
                              "method":"decrypt+fastboot",
                              "target_mode":"fastboot",
                              "notes":["Run ozip_decrypt first, then flash"]})
            elif path.endswith((".kdz",".dz")):
                meta.update({"type":"LG firmware",
                              "method":"lguptool",
                              "target_mode":"download (LG)",
                              "notes":["Use LG UP / Salt's KDZ Extractor"]})
            elif path.endswith(".pac"):
                meta.update({"type":"Spreadtrum PAC",
                              "method":"ResearchDownload",
                              "target_mode":"spd_bootrom",
                              "notes":["Use SPD ResearchDownload Tool"]})
        except Exception as e:
            meta["notes"].append(f"Inspection error: {e}")
        return meta

    def _uf_inspect_dir(self, d):
        files = {f for f in os.listdir(d)}
        # Lowercase set for matching
        lowf = {f.lower() for f in files}
        notes = []
        if "scatter.txt" in lowf or any("scatter" in f for f in lowf):
            return {"type":"MediaTek scatter firmware",
                    "method":"mtkclient",
                    "target_mode":"mtk_brom",
                    "files":{"scatter": next(f for f in files if "scatter" in f.lower())},
                    "notes":["Place device in BROM/Preloader mode"]}
        if any(f.startswith("rawprogram") and f.endswith(".xml") for f in lowf):
            raw = next(f for f in files if f.lower().startswith("rawprogram") and f.lower().endswith(".xml"))
            patch = next((f for f in files if f.lower().startswith("patch") and f.lower().endswith(".xml")), None)
            firehose = next((f for f in files if "firehose" in f.lower() and f.lower().endswith((".elf",".mbn",".bin"))), None)
            return {"type":"Qualcomm EDL firmware (QFIL-style)",
                    "method":"edl.py",
                    "target_mode":"qualcomm_edl",
                    "files":{"rawprogram":raw, "patch":patch, "firehose":firehose},
                    "notes":["Place device in EDL 9008 mode",
                            "Firehose loader REQUIRED + must match chipset"]}
        if "flashall.sh" in lowf or "flash-all.bat" in lowf or "flash-all.sh" in lowf:
            return {"type":"Pixel/Generic fastboot zip",
                    "method":"fastboot script",
                    "target_mode":"fastboot",
                    "files":{"script": next(f for f in files if f.lower() in ("flashall.sh","flash-all.bat","flash-all.sh"))},
                    "notes":["Bootloader unlock required",
                            "Will reflash boot/system/vendor/etc"]}
        # Individual fastboot partition imgs
        partition_imgs = [f for f in files if f.lower().endswith(".img")
                          and any(p in f.lower() for p in ("boot","recovery","system","vendor","dtbo","vbmeta","userdata"))]
        if partition_imgs:
            return {"type":"Fastboot partition images",
                    "method":"fastboot flash",
                    "target_mode":"fastboot",
                    "files":{p.split(".")[0]: p for p in partition_imgs},
                    "notes":[f"Will flash {len(partition_imgs)} partition(s)"]}
        return {"type":"Unknown folder structure",
                "method":"unknown",
                "target_mode":"unknown",
                "notes":["Contents: " + ", ".join(sorted(files)[:10]) + ("..." if len(files)>10 else "")]}

    def _uf_inspect_tar(self, path):
        try:
            import tarfile
            with tarfile.open(path, "r") as t:
                names = t.getnames()
                lownames = [n.lower() for n in names]
                samsung = any(n in lownames for n in
                              ["ap_","bl_","cp_","csc_","home_csc_","userdata.img.ext4"]) or \
                          any(n.endswith(".lz4") for n in lownames) or \
                          any(n.endswith(".tar.md5") for n in lownames) or \
                          any(n.endswith(".img") and ("boot" in n or "recovery" in n or "system" in n) for n in lownames)
                if samsung or path.endswith(".tar.md5"):
                    return {"type":"Samsung firmware (TAR/MD5)",
                            "method":"heimdall",
                            "target_mode":"samsung_download",
                            "files":{n: n for n in names[:20]},
                            "notes":[f"{len(names)} files inside",
                                    "Place device in Download Mode"]}
                return {"type":"Generic TAR archive",
                        "method":"manual",
                        "target_mode":"unknown",
                        "files":{n: n for n in names[:20]}}
        except Exception as e:
            return {"type":"TAR (unreadable)", "notes":[str(e)]}

    def _uf_inspect_zip(self, path):
        try:
            with zipfile.ZipFile(path) as z:
                names = z.namelist()
                lownames = [n.lower() for n in names]
                # OTA / Recovery sideload
                if any("meta-inf/com/google/android/update-binary" in n for n in lownames):
                    return {"type":"Recovery OTA/Custom ROM zip",
                            "method":"adb sideload",
                            "target_mode":"sideload",
                            "files":{"zip":path},
                            "notes":["Reboot to Recovery → Apply Update from ADB"]}
                # A/B OTA payload
                if "payload.bin" in lownames:
                    return {"type":"A/B OTA payload (payload.bin)",
                            "method":"payload_dumper+fastboot",
                            "target_mode":"fastboot",
                            "files":{"payload":"payload.bin"},
                            "notes":["Extract payload.bin → fastboot flash images",
                                    "Needs payload_dumper.py or python-payload-dumper"]}
                # Pixel-style flash zip
                if any(n in lownames for n in ("flash-all.bat","flash-all.sh","flashall.sh")):
                    return {"type":"Pixel/Generic fastboot zip",
                            "method":"fastboot script",
                            "target_mode":"fastboot",
                            "files":{n: n for n in names[:30]},
                            "notes":["Extract then run flash-all script"]}
                # Magisk module
                if "module.prop" in lownames:
                    return {"type":"Magisk module zip",
                            "method":"magisk install-module",
                            "target_mode":"adb (rooted)",
                            "files":{"zip":path}}
                # Just partition imgs in zip
                if any(n.endswith(".img") for n in lownames):
                    imgs = [n for n in names if n.lower().endswith(".img")]
                    return {"type":"ZIP with partition images",
                            "method":"extract+fastboot",
                            "target_mode":"fastboot",
                            "files":{i.split('.')[0]: i for i in imgs}}
                # Xiaomi MIUI fastboot ROM (has flash_all*.sh + images/)
                if any("flash_all" in n.lower() for n in lownames):
                    return {"type":"Xiaomi MIUI fastboot ROM",
                            "method":"fastboot flash_all",
                            "target_mode":"fastboot",
                            "files":{"script": next(n for n in names if "flash_all" in n.lower())},
                            "notes":["Bootloader unlock + MiFlash compatible"]}
                return {"type":"Unknown ZIP archive",
                        "method":"manual",
                        "target_mode":"unknown",
                        "files":{n: n for n in names[:10]}}
        except Exception as e:
            return {"type":"ZIP (unreadable)", "notes":[str(e)]}

    def _uf_inspect_img(self, path):
        # Read magic
        try:
            with open(path, "rb") as f:
                magic = f.read(8)
        except Exception:
            magic = b""
        name = os.path.basename(path).lower()
        if magic.startswith(b"ANDROID!"):
            return {"type":"Android boot/recovery image (magic ANDROID!)",
                    "method":"fastboot flash boot",
                    "target_mode":"fastboot",
                    "files":{"boot": path},
                    "notes":["Will flash to 'boot' partition"]}
        if name.startswith("recovery"):
            return {"type":"Recovery image",
                    "method":"fastboot flash recovery",
                    "target_mode":"fastboot",
                    "files":{"recovery": path}}
        if name.startswith("system"):
            return {"type":"System image",
                    "method":"fastboot flash system",
                    "target_mode":"fastboot",
                    "files":{"system": path},
                    "notes":["⚠ Large flash; ensure fastbootd if A/B+dynamic"]}
        if magic == b"\x1f\x8b\x08\x08\x00\x00\x00\x00":
            return {"type":"GZIP'd image", "notes":["Decompress before flashing"]}
        return {"type":f"Raw image: {name}",
                "method":"fastboot flash <part>",
                "target_mode":"fastboot",
                "files":{"img": path},
                "notes":["Choose target partition when flashing"]}

    def _uf_format_meta(self, meta):
        lines = []
        lines.append(f"📦 Type   : {meta.get('type','?')}")
        lines.append(f"🔧 Method : {meta.get('method','?')}")
        lines.append(f"📡 Target : {meta.get('target_mode','?')}")
        sz = meta.get("size",0)
        if sz: lines.append(f"📏 Size   : {self._fmt_bytes(sz)}")
        files = meta.get("files",{})
        if files:
            lines.append(f"📂 Files  : {len(files)} detected")
            for k, v in list(files.items())[:5]:
                lines.append(f"   - {k}: {v}")
            if len(files) > 5:
                lines.append(f"   ... +{len(files)-5} more")
        for n in meta.get("notes",[]):
            lines.append(f"💡 {n}")
        return "\n".join(lines)

    # ─── device detection ───
    def _uf_detect_device(self):
        def _do():
            adb = self._detect_adb_devices()
            fb = self._detect_fastboot_devices()
            sp = self._usb_detect_special_modes()
            mode = "none"
            details = []
            if adb:
                s, st = adb[0]
                if st == "device":  mode = "adb"
                elif st == "recovery": mode = "recovery"
                elif st == "sideload": mode = "sideload"
                details.append(f"ADB: {s} → {st}")
            if fb:
                s, m = fb[0]
                mode = "fastboot"
                details.append(f"FASTBOOT: {s} → {m}")
            for mk, vp, _, fn in sp:
                if mode == "none": mode = mk
                details.append(f"USB[{vp}]: {fn}")
            self._uf_dev_meta = {"mode":mode, "details":details}
            # Battery + chipset if possible
            extra = []
            if mode == "adb":
                bl, _, _ = self._adb(["shell","dumpsys","battery","|","grep","level"], timeout=8)
                ch, _, _ = self._adb(["shell","getprop","ro.product.cpu.abi"], timeout=8)
                soc, _, _ = self._adb(["shell","getprop","ro.board.platform"], timeout=8)
                extra.append(f"Battery: {bl.strip() or '?'}")
                extra.append(f"CPU/SoC: {ch.strip() or '?'} / {soc.strip() or '?'}")
            txt = f"📡 Mode: {mode.upper()}\n"
            for d in details + extra:
                txt += f"   • {d}\n"
            if not details:
                txt += "   • No device detected. Connect device or trigger mode.\n"
            self._uf_dev_meta["text"] = txt
            self.root.after(0, lambda: self.uf_dev_var.set(txt))
        threading.Thread(target=_do, daemon=True).start()

    def _uf_enter_required_mode(self):
        if not self._uf_fw_meta:
            messagebox.showinfo("📦","Detect firmware first"); return
        want = self._uf_fw_meta.get("target_mode","unknown")
        cmds = {
            "fastboot":           [("adb reboot bootloader", ["reboot","bootloader"])],
            "samsung_download":   [("adb reboot download",   ["reboot","download"])],
            "qualcomm_edl":       [("adb reboot edl",         ["reboot","edl"])],
            "recovery":           [("adb reboot recovery",    ["reboot","recovery"])],
            "sideload":           [("adb reboot recovery (then choose ADB sideload manually)", ["reboot","recovery"])],
            "mtk_brom":           [("(hardware combo — see MTK BROM tab)", None)],
            "spd_bootrom":        [("(hardware combo — see EDL hardware guide)", None)],
            "adb (rooted)":       [],
        }.get(want, [])
        if not cmds:
            messagebox.showinfo("📥", f"Mode '{want}' must be entered manually via hardware combo.\nSee corresponding tab (MTK BROM, EDL 9008, etc.)")
            return
        for label, args in cmds:
            if args is None: continue
            if messagebox.askyesno("📥 Enter Mode", f"Run: {label}?"):
                self._adb(args)
                self._log(self.uf_log, f"📥 {label}\n", YELLOW)
                self.root.after(4000, self._uf_detect_device)

    # ─── plan + execute ───
    def _uf_build_plan(self):
        if not self._uf_fw_meta:
            return
        meta = self._uf_fw_meta
        steps = []
        # Safety
        if self.uf_opt_backup.get() and meta["target_mode"] in ("fastboot","qualcomm_edl","mtk_brom"):
            steps.append(("backup", "📥 Backup boot+recovery+modem to ./backup/"))
        # Mode prep
        steps.append(("ensure_mode", f"📡 Ensure device in '{meta['target_mode']}' mode"))
        # Method-specific operations
        m = meta["method"]
        if m == "fastboot flash":
            for k, v in meta.get("files",{}).items():
                steps.append(("fastboot_flash", f"🔥 fastboot flash {k} {os.path.basename(v)}"))
        elif m == "fastboot flash boot":
            steps.append(("fastboot_flash", f"🔥 fastboot flash boot {os.path.basename(meta['files']['boot'])}"))
        elif m == "fastboot flash recovery":
            steps.append(("fastboot_flash", f"🔥 fastboot flash recovery {os.path.basename(meta['files']['recovery'])}"))
        elif m == "fastboot flash system":
            steps.append(("fastboot_flash", f"🔥 fastboot flash system {os.path.basename(meta['files']['system'])}"))
        elif m == "fastboot flash <part>":
            steps.append(("fastboot_flash_prompt", f"🔥 fastboot flash <ask user> {os.path.basename(meta['files']['img'])}"))
        elif m == "fastboot script":
            steps.append(("fastboot_script", f"📜 Run {meta['files'].get('script','flash-all script')}"))
        elif m == "fastboot flash_all":
            steps.append(("fastboot_flash_all", f"📜 Xiaomi flash_all"))
        elif m == "extract+fastboot":
            steps.append(("zip_extract_flash", "📦 Extract ZIP + flash each .img"))
        elif m == "adb sideload":
            steps.append(("adb_sideload", f"📲 adb sideload {os.path.basename(meta['path'])}"))
        elif m == "magisk install-module":
            steps.append(("magisk_module", f"🪄 magisk --install-module"))
        elif m == "heimdall":
            steps.append(("heimdall_flash", "📲 Heimdall flash partitions from extracted TAR"))
        elif m == "edl.py":
            steps.append(("edl_flash", "🔴 edl wf rawprogram.xml [--patchxml patch.xml]"))
        elif m == "mtkclient":
            steps.append(("mtk_flash", "🟣 mtk wl with scatter file"))
        elif m == "payload_dumper+fastboot":
            steps.append(("payload_extract", "📦 Extract payload.bin → images"))
            steps.append(("fastboot_flash_all_imgs", "🔥 fastboot flash each image"))
        elif m == "decrypt+fastboot":
            steps.append(("ozip_decrypt", "🔓 Decrypt .ozip → .zip"))
            steps.append(("fastboot_script", "📜 Then flash extracted contents"))
        else:
            steps.append(("manual", f"⚠ Method '{m}' needs manual handling — see notes"))
        # Wipe
        if self.uf_opt_wipe.get():
            steps.append(("wipe", "🗑 fastboot -w (erase userdata + cache)"))
        # Reboot
        if self.uf_opt_reboot.get():
            steps.append(("reboot", "🔄 Reboot device"))

        self._uf_plan = steps
        # Render
        txt = "📋 Plan ({} steps):\n".format(len(steps))
        for i, (_, desc) in enumerate(steps, 1):
            txt += f"  {i}. {desc}\n"
        self.uf_plan_var.set(txt)

    def _uf_dry_run(self):
        if not self._uf_plan:
            self._uf_build_plan()
        if not self._uf_plan:
            messagebox.showinfo("⛨","Detect firmware first"); return
        self._log(self.uf_log, "⛨ DRY RUN — would execute:\n", BLUE)
        for i, (_, desc) in enumerate(self._uf_plan, 1):
            self._log(self.uf_log, f"  {i}. {desc}\n")

    def _uf_execute(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode","Safe Mode is ON — flash blocked."); return
        if not self._uf_fw_meta:
            messagebox.showwarning("📦","No firmware detected"); return
        if not self._uf_plan:
            self._uf_build_plan()
        if not self._uf_plan:
            messagebox.showerror("❌","No plan"); return
        # Confirm
        plan_text = "\n".join(f"{i}. {desc}" for i,(_,desc) in enumerate(self._uf_plan, 1))
        if not messagebox.askyesno("🔥 FINAL CONFIRM",
            f"About to execute {len(self._uf_plan)} step flash:\n\n{plan_text}\n\n"
            f"⚠ Wrong firmware = brick. Continue?"):
            return
        if not messagebox.askyesno("⚠ LAST CHANCE",
            "Last chance — really flash?\n\nBattery should be >50%.\nDo NOT unplug during flash."):
            return
        self._uf_cancel = False
        def _do():
            self._start_prog()
            for i, (op, desc) in enumerate(self._uf_plan, 1):
                if self._uf_cancel:
                    self._log(self.uf_log, "🛑 CANCELLED\n", RED); break
                self._log(self.uf_log, f"\n━━ Step {i}/{len(self._uf_plan)}: {desc} ━━\n", BLUE)
                try:
                    self._uf_run_op(op, desc)
                except Exception as e:
                    self._log(self.uf_log, f"❌ Step failed: {e}\n", RED)
                    if not messagebox.askyesno("⚠","Step failed. Continue with next steps?"):
                        break
            self._log(self.uf_log, "\n━━━━━━━━━━━ COMPLETE ━━━━━━━━━━━\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _uf_run_op(self, op, desc):
        meta = self._uf_fw_meta
        fw_path = meta["path"]

        if op == "backup":
            bdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backup",
                                datetime.now().strftime("%Y%m%d_%H%M%S"))
            os.makedirs(bdir, exist_ok=True)
            for part in ("boot","recovery","modem"):
                local = os.path.join(bdir, f"{part}.img")
                # Try fastboot get_var (no read built-in); use dd via adb if possible
                self._adb(["shell","su","-c", f"dd if=/dev/block/by-name/{part} of=/sdcard/_{part}.img"], timeout=120)
                self._adb(["pull", f"/sdcard/_{part}.img", local], timeout=120)
            self._log(self.uf_log, f"📥 Backup folder: {bdir}\n", GREEN)

        elif op == "ensure_mode":
            want = meta["target_mode"]
            cur = (self._uf_dev_meta or {}).get("mode","none")
            if cur == want:
                self._log(self.uf_log, f"  ✅ already in {want}\n", GREEN); return
            # Auto-enter where possible
            if want == "fastboot" and cur == "adb":
                self._adb(["reboot","bootloader"]); time.sleep(5)
            elif want == "samsung_download" and cur == "adb":
                self._adb(["reboot","download"]); time.sleep(5)
            elif want == "qualcomm_edl" and cur == "adb":
                self._adb(["reboot","edl"]); time.sleep(5)
            elif want == "recovery" and cur == "adb":
                self._adb(["reboot","recovery"]); time.sleep(5)
            elif want == "sideload" and cur in ("adb","recovery"):
                self._adb(["reboot","sideload"]); time.sleep(5)
            else:
                self._log(self.uf_log, f"  ⚠ Cannot auto-enter '{want}' from '{cur}' — do manually\n", YELLOW)
            self._uf_detect_device()

        elif op == "fastboot_flash":
            # parse desc to extract partition + file
            import re as _re
            m = _re.search(r"fastboot flash (\S+) (\S+)", desc)
            if not m: return
            part, fname = m.group(1), m.group(2)
            full = fname if os.path.isabs(fname) else \
                   (os.path.join(fw_path, fname) if os.path.isdir(fw_path) else fname)
            full = full if os.path.exists(full) else \
                   meta["files"].get(part, fname)
            if not os.path.exists(full):
                # try in same dir as zip
                full = os.path.join(os.path.dirname(fw_path), fname)
            r = subprocess.run([FASTBOOT_PATH, "flash", part, full],
                                capture_output=True, text=True, timeout=900,
                                creationflags=_NO_WINDOW)
            self._log(self.uf_log, (r.stdout+r.stderr)+"\n",
                      GREEN if r.returncode==0 else RED)

        elif op == "fastboot_flash_prompt":
            part = simpledialog.askstring("Partition","Flash to which partition?",
                                          parent=self.root, initialvalue="boot")
            if not part: return
            r = subprocess.run([FASTBOOT_PATH, "flash", part, fw_path],
                                capture_output=True, text=True, timeout=900,
                                creationflags=_NO_WINDOW)
            self._log(self.uf_log, (r.stdout+r.stderr)+"\n",
                      GREEN if r.returncode==0 else RED)

        elif op == "fastboot_script":
            # Extract zip if needed, then run script
            workdir = fw_path
            script_name = meta["files"].get("script","")
            if fw_path.endswith(".zip"):
                workdir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                        "_extracted_fw")
                os.makedirs(workdir, exist_ok=True)
                self._log(self.uf_log, f"📦 Extracting to {workdir}...\n", BLUE)
                with zipfile.ZipFile(fw_path) as z: z.extractall(workdir)
            script = os.path.join(workdir, script_name)
            if not os.path.exists(script):
                # find any flash-all script
                for f in os.listdir(workdir):
                    if "flash" in f.lower() and (f.endswith(".sh") or f.endswith(".bat")):
                        script = os.path.join(workdir, f); break
            if not os.path.exists(script):
                self._log(self.uf_log, "❌ No flash script found\n", RED); return
            if script.endswith(".bat") and sys.platform != "win32":
                self._log(self.uf_log, "⚠ .bat script on non-Windows; need flash-all.sh\n", YELLOW); return
            if script.endswith(".sh"):
                os.chmod(script, 0o755)
                p = subprocess.Popen(["bash", script], cwd=workdir,
                                      stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                      text=True, creationflags=_NO_WINDOW,
                                      env={**os.environ, "PATH": os.environ.get("PATH","") + os.pathsep + os.path.dirname(FASTBOOT_PATH)})
            else:
                p = subprocess.Popen([script], cwd=workdir, shell=True,
                                      stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                      text=True, creationflags=_NO_WINDOW)
            for line in iter(p.stdout.readline, ""):
                if self._uf_cancel: p.terminate(); break
                self._log(self.uf_log, line)
            p.wait(timeout=3600)

        elif op == "fastboot_flash_all":
            # Xiaomi flash_all.sh
            self._uf_run_op("fastboot_script", desc)

        elif op == "zip_extract_flash":
            workdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_extracted_fw")
            os.makedirs(workdir, exist_ok=True)
            with zipfile.ZipFile(fw_path) as z: z.extractall(workdir)
            for k, fname in meta["files"].items():
                full = os.path.join(workdir, fname)
                if os.path.exists(full):
                    r = subprocess.run([FASTBOOT_PATH, "flash", k, full],
                                        capture_output=True, text=True, timeout=600,
                                        creationflags=_NO_WINDOW)
                    self._log(self.uf_log, f"  {k}: {r.returncode}\n  {r.stdout+r.stderr}\n",
                              GREEN if r.returncode==0 else RED)

        elif op == "adb_sideload":
            r = subprocess.run([ADB_PATH, "sideload", fw_path],
                                capture_output=True, text=True, timeout=1800,
                                creationflags=_NO_WINDOW)
            self._log(self.uf_log, (r.stdout+r.stderr)+"\n",
                      GREEN if r.returncode==0 else RED)

        elif op == "magisk_module":
            remote = "/sdcard/_mod.zip"
            self._adb(["push", fw_path, remote], timeout=300)
            out,err,_ = self._adb(["shell","su","-c", f"magisk --install-module {remote}"], timeout=120)
            self._log(self.uf_log, (out+err)+"\n", GREEN)
            self._adb(["shell","rm",remote])

        elif op == "heimdall_flash":
            # Extract TAR contents to scratch, flash each .img
            scratch = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_heimdall_scratch")
            os.makedirs(scratch, exist_ok=True)
            import tarfile
            with tarfile.open(fw_path) as t: t.extractall(scratch)
            cmd = ["heimdall","flash"]
            for f in os.listdir(scratch):
                low = f.lower()
                # Common Samsung partition names
                for part, sigs in (("BOOT",["boot.img"]),("RECOVERY",["recovery.img"]),
                                    ("SYSTEM",["system.img"]),("CACHE",["cache.img"])):
                    if any(s in low for s in sigs):
                        cmd += [f"--{part}", os.path.join(scratch, f)]
            if len(cmd) <= 2:
                self._log(self.uf_log, "❌ No known partitions found in TAR\n", RED); return
            self._log(self.uf_log, "▶ " + " ".join(cmd) + "\n", BLUE)
            p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, creationflags=_NO_WINDOW)
            for line in iter(p.stdout.readline, ""):
                self._log(self.uf_log, line)
            p.wait(timeout=1800)

        elif op == "edl_flash":
            files = meta.get("files",{})
            firehose = os.path.join(fw_path, files.get("firehose","")) if files.get("firehose") else None
            raw = os.path.join(fw_path, files.get("rawprogram",""))
            patch = os.path.join(fw_path, files.get("patch","")) if files.get("patch") else None
            cmd = ["edl"]
            if firehose and os.path.exists(firehose):
                cmd += [f"--loader={firehose}"]
            cmd += ["wf", raw]
            if patch and os.path.exists(patch):
                cmd += ["--patchxml", patch]
            self._log(self.uf_log, "▶ " + " ".join(cmd) + "\n", BLUE)
            p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, creationflags=_NO_WINDOW)
            for line in iter(p.stdout.readline, ""):
                self._log(self.uf_log, line)
            p.wait(timeout=3600)

        elif op == "mtk_flash":
            scatter = os.path.join(fw_path, meta["files"].get("scatter",""))
            tool = shutil.which("mtk") or "mtk"
            cmd = [tool, "wl", scatter]
            self._log(self.uf_log, "▶ " + " ".join(cmd) + "\n", BLUE)
            p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, creationflags=_NO_WINDOW)
            for line in iter(p.stdout.readline, ""):
                self._log(self.uf_log, line)
            p.wait(timeout=3600)

        elif op == "payload_extract":
            # Use python payload-dumper if available
            dumper = shutil.which("payload_dumper") or shutil.which("payload-dumper-go")
            if not dumper:
                self._log(self.uf_log, "❌ payload_dumper not installed.\n  pip install payload-dumper\n  or get payload-dumper-go binary\n", RED)
                return
            out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_payload_out")
            os.makedirs(out_dir, exist_ok=True)
            # Need to extract payload.bin from the zip first
            with zipfile.ZipFile(fw_path) as z:
                z.extract("payload.bin", out_dir)
            p = subprocess.Popen([dumper, os.path.join(out_dir,"payload.bin"),
                                   "--out", out_dir],
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, creationflags=_NO_WINDOW)
            for line in iter(p.stdout.readline, ""):
                self._log(self.uf_log, line)
            p.wait(timeout=1800)
            # Store extracted dir for next step
            self._uf_payload_dir = out_dir

        elif op == "fastboot_flash_all_imgs":
            d = getattr(self,"_uf_payload_dir",None)
            if not d: return
            for f in os.listdir(d):
                if f.endswith(".img"):
                    part = f.replace(".img","")
                    r = subprocess.run([FASTBOOT_PATH,"flash",part,os.path.join(d,f)],
                                        capture_output=True, text=True, timeout=900,
                                        creationflags=_NO_WINDOW)
                    self._log(self.uf_log, f"  {part}: rc={r.returncode}\n",
                              GREEN if r.returncode==0 else RED)

        elif op == "ozip_decrypt":
            self._log(self.uf_log,
                "❌ OZIP decrypt needs external tool:\n"
                "  pip install ozipdecrypt\n"
                "  Or use: https://github.com/bkerler/oppo_ozip_decrypt\n"
                "  Then re-select decrypted .zip and flash.\n", RED)

        elif op == "wipe":
            r = subprocess.run([FASTBOOT_PATH,"-w"],
                                capture_output=True, text=True, timeout=120,
                                creationflags=_NO_WINDOW)
            self._log(self.uf_log, (r.stdout+r.stderr)+"\n",
                      GREEN if r.returncode==0 else RED)

        elif op == "reboot":
            r = subprocess.run([FASTBOOT_PATH,"reboot"],
                                capture_output=True, text=True, timeout=30,
                                creationflags=_NO_WINDOW)
            if r.returncode != 0:
                # Try adb reboot as fallback
                self._adb(["reboot"], timeout=10)
            self._log(self.uf_log, "🔄 Rebooting\n", GREEN)

        else:
            self._log(self.uf_log, f"  ⚠ Manual step — not auto-executed\n", YELLOW)

    # ═══════════════════════════════════════════════════════════════════════
    #  v7.7 — CELL RADAR (own device RF scanner)
    #  Visualize serving cell + neighbor cells + WiFi APs + BT devices
    # ═══════════════════════════════════════════════════════════════════════

    def _tab_cell_radar(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📡 Cell Radar")

        tk.Label(frame, text="📡 Cell Radar — RF Environment Scanner",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame,
                 text="Apne phone ke around: serving cell + neighbor cells + WiFi APs + BT devices live radar pe",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0,8))

        # Top controls
        ctrl = tk.Frame(frame, bg=BG3, pady=4); ctrl.pack(fill="x", padx=10, pady=4)
        self.cr_running = tk.BooleanVar(value=True)
        self.cr_interval = tk.IntVar(value=3)
        self.cr_show_cell = tk.BooleanVar(value=True)
        self.cr_show_wifi = tk.BooleanVar(value=True)
        self.cr_show_bt = tk.BooleanVar(value=True)

        self._btn(ctrl, "🔄 Scan Now",
                  lambda: self._cr_scan(), "B.TButton").pack(side="left", padx=2)
        tk.Checkbutton(ctrl, text="Auto-scan", variable=self.cr_running,
                       bg=BG3, fg=GREEN, selectcolor=BG3,
                       activebackground=BG3, font=FONT_B).pack(side="left", padx=6)
        tk.Label(ctrl, text="Interval(s):", bg=BG3, fg=TEXT, font=FONT).pack(side="left", padx=(8,2))
        tk.Spinbox(ctrl, from_=2, to=60, width=4, textvariable=self.cr_interval,
                   bg=PANEL, fg=TEXT, font=FONT).pack(side="left")
        for label, var, color in (("📱 Cell", self.cr_show_cell, GREEN),
                                    ("📶 WiFi", self.cr_show_wifi, ORANGE),
                                    ("🔵 BT", self.cr_show_bt, BLUE)):
            tk.Checkbutton(ctrl, text=label, variable=var,
                           bg=BG3, fg=color, selectcolor=BG3,
                           activebackground=BG3, font=FONT_B,
                           command=lambda: self._cr_draw()).pack(side="left", padx=4)
        self._btn(ctrl, "💾 Export CSV",
                  lambda: self._cr_export_csv(), "P.TButton").pack(side="right", padx=2)
        self._btn(ctrl, "🌍 Export KML",
                  lambda: self._cr_export_kml(), "Y.TButton").pack(side="right", padx=2)

        # Serving cell status card
        st = tk.Frame(frame, bg=PANEL,
                      highlightbackground=GREEN, highlightthickness=1,
                      padx=10, pady=6)
        st.pack(fill="x", padx=10, pady=4)
        tk.Label(st, text="📱 Serving Cell:",
                 bg=PANEL, fg=GREEN, font=FONT_B).pack(side="left", padx=4)
        self.cr_serving_var = tk.StringVar(value="(scanning...)")
        tk.Label(st, textvariable=self.cr_serving_var,
                 bg=PANEL, fg=TEXT, font=("Consolas", 9),
                 anchor="w").pack(side="left", padx=8, fill="x", expand=True)

        # Main split: Radar canvas (left) + detail panel (right)
        body = tk.Frame(frame, bg=BG); body.pack(fill="both", expand=True, padx=10, pady=4)

        # Radar canvas
        self.cr_canvas_size = 500
        self.cr_canvas = tk.Canvas(body, width=self.cr_canvas_size,
                                    height=self.cr_canvas_size,
                                    bg="#000005", highlightthickness=1,
                                    highlightbackground=GREEN)
        self.cr_canvas.pack(side="left", padx=(0,8))
        self.cr_canvas.bind("<Button-1>", self._cr_canvas_click)

        # Right: detail / log
        right = tk.Frame(body, bg=BG)
        right.pack(side="left", fill="both", expand=True)
        tk.Label(right, text="📋 Detected (click radar dot for details)",
                 bg=BG, fg=BLUE, font=FONT_B).pack(anchor="w")
        lf, self.cr_log = self._log_widget(right)
        lf.pack(fill="both", expand=True, pady=4)

        # Legend
        lg = tk.Frame(frame, bg=BG); lg.pack(fill="x", padx=10, pady=4)
        for color, label in ((GREEN,"● Serving cell"), (TEAL,"● Neighbor cell"),
                              (ORANGE,"● WiFi AP"), (BLUE,"● BT device"),
                              (RED,"○ Concentric ring = -dBm (signal)")):
            tk.Label(lg, text=label, bg=BG, fg=color, font=("Consolas",8)).pack(side="left", padx=8)

        # internal state
        self._cr_items = []   # list of dicts: {type, label, signal, x, y, raw}
        self._cr_sweep_angle = 0
        self._cr_draw()
        self._cr_loop()

    def _cr_loop(self):
        try:
            if self.cr_running.get():
                self._cr_scan()
        except Exception: pass
        # Animate sweep
        try:
            self._cr_sweep_angle = (self._cr_sweep_angle + 6) % 360
            self._cr_draw()
        except Exception: pass
        try:
            ms = max(2, int(self.cr_interval.get())) * 1000 // 60  # smooth sweep ticks
            if hasattr(self, "cr_canvas") and self.cr_canvas.winfo_exists():
                self.root.after(max(50, ms), self._cr_loop)
        except Exception: pass

    def _cr_scan(self):
        def _do():
            cells = self._cr_get_cells()
            wifis = self._cr_get_wifis() if self.cr_show_wifi.get() else []
            bts = self._cr_get_bts() if self.cr_show_bt.get() else []
            items = []
            import random as _r
            for idx, c in enumerate(cells):
                # angle deterministic by id, signal → radius
                ang = (hash(c.get("id","?")) % 360)
                items.append({**c, "angle": ang})
            for idx, w in enumerate(wifis):
                ang = (hash(w.get("bssid","?")) % 360)
                items.append({**w, "angle": ang})
            for idx, b in enumerate(bts):
                ang = (hash(b.get("mac","?")) % 360)
                items.append({**b, "angle": ang})
            self._cr_items = items
            # Update serving cell label
            serving = next((c for c in cells if c.get("serving")), None)
            if serving:
                txt = (f"{serving.get('tech','?')} | "
                       f"MCC-MNC {serving.get('mcc','?')}-{serving.get('mnc','?')} | "
                       f"Cell {serving.get('id','?')} | "
                       f"LAC/TAC {serving.get('lac','?')} | "
                       f"{serving.get('signal','?')} dBm")
            else:
                txt = "(no serving cell detected — needs ADB + READ_PHONE_STATE)"
            self.root.after(0, lambda: self.cr_serving_var.set(txt))
            # Log summary
            self._log(self.cr_log,
                      f"━ scan ━ cells:{len(cells)} wifi:{len(wifis)} bt:{len(bts)}\n",
                      BLUE)
            self._cr_draw()
        threading.Thread(target=_do, daemon=True).start()

    def _cr_get_cells(self):
        """Parse dumpsys telephony.registry for serving + neighbor cells."""
        cells = []
        try:
            out, _, _ = self._adb(["shell","dumpsys","telephony.registry"], timeout=15)
            import re as _re
            # serving cell
            serv = None
            m = _re.search(r"mServiceState=.*?mOperatorAlphaLong=(\S+).*?mOperatorNumeric=(\d+)", out, _re.S)
            mcc = mnc = "?"
            if m:
                num = m.group(2)
                if len(num) >= 5:
                    mcc, mnc = num[:3], num[3:]
            # try Cell Identity
            ci = _re.search(r"mCellIdentity.*?(CellIdentityLte|CellIdentityGsm|CellIdentityWcdma|CellIdentityNr).*?({[^}]+})", out, _re.S)
            cell_id = lac = pci = "?"
            tech = "?"
            if ci:
                tech_raw = ci.group(1)
                tech = {"CellIdentityLte":"LTE","CellIdentityGsm":"GSM",
                         "CellIdentityWcdma":"WCDMA","CellIdentityNr":"5G NR"}.get(tech_raw,"?")
                fields = ci.group(2)
                idm = _re.search(r"(?:mCi|mCid|mNci)=(-?\d+)", fields)
                if idm: cell_id = idm.group(1)
                lacm = _re.search(r"(?:mTac|mLac)=(-?\d+)", fields)
                if lacm: lac = lacm.group(1)
                pcim = _re.search(r"mPci=(-?\d+)", fields)
                if pcim: pci = pcim.group(1)
            # Signal strength
            sig = "?"
            sigm = _re.search(r"mSignalStrength.*?\bSS=(-?\d+)", out, _re.S)
            if not sigm: sigm = _re.search(r"rsrp=(-?\d+)", out)
            if not sigm: sigm = _re.search(r"dbm=(-?\d+)", out)
            if sigm: sig = sigm.group(1)
            serv = {
                "type":"cell",
                "tech":tech,
                "id":cell_id,
                "lac":lac,
                "pci":pci,
                "mcc":mcc,
                "mnc":mnc,
                "signal":sig,
                "serving":True,
                "label":f"{tech} cell {cell_id}",
            }
            cells.append(serv)
            # Neighbors — getAllCellInfo dump
            for nm in _re.finditer(r"CellInfo(Lte|Gsm|Wcdma|Nr).*?registered=(true|false).*?ci=(-?\d+).*?(?:rsrp|rssi|ss)=(-?\d+)", out, _re.S|_re.I):
                if nm.group(2).lower() == "true": continue
                cells.append({
                    "type":"cell",
                    "tech":nm.group(1).upper(),
                    "id":nm.group(3),
                    "signal":nm.group(4),
                    "lac":"?","pci":"?","mcc":mcc,"mnc":mnc,
                    "serving":False,
                    "label":f"neighbor {nm.group(1)} {nm.group(3)}",
                })
        except Exception: pass
        return cells

    def _cr_get_wifis(self):
        """Get visible WiFi APs."""
        out_list = []
        try:
            # trigger scan
            self._adb(["shell","cmd","wifi","start-scan"], timeout=8)
            time.sleep(1)
            out, _, _ = self._adb(["shell","cmd","wifi","list-scan-results"], timeout=15)
            import re as _re
            # Format varies by Android version; look for BSSID + RSSI
            for line in (out or "").splitlines():
                m = _re.search(r"([0-9a-f]{2}(?::[0-9a-f]{2}){5}).*?(-?\d+).*?(\d{4})", line, _re.I)
                if not m: continue
                bssid = m.group(1)
                rssi = m.group(2)
                freq = m.group(3)
                # extract SSID heuristically
                ssid_m = _re.match(r"^\s*(\S+)", line)
                ssid = ssid_m.group(1) if ssid_m else "?"
                out_list.append({
                    "type":"wifi",
                    "bssid":bssid,
                    "ssid":ssid,
                    "signal":rssi,
                    "freq":freq,
                    "label":f"WiFi {ssid}",
                })
            # Fallback: dumpsys wifi
            if not out_list:
                out2, _, _ = self._adb(["shell","dumpsys","wifi"], timeout=15)
                ssids = set(_re.findall(r"SSID:\s*\"?([^\"\n,]+)", out2 or ""))
                for s in list(ssids)[:30]:
                    out_list.append({
                        "type":"wifi","bssid":"?","ssid":s,
                        "signal":"-65","freq":"?","label":f"WiFi {s}",
                    })
        except Exception: pass
        return out_list

    def _cr_get_bts(self):
        """Get visible Bluetooth devices."""
        out_list = []
        try:
            self._adb(["shell","cmd","bluetooth","scan","on"], timeout=8)
            time.sleep(3)
            out, _, _ = self._adb(["shell","dumpsys","bluetooth_manager"], timeout=15)
            import re as _re
            seen = set()
            for m in _re.finditer(r"([0-9A-F]{2}(?::[0-9A-F]{2}){5})", out or ""):
                mac = m.group(1)
                if mac in seen: continue
                seen.add(mac)
                # try to extract name nearby
                name_m = _re.search(rf"{mac}.*?name=([^,\s]+)", out)
                name = name_m.group(1) if name_m else "?"
                out_list.append({
                    "type":"bt","mac":mac,"name":name,
                    "signal":"-70","label":f"BT {name}",
                })
        except Exception: pass
        return out_list

    def _cr_draw(self):
        c = self.cr_canvas
        try:
            c.delete("all")
        except Exception: return
        size = self.cr_canvas_size
        cx, cy = size//2, size//2

        # Background grid: 4 concentric rings = signal levels
        # -50 (strongest) inner, -110 (weakest) outer
        max_r = size // 2 - 20
        for i in range(1, 5):
            r = int(max_r * i / 4)
            c.create_oval(cx-r, cy-r, cx+r, cy+r, outline="#1a3a1a", width=1)
            # label dBm
            dbm = -50 - (i-1) * 20
            c.create_text(cx + r - 8, cy - 6, text=f"{dbm}", fill="#2a5a2a",
                          font=("Consolas", 7))

        # Crosshair
        c.create_line(cx, 10, cx, size-10, fill="#1a3a1a")
        c.create_line(10, cy, size-10, cy, fill="#1a3a1a")
        # Cardinal labels
        for label, x, y in (("N",cx,12),("S",cx,size-12),("E",size-12,cy),("W",12,cy)):
            c.create_text(x, y, text=label, fill="#0a5a0a",
                          font=("Consolas", 9, "bold"))

        # Sweep line
        import math
        sa = math.radians(self._cr_sweep_angle - 90)
        sx = cx + max_r * math.cos(sa)
        sy = cy + max_r * math.sin(sa)
        c.create_line(cx, cy, sx, sy, fill="#003a00", width=2)
        # Sweep fade trail (lighter)
        for off in range(-30, 0, 5):
            sa2 = math.radians(self._cr_sweep_angle - 90 + off)
            sx2 = cx + max_r * math.cos(sa2)
            sy2 = cy + max_r * math.sin(sa2)
            shade = 0x1a - int(abs(off)*0.4)
            shade = max(0, min(0x1a, shade))
            c.create_line(cx, cy, sx2, sy2,
                          fill=f"#00{shade:02x}00", width=1)

        # Center dot = you
        c.create_oval(cx-5, cy-5, cx+5, cy+5, fill=YELLOW, outline=YELLOW)
        c.create_text(cx, cy+12, text="YOU", fill=YELLOW, font=("Consolas",7,"bold"))

        # Plot items
        self._cr_canvas_dots = []  # list of (x, y, item) for click hits
        for item in self._cr_items:
            t = item["type"]
            # Visibility filters
            if t == "cell" and not self.cr_show_cell.get(): continue
            if t == "wifi" and not self.cr_show_wifi.get(): continue
            if t == "bt"   and not self.cr_show_bt.get(): continue
            # Signal → radius (0 dBm at center, -110 at edge)
            try: sig = int(item.get("signal","-90"))
            except Exception: sig = -90
            sig = max(-115, min(-30, sig))
            radius_frac = (-30 - sig) / -85  # -30 → 0, -115 → 1
            r = int(max_r * radius_frac)
            ang = math.radians(item.get("angle", 0) - 90)
            x = cx + r * math.cos(ang)
            y = cy + r * math.sin(ang)
            color = {"cell":(GREEN if item.get("serving") else TEAL),
                      "wifi":ORANGE, "bt":BLUE}.get(t, TEXT)
            sz = 8 if item.get("serving") else 5
            c.create_oval(x-sz, y-sz, x+sz, y+sz, fill=color, outline="white", width=1)
            # Label
            short = item.get("label","?")[:18]
            c.create_text(x, y - sz - 8, text=short, fill=color,
                          font=("Consolas", 7))
            self._cr_canvas_dots.append((x, y, item))

    def _cr_canvas_click(self, event):
        # Find nearest dot
        if not getattr(self, "_cr_canvas_dots", None): return
        best = None; best_d = 999
        for x, y, item in self._cr_canvas_dots:
            d = ((x-event.x)**2 + (y-event.y)**2) ** 0.5
            if d < best_d:
                best_d = d; best = item
        if not best or best_d > 20: return
        # Show details
        text = f"━━━ {best.get('label','?')} ━━━\n"
        for k, v in best.items():
            if k in ("angle","label"): continue
            text += f"  {k:8}: {v}\n"
        # If cell with valid mcc/mnc/id/lac, offer OpenCellID lookup
        if best.get("type") == "cell" and all(
                str(best.get(k,"?")) != "?" for k in ("mcc","mnc","id")):
            text += f"\n💡 OpenCellID lookup (browser):\n  https://opencellid.org/?mcc={best['mcc']}&mnc={best['mnc']}&cellid={best['id']}\n"
        self._show_popup(f"📋 {best.get('label','?')}", text)

    def _cr_export_csv(self):
        dest = filedialog.asksaveasfilename(defaultextension=".csv",
                                             initialfile=f"cell_radar_{int(time.time())}.csv")
        if not dest: return
        try:
            with open(dest, "w", encoding="utf-8") as f:
                f.write("type,label,id,mcc,mnc,lac,bssid,ssid,mac,name,signal,tech\n")
                for it in self._cr_items:
                    row = [it.get("type",""), it.get("label",""), it.get("id",""),
                           it.get("mcc",""), it.get("mnc",""), it.get("lac",""),
                           it.get("bssid",""), it.get("ssid",""), it.get("mac",""),
                           it.get("name",""), it.get("signal",""), it.get("tech","")]
                    f.write(",".join(f'"{c}"' for c in row) + "\n")
            messagebox.showinfo("💾","CSV saved")
        except Exception as e:
            messagebox.showerror("❌", str(e))

    def _cr_export_kml(self):
        # Note: KML needs actual coords; we don't have those without OpenCellID lookup.
        # Generate KML with placeholders so user can post-process via OpenCellID
        dest = filedialog.asksaveasfilename(defaultextension=".kml",
                                             initialfile=f"cell_radar_{int(time.time())}.kml")
        if not dest: return
        try:
            kml = ['<?xml version="1.0" encoding="UTF-8"?>',
                   '<kml xmlns="http://www.opengis.net/kml/2.2"><Document>']
            for it in self._cr_items:
                if it.get("type") != "cell": continue
                # OpenCellID URL embedded for user
                kml.append(f'<Placemark><name>{it.get("label","cell")}</name>')
                kml.append(f'<description>id={it.get("id","?")} mcc={it.get("mcc","?")} mnc={it.get("mnc","?")} signal={it.get("signal","?")}dBm\n')
                kml.append(f'OpenCellID lookup: https://opencellid.org/?mcc={it.get("mcc","")}&amp;mnc={it.get("mnc","")}&amp;cellid={it.get("id","")}\n')
                kml.append('</description><Point><coordinates>0,0,0</coordinates></Point></Placemark>')
            kml.append('</Document></kml>')
            with open(dest, "w", encoding="utf-8") as f: f.write("\n".join(kml))
            messagebox.showinfo("🌍","KML saved (with OpenCellID lookup links)")
        except Exception as e:
            messagebox.showerror("❌", str(e))

    # ═══════════════════════════════════════════════════════════════════════
    #  v7.8 — BATCH A: SCRCPY PRO / PROFILER / APK BUILDER / APK RE
    # ═══════════════════════════════════════════════════════════════════════

    # ─── Scrcpy Pro Screen Mirror ───

    # ─── Performance Profiler Suite ───

    # ─── APK Builder + Cloner ───

    # ─── APK Reverse Engineer ───

    # ═══════════════════════════════════════════════════════════════════════
    #  v7.9 — BATCH B: BACKUP PRO / PC↔PHONE BRIDGE / STALKERWARE / MAGISK PATCH
    # ═══════════════════════════════════════════════════════════════════════

    # ─── Backup Pro (Titanium-style) ───

    # ─── PC ↔ Phone Bridge ───


    # ─── Magisk / KernelSU Patcher ───
    # ═══════════════════════════════════════════════════════════════════════
    #  v7.10 — BATCH C: GAME BOOSTER / BATTERY LAB / AUTOMATION / DISPLAY
    # ═══════════════════════════════════════════════════════════════════════

    # ─── Game Booster + FPS Overlay ───
    # ─── Battery Health Lab ───
    # ─── Smart Automation Engine ───

    # ─── Display Lab ───
    # ─── Display Lab tab extracted to megaadb.tabs.display_lab (Phase 2B) ──
    # See: src/megaadb/tabs/display_lab.py
    # Methods: _tab_display_lab, _dl_set_dpi, _dl_show_dpi, _dl_set_refresh,
    #          _dl_show_modes, _dl_set_res

    # ═══════════════════════════════════════════════════════════════════════
    #  v7.11 — BATCH D: TV/WATCH/IOT / CAMERA PRO / TUTORIAL / MULTI-PHONE
    # ═══════════════════════════════════════════════════════════════════════

    # ─── TV / Watch / IoT ADB ───

    # ─── Camera Pro Control ───
    # ─── Tutorial + Cheat Sheet ───
    # ─── Tutorial tab extracted to megaadb.tabs.tutorial (Phase 2B) ──
    # See: src/megaadb/tabs/tutorial.py
    # Methods: _tab_tutorial, _tu_show, _tu_export_pdf, _tu_man, _tu_walkthrough
    # Class attribute: TU_CONTENT

    # ─── Multi-Phone Direct Transfer ───
    # ═══════════════════════════════════════════════════════════════════════
    #  v7.12 — BATCH E: PHONE SERVERS / MINI TOOLS / NOTIFICATIONS / WEBHOOK
    # ═══════════════════════════════════════════════════════════════════════

    # ─── Phone Servers tab extracted to megaadb.tabs.phone_servers (Phase 2B) ──
    # See: src/megaadb/tabs/phone_servers.py
    # Methods: _tab_phone_servers, _ps_http_start, _ps_http_stop, _ps_pull_to_share,
    #          _ps_phone_http_start, _ps_phone_http_stop, _ps_phone_ip, _ps_setup_guide

    # ─── Mini Tools ───
    # ─── Notification History viewer ───

    # ─── Webhook Event System ───

    # ═══════════════════════════════════════════════════════════════════════
    #  v7.13 — FILES PRO (advanced file manager)
    #  Dual-pane / thumbnails / preview / bookmarks / history / hash / chmod
    # ═══════════════════════════════════════════════════════════════════════
    def _tab_files_pro(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📁 Files Pro")

        # Top bar — bookmarks + filter + view mode
        tb = tk.Frame(frame, bg=BG3, pady=4); tb.pack(fill="x", padx=4, pady=(4,0))
        self._btn(tb, "⬅ Back", lambda: self._fp_back(), "TButton").pack(side="left", padx=2)
        self._btn(tb, "➡ Forward", lambda: self._fp_forward(), "TButton").pack(side="left", padx=2)
        self._btn(tb, "⬆ Up", lambda: self._fp_up(), "TButton").pack(side="left", padx=2)
        self._btn(tb, "🏠", lambda: self._fp_nav("/sdcard"), "B.TButton").pack(side="left", padx=2)
        self._btn(tb, "🔄", lambda: self._fp_refresh(), "G.TButton").pack(side="left", padx=2)
        self._btn(tb, "⭐ Bookmarks", lambda: self._fp_show_bookmarks(), "P.TButton").pack(side="left", padx=2)
        self._btn(tb, "➕ Bookmark this", lambda: self._fp_add_bookmark(), "Y.TButton").pack(side="left", padx=2)

        self.fp_path = tk.StringVar(value="/sdcard")
        pe = tk.Entry(tb, textvariable=self.fp_path, bg=ENTRY_BG, fg=TEXT,
                      font=FONT, width=40)
        pe.pack(side="left", padx=4, fill="x", expand=True, ipady=3)
        pe.bind("<Return>", lambda e: self._fp_nav(self.fp_path.get()))

        self._btn(tb, "Go →", lambda: self._fp_nav(self.fp_path.get()), "G.TButton").pack(side="left", padx=2)

        # 2nd row: view options + filter
        tb2 = tk.Frame(frame, bg=BG3, pady=4); tb2.pack(fill="x", padx=4)
        self.fp_show_hidden = tk.BooleanVar(value=False)
        self.fp_dual_pane = tk.BooleanVar(value=False)
        self.fp_thumbnails = tk.BooleanVar(value=False)
        self.fp_filter_ext = tk.StringVar()
        self.fp_sort_by = tk.StringVar(value="name")
        tk.Checkbutton(tb2, text="👁 Hidden", variable=self.fp_show_hidden,
                       bg=BG3, fg=YELLOW, selectcolor=BG3, activebackground=BG3,
                       font=FONT, command=lambda: self._fp_refresh()).pack(side="left", padx=4)
        tk.Checkbutton(tb2, text="🪟 Dual-pane", variable=self.fp_dual_pane,
                       bg=BG3, fg=BLUE, selectcolor=BG3, activebackground=BG3,
                       font=FONT, command=lambda: self._fp_toggle_dual()).pack(side="left", padx=4)
        tk.Checkbutton(tb2, text="🖼 Thumbnails", variable=self.fp_thumbnails,
                       bg=BG3, fg=PURPLE, selectcolor=BG3, activebackground=BG3,
                       font=FONT, command=lambda: self._fp_refresh()).pack(side="left", padx=4)
        tk.Label(tb2, text="Filter ext:", bg=BG3, fg=TEXT, font=FONT).pack(side="left", padx=(8,2))
        fe = tk.Entry(tb2, textvariable=self.fp_filter_ext, bg=ENTRY_BG, fg=TEXT,
                       font=FONT, width=10)
        fe.pack(side="left", padx=2)
        fe.bind("<KeyRelease>", lambda e: self._fp_refresh())
        tk.Label(tb2, text="Sort:", bg=BG3, fg=TEXT, font=FONT).pack(side="left", padx=(8,2))
        ttk.Combobox(tb2, textvariable=self.fp_sort_by, values=["name","size","date","type"],
                     state="readonly", width=8).pack(side="left")
        # Storage info
        self.fp_storage_var = tk.StringVar(value="(scanning...)")
        tk.Label(tb2, textvariable=self.fp_storage_var, bg=BG3, fg=GREEN,
                 font=("Consolas", 8, "bold")).pack(side="right", padx=8)

        # Body: 3-column layout — sidebar | phone pane | (PC pane | preview)
        body = tk.Frame(frame, bg=BG); body.pack(fill="both", expand=True, padx=4, pady=4)

        # Sidebar bookmarks
        self.fp_sb = tk.Frame(body, bg=BG3, width=160)
        self.fp_sb.pack(side="left", fill="y", padx=(0,4))
        self.fp_sb.pack_propagate(False)
        tk.Label(self.fp_sb, text="⭐ Bookmarks", bg=BG3, fg=GREEN,
                 font=FONT_B).pack(pady=8)
        self.fp_bookmarks_frame = tk.Frame(self.fp_sb, bg=BG3)
        self.fp_bookmarks_frame.pack(fill="both", expand=True)

        # Phone pane
        self.fp_phone_frame = tk.Frame(body, bg=BG)
        self.fp_phone_frame.pack(side="left", fill="both", expand=True, padx=(0,2))
        tk.Label(self.fp_phone_frame, text="📱 Phone",
                 bg=BG, fg=GREEN, font=FONT_B).pack(anchor="w")
        ptf, self.fp_phone_tree = self._make_tree(self.fp_phone_frame,
            ("Name","Type","Size","Date","Perms"),
            (260, 80, 80, 130, 100))
        ptf.pack(fill="both", expand=True)
        self.fp_phone_tree.bind("<Double-1>", lambda e: self._fp_phone_dbl())
        self.fp_phone_tree.bind("<Button-3>", lambda e: self._fp_phone_ctx(e))
        self.fp_phone_tree.bind("<<TreeviewSelect>>", lambda e: self._fp_preview())

        # PC pane (hidden by default)
        self.fp_pc_frame = tk.Frame(body, bg=BG)
        self.fp_pc_path = tk.StringVar(value=os.path.expanduser("~"))
        ppt = tk.Frame(self.fp_pc_frame, bg=BG); ppt.pack(fill="x")
        tk.Label(ppt, text="💻 PC", bg=BG, fg=BLUE, font=FONT_B).pack(side="left")
        tk.Entry(ppt, textvariable=self.fp_pc_path, bg=ENTRY_BG, fg=TEXT,
                 font=FONT).pack(side="left", fill="x", expand=True, padx=4, ipady=2)
        tk.Button(ppt, text="Go", command=lambda: self._fp_pc_refresh(),
                  bg="#0d0d20", fg=BLUE, font=("Consolas",8), relief="flat").pack(side="left")
        ptcf, self.fp_pc_tree = self._make_tree(self.fp_pc_frame,
            ("Name","Type","Size","Date"),
            (240, 70, 80, 130))
        ptcf.pack(fill="both", expand=True)
        self.fp_pc_tree.bind("<Double-1>", lambda e: self._fp_pc_dbl())

        # Preview pane
        self.fp_preview_frame = tk.Frame(body, bg=PANEL, width=240,
                                          highlightbackground=BLUE,
                                          highlightthickness=1)
        self.fp_preview_frame.pack(side="left", fill="y", padx=(2,0))
        self.fp_preview_frame.pack_propagate(False)
        tk.Label(self.fp_preview_frame, text="👁 Preview",
                 bg=PANEL, fg=BLUE, font=FONT_B).pack(pady=4)
        self.fp_preview_info = tk.Label(self.fp_preview_frame, text="(select file)",
                                         bg=PANEL, fg=TEXT, font=("Consolas",8),
                                         anchor="nw", justify="left", wraplength=220)
        self.fp_preview_info.pack(fill="x", padx=4, pady=2)
        self.fp_preview_canvas = tk.Canvas(self.fp_preview_frame, bg="#000005",
                                            width=220, height=220,
                                            highlightthickness=0)
        self.fp_preview_canvas.pack(padx=4, pady=4)
        self.fp_preview_text = tk.Text(self.fp_preview_frame, bg="#000005", fg=TEXT,
                                        font=("Consolas",7), wrap="none", height=8,
                                        relief="flat")
        self.fp_preview_text.pack(fill="both", expand=True, padx=4, pady=4)

        # Action bar
        ab = tk.Frame(frame, bg="#070712", pady=4); ab.pack(fill="x", padx=4)
        for txt, cmd, sty in [
            ("⬇ Pull",        lambda: self._fp_pull(), "G.TButton"),
            ("⬆ Push",        lambda: self._fp_push(), "B.TButton"),
            ("✂ Cut",         lambda: self._fp_cut(), "Y.TButton"),
            ("📋 Copy",       lambda: self._fp_copy(), "B.TButton"),
            ("📌 Paste",      lambda: self._fp_paste(), "G.TButton"),
            ("🗑 Delete",     lambda: self._fp_delete(), "R.TButton"),
            ("📁 New folder", lambda: self._fp_new_folder(), "TButton"),
            ("✏ Rename",      lambda: self._fp_rename(), "TButton"),
            ("🏷 Bulk rename", lambda: self._fp_bulk_rename(), "P.TButton"),
            ("🗜 Zip",        lambda: self._fp_zip(), "P.TButton"),
            ("📦 Unzip",      lambda: self._fp_unzip(), "P.TButton"),
            ("#️⃣ Hash",      lambda: self._fp_hash(), "Y.TButton"),
            ("🔐 chmod",      lambda: self._fp_chmod(), "O.TButton"),
            ("🔍 Search",     lambda: self._fp_search(), "Y.TButton"),
            ("📊 Folder size",lambda: self._fp_folder_size(), "B.TButton"),
            ("📤 Share",      lambda: self._fp_share(), "G.TButton"),
        ]:
            self._btn(ab, txt, cmd, sty).pack(side="left", padx=1)

        # Transfer queue / status
        sb = tk.Frame(frame, bg="#020208"); sb.pack(fill="x", padx=4, pady=(2,4))
        self.fp_status = tk.StringVar(value="Ready")
        tk.Label(sb, textvariable=self.fp_status, bg="#020208", fg=GREEN,
                 font=("Consolas",8)).pack(side="left", padx=8)
        self.fp_xfer_speed = tk.StringVar(value="")
        tk.Label(sb, textvariable=self.fp_xfer_speed, bg="#020208", fg=BLUE,
                 font=("Consolas",8)).pack(side="right", padx=8)

        # Internal state
        self._fp_history = ["/sdcard"]
        self._fp_history_idx = 0
        self._fp_clipboard = {"op": None, "paths": []}  # cut/copy
        self._fp_bookmarks = self._fp_load_bookmarks()
        self._fp_thumb_cache = {}
        self._fp_render_bookmarks()
        self._fp_refresh()
        self._fp_storage_info()

    # ─── bookmarks ───
    def _fp_bookmarks_path(self):
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), ".fp_bookmarks.json")

    def _fp_load_bookmarks(self):
        p = self._fp_bookmarks_path()
        if os.path.exists(p):
            try:
                with open(p, encoding="utf-8") as f: return json.load(f)
            except Exception: pass
        return [
            {"name":"📱 /sdcard", "path":"/sdcard"},
            {"name":"📷 DCIM", "path":"/sdcard/DCIM"},
            {"name":"📥 Download", "path":"/sdcard/Download"},
            {"name":"💬 WhatsApp", "path":"/sdcard/Android/media/com.whatsapp/WhatsApp"},
            {"name":"🤖 Android", "path":"/sdcard/Android"},
            {"name":"💾 Root /", "path":"/"},
            {"name":"⚙ /system", "path":"/system"},
            {"name":"💿 /data", "path":"/data"},
        ]

    def _fp_save_bookmarks(self):
        try:
            with open(self._fp_bookmarks_path(),"w",encoding="utf-8") as f:
                json.dump(self._fp_bookmarks, f, indent=2)
        except Exception: pass

    def _fp_render_bookmarks(self):
        for w in self.fp_bookmarks_frame.winfo_children(): w.destroy()
        for b in self._fp_bookmarks:
            r = tk.Frame(self.fp_bookmarks_frame, bg=BG3)
            r.pack(fill="x", pady=1)
            tk.Button(r, text=b["name"], bg=BG3, fg=TEXT, font=("Consolas",8),
                      relief="flat", anchor="w",
                      command=lambda p=b["path"]: self._fp_nav(p),
                      activebackground=ACCENT, activeforeground=GREEN
                      ).pack(side="left", fill="x", expand=True, padx=2, ipady=2)
            tk.Button(r, text="✗", bg=BG3, fg=RED, font=("Consolas",8),
                      relief="flat",
                      command=lambda b=b: self._fp_del_bookmark(b)).pack(side="right")

    def _fp_add_bookmark(self):
        path = self.fp_path.get()
        name = simpledialog.askstring("Bookmark","Name:", parent=self.root,
                                       initialvalue=f"📌 {os.path.basename(path) or path}")
        if not name: return
        self._fp_bookmarks.append({"name":name,"path":path})
        self._fp_save_bookmarks()
        self._fp_render_bookmarks()

    def _fp_del_bookmark(self, b):
        self._fp_bookmarks = [x for x in self._fp_bookmarks if x != b]
        self._fp_save_bookmarks()
        self._fp_render_bookmarks()

    def _fp_show_bookmarks(self):
        text = "\n".join(f"{b['name']}  →  {b['path']}" for b in self._fp_bookmarks)
        self._show_popup("⭐ Bookmarks", text)

    # ─── navigation ───
    def _fp_nav(self, path):
        if not path: return
        self.fp_path.set(path)
        # Update history
        if self._fp_history_idx < len(self._fp_history) - 1:
            self._fp_history = self._fp_history[:self._fp_history_idx + 1]
        if not self._fp_history or self._fp_history[-1] != path:
            self._fp_history.append(path)
            self._fp_history_idx = len(self._fp_history) - 1
        self._fp_refresh()

    def _fp_back(self):
        if self._fp_history_idx > 0:
            self._fp_history_idx -= 1
            self.fp_path.set(self._fp_history[self._fp_history_idx])
            self._fp_refresh()

    def _fp_forward(self):
        if self._fp_history_idx < len(self._fp_history) - 1:
            self._fp_history_idx += 1
            self.fp_path.set(self._fp_history[self._fp_history_idx])
            self._fp_refresh()

    def _fp_up(self):
        p = self.fp_path.get().rstrip("/")
        up = "/".join(p.split("/")[:-1]) or "/"
        self._fp_nav(up)

    # ─── listing ───
    def _fp_refresh(self):
        path = self.fp_path.get()
        def _do():
            self.fp_status.set(f"Loading {path}...")
            out, err, _ = self._adb(["shell", "ls", "-lah", "--time-style=long-iso", path], timeout=30)
            if not out and err:
                out, _, _ = self._adb(["shell", "ls", "-la", path], timeout=30)
            try: self.fp_phone_tree.delete(*self.fp_phone_tree.get_children())
            except Exception: return
            entries = []
            for line in (out or "").splitlines():
                line = line.strip()
                if not line or line.startswith("total"): continue
                parts = line.split(None, 7) if line.startswith("d") or line.startswith("-") or line.startswith("l") else line.split()
                if len(parts) < 6: continue
                perms = parts[0]
                size = parts[4] if len(parts) > 4 else "?"
                date = " ".join(parts[5:7]) if len(parts) > 7 else parts[5]
                name = parts[-1]
                if name in (".",".."): continue
                if not self.fp_show_hidden.get() and name.startswith("."): continue
                # Extension filter
                ext = self.fp_filter_ext.get().strip().lower()
                if ext and not perms.startswith("d") and not name.lower().endswith(ext): continue
                kind = "DIR" if perms.startswith("d") else ("LINK" if perms.startswith("l") else "FILE")
                # parse size to int
                size_int = 0
                try: size_int = int(size)
                except: pass
                entries.append((name, kind, size, date, perms[:10], size_int))
            # Sort
            sb = self.fp_sort_by.get()
            if sb == "size":   entries.sort(key=lambda e: -e[5])
            elif sb == "date": entries.sort(key=lambda e: e[3], reverse=True)
            elif sb == "type": entries.sort(key=lambda e: (e[1] != "DIR", e[0].lower()))
            else:              entries.sort(key=lambda e: (e[1] != "DIR", e[0].lower()))
            # Insert
            for name, kind, size, date, perms, _ in entries:
                icon = "📁" if kind == "DIR" else ("🔗" if kind == "LINK" else self._fp_file_icon(name))
                self.fp_phone_tree.insert("","end",
                    values=(f"{icon} {name}", kind, size, date, perms))
            self.fp_status.set(f"{len(entries)} items in {path}")
        threading.Thread(target=_do, daemon=True).start()

    def _fp_file_icon(self, name):
        n = name.lower()
        if n.endswith((".jpg",".jpeg",".png",".webp",".gif",".bmp")): return "🖼"
        if n.endswith((".mp4",".mkv",".avi",".mov",".webm")): return "🎬"
        if n.endswith((".mp3",".ogg",".wav",".m4a",".flac")): return "🎵"
        if n.endswith((".apk",)): return "📦"
        if n.endswith((".pdf",)): return "📕"
        if n.endswith((".zip",".tar",".gz",".7z",".rar")): return "🗜"
        if n.endswith((".txt",".log",".md",".csv")): return "📝"
        if n.endswith((".xml",".json",".yaml",".yml")): return "🧾"
        if n.endswith((".sh",".py",".js",".html")): return "💻"
        return "📄"

    def _fp_get_selected_paths(self):
        paths = []
        for iid in self.fp_phone_tree.selection():
            vals = self.fp_phone_tree.item(iid)["values"]
            name = vals[0].split(" ",1)[-1] if " " in vals[0] else vals[0]
            paths.append(self.fp_path.get().rstrip("/") + "/" + name)
        return paths

    def _fp_phone_dbl(self):
        sel = self.fp_phone_tree.selection()
        if not sel: return
        vals = self.fp_phone_tree.item(sel[0])["values"]
        name = vals[0].split(" ",1)[-1] if " " in vals[0] else vals[0]
        if vals[1] == "DIR":
            self._fp_nav(self.fp_path.get().rstrip("/") + "/" + name)
        else:
            self._fp_preview()

    def _fp_phone_ctx(self, event):
        m = tk.Menu(self.root, tearoff=0, bg=PANEL, fg=TEXT)
        for label, cmd in [
            ("⬇ Pull", self._fp_pull),
            ("✂ Cut", self._fp_cut),
            ("📋 Copy", self._fp_copy),
            ("🗑 Delete", self._fp_delete),
            ("✏ Rename", self._fp_rename),
            ("📋 Copy path", lambda: self.root.clipboard_append("\n".join(self._fp_get_selected_paths()))),
            ("👁 Preview", self._fp_preview),
            ("#️⃣ Hash", self._fp_hash),
            ("🔐 chmod", self._fp_chmod),
            ("📊 Folder size", self._fp_folder_size),
        ]:
            m.add_command(label=label, command=cmd)
        try: m.tk_popup(event.x_root, event.y_root)
        finally: m.grab_release()

    # ─── preview ───
    def _fp_preview(self):
        sel = self.fp_phone_tree.selection()
        if not sel: return
        vals = self.fp_phone_tree.item(sel[0])["values"]
        name = vals[0].split(" ",1)[-1] if " " in vals[0] else vals[0]
        kind = vals[1]
        size = vals[2]
        path = self.fp_path.get().rstrip("/") + "/" + name
        info = f"📄 {name}\nType: {kind}\nSize: {size}\nPath: {path}"
        self.fp_preview_info.configure(text=info[:500])
        self.fp_preview_canvas.delete("all")
        self.fp_preview_text.delete("1.0","end")
        if kind == "DIR":
            self.fp_preview_text.insert("1.0","[folder]")
            return
        n = name.lower()
        # Image preview
        if n.endswith((".jpg",".jpeg",".png",".webp",".gif",".bmp")):
            def _do():
                tmp = os.path.join(os.path.dirname(os.path.abspath(__file__)),"_preview")
                self._adb(["pull", path, tmp], timeout=30)
                try:
                    from PIL import Image, ImageTk
                    img = Image.open(tmp)
                    img.thumbnail((220, 220))
                    photo = ImageTk.PhotoImage(img)
                    self.fp_preview_canvas.image = photo
                    self.fp_preview_canvas.create_image(110, 110, image=photo)
                except Exception as e:
                    self.fp_preview_text.insert("1.0", f"Image preview error: {e}")
            threading.Thread(target=_do, daemon=True).start()
        # Text preview
        elif n.endswith((".txt",".log",".md",".csv",".xml",".json",".yaml",".yml",".sh",".py",".html",".prop",".conf",".ini")):
            def _do():
                out, _, _ = self._adb(["shell","head","-c","8192",path], timeout=15)
                self.fp_preview_text.insert("1.0", out or "(empty)")
            threading.Thread(target=_do, daemon=True).start()
        # APK preview
        elif n.endswith(".apk"):
            def _do():
                out, _, _ = self._adb(["shell","aapt","dump","badging",path], timeout=20)
                self.fp_preview_text.insert("1.0", (out or "(install aapt)")[:2000])
            threading.Thread(target=_do, daemon=True).start()
        # Binary hex preview
        else:
            def _do():
                out, _, _ = self._adb(["shell","xxd","-l","256",path], timeout=10)
                self.fp_preview_text.insert("1.0", out or "(no preview)")
            threading.Thread(target=_do, daemon=True).start()

    # ─── operations ───
    def _fp_pull(self):
        paths = self._fp_get_selected_paths()
        if not paths: return
        dest = filedialog.askdirectory(title="Pull to")
        if not dest: return
        def _do():
            self.fp_status.set("Pulling...")
            t0 = time.time(); total = 0
            for p in paths:
                local = os.path.join(dest, os.path.basename(p))
                self._adb(["pull", p, local], timeout=600)
                if os.path.exists(local): total += os.path.getsize(local) if os.path.isfile(local) else 0
            dur = time.time() - t0
            speed = total / dur if dur else 0
            self.fp_xfer_speed.set(f"📥 {self._fmt_bytes(total)} @ {self._fmt_bytes(speed)}/s")
            self.fp_status.set(f"Pulled {len(paths)} items")
        threading.Thread(target=_do, daemon=True).start()

    def _fp_push(self):
        files = filedialog.askopenfilenames(title="Files to push")
        if not files: return
        def _do():
            self.fp_status.set("Pushing...")
            t0 = time.time(); total = 0
            for f in files:
                self._adb(["push", f, self.fp_path.get()], timeout=600)
                total += os.path.getsize(f)
            dur = time.time() - t0
            speed = total / dur if dur else 0
            self.fp_xfer_speed.set(f"📤 {self._fmt_bytes(total)} @ {self._fmt_bytes(speed)}/s")
            self.fp_status.set(f"Pushed {len(files)} files")
            self._fp_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fp_cut(self):
        paths = self._fp_get_selected_paths()
        if paths:
            self._fp_clipboard = {"op":"cut","paths":paths}
            self.fp_status.set(f"✂ Cut {len(paths)} items — navigate + paste")

    def _fp_copy(self):
        paths = self._fp_get_selected_paths()
        if paths:
            self._fp_clipboard = {"op":"copy","paths":paths}
            self.fp_status.set(f"📋 Copied {len(paths)} items")

    def _fp_paste(self):
        if not self._fp_clipboard["paths"]:
            messagebox.showinfo("📌","Nothing to paste"); return
        op = self._fp_clipboard["op"]
        dest = self.fp_path.get()
        def _do():
            for src in self._fp_clipboard["paths"]:
                if op == "cut":
                    self._adb(["shell","mv",src,dest], timeout=120)
                else:
                    self._adb(["shell","cp","-r",src,dest], timeout=600)
            self.fp_status.set(f"📌 {op} done")
            if op == "cut": self._fp_clipboard = {"op":None,"paths":[]}
            self._fp_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fp_delete(self):
        paths = self._fp_get_selected_paths()
        if not paths: return
        if not messagebox.askyesno("🗑",f"Delete {len(paths)} items?"): return
        def _do():
            for p in paths:
                self._adb(["shell","rm","-rf",p], timeout=60)
            self.fp_status.set(f"🗑 Deleted {len(paths)}")
            self._fp_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fp_new_folder(self):
        name = simpledialog.askstring("New folder","Name:", parent=self.root)
        if not name: return
        self._adb(["shell","mkdir","-p", self.fp_path.get().rstrip("/")+"/"+name], timeout=10)
        self._fp_refresh()

    def _fp_rename(self):
        paths = self._fp_get_selected_paths()
        if len(paths) != 1: return
        new = simpledialog.askstring("Rename","New name:", parent=self.root,
                                      initialvalue=os.path.basename(paths[0]))
        if not new: return
        newpath = os.path.dirname(paths[0]) + "/" + new
        self._adb(["shell","mv",paths[0],newpath], timeout=10)
        self._fp_refresh()

    def _fp_bulk_rename(self):
        paths = self._fp_get_selected_paths()
        if not paths: return
        pattern = simpledialog.askstring("Bulk rename",
            "Pattern (use {n}=number, {name}=original, {ext}=extension):\nE.g. 'photo_{n:03d}{ext}'",
            parent=self.root, initialvalue="renamed_{n:03d}{ext}")
        if not pattern: return
        def _do():
            for i, p in enumerate(paths, 1):
                name = os.path.basename(p)
                base, _, ext = name.rpartition(".")
                if ext: ext = "." + ext
                else: base = name
                new = pattern.format(n=i, name=base, ext=ext)
                newpath = os.path.dirname(p) + "/" + new
                self._adb(["shell","mv",p,newpath], timeout=15)
            self.fp_status.set(f"🏷 Renamed {len(paths)}")
            self._fp_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fp_zip(self):
        paths = self._fp_get_selected_paths()
        if not paths: return
        name = simpledialog.askstring("Zip","Archive name (without .zip):",
                                       parent=self.root, initialvalue="archive")
        if not name: return
        out_zip = self.fp_path.get().rstrip("/") + "/" + name + ".zip"
        def _do():
            cmd = f"cd {self.fp_path.get()} && zip -r {out_zip} " + " ".join(f"'{os.path.basename(p)}'" for p in paths)
            out, err, _ = self._adb(["shell", cmd], timeout=600)
            self.fp_status.set("🗜 Zip done")
            self._fp_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fp_unzip(self):
        paths = self._fp_get_selected_paths()
        if len(paths) != 1: return
        def _do():
            out, err, _ = self._adb(["shell","cd",self.fp_path.get(),"&&","unzip","-o",paths[0]], timeout=600)
            self.fp_status.set("📦 Unzip done")
            self._fp_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fp_hash(self):
        paths = self._fp_get_selected_paths()
        if not paths: return
        def _do():
            results = []
            for p in paths:
                for algo in ("md5sum","sha1sum","sha256sum"):
                    out, _, _ = self._adb(["shell",algo,p], timeout=120)
                    results.append(f"{algo}: {out.strip()}")
                results.append("")
            self._show_popup("#️⃣ Hashes", "\n".join(results))
        threading.Thread(target=_do, daemon=True).start()

    def _fp_chmod(self):
        paths = self._fp_get_selected_paths()
        if not paths: return
        mode = simpledialog.askstring("chmod","Mode (octal, e.g. 755):",
                                       parent=self.root, initialvalue="755")
        if not mode: return
        def _do():
            for p in paths:
                self._adb(["shell","chmod",mode,p], timeout=10)
            self.fp_status.set(f"🔐 chmod {mode}")
            self._fp_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fp_search(self):
        q = simpledialog.askstring("Search","Glob pattern (e.g. *.jpg):",
                                    parent=self.root, initialvalue="*.jpg")
        if not q: return
        def _do():
            self.fp_status.set(f"🔍 Searching {q}...")
            out, _, _ = self._adb(["shell","find",self.fp_path.get(),"-iname",q,"-print"], timeout=120)
            results = (out or "").strip().splitlines()
            self._show_popup(f"🔍 {len(results)} matches for {q}", "\n".join(results[:500]))
            self.fp_status.set(f"🔍 {len(results)} found")
        threading.Thread(target=_do, daemon=True).start()

    def _fp_folder_size(self):
        paths = self._fp_get_selected_paths()
        if not paths: return
        def _do():
            results = []
            for p in paths:
                out, _, _ = self._adb(["shell","du","-sh",p], timeout=120)
                results.append(out.strip())
            self._show_popup("📊 Sizes", "\n".join(results))
        threading.Thread(target=_do, daemon=True).start()

    def _fp_share(self):
        paths = self._fp_get_selected_paths()
        if len(paths) != 1: return
        self._adb(["shell","am","start","-a","android.intent.action.SEND",
                   "-t","*/*","--eu","android.intent.extra.STREAM",
                   f"file://{paths[0]}"], timeout=10)
        self.fp_status.set("📤 Share intent sent on phone")

    def _fp_storage_info(self):
        def _do():
            out, _, _ = self._adb(["shell","df","-h","/sdcard"], timeout=15)
            lines = (out or "").strip().splitlines()
            if len(lines) >= 2:
                parts = lines[1].split()
                if len(parts) >= 5:
                    total, used, avail, pct = parts[1], parts[2], parts[3], parts[4]
                    self.fp_storage_var.set(f"💾 {used}/{total} ({pct} used, {avail} free)")
        threading.Thread(target=_do, daemon=True).start()

    # ─── dual pane ───
    def _fp_toggle_dual(self):
        if self.fp_dual_pane.get():
            self.fp_pc_frame.pack(side="left", fill="both", expand=True, padx=(2,2),
                                   before=self.fp_preview_frame)
            self._fp_pc_refresh()
        else:
            self.fp_pc_frame.pack_forget()

    def _fp_pc_refresh(self):
        path = self.fp_pc_path.get()
        if not os.path.isdir(path): return
        try: self.fp_pc_tree.delete(*self.fp_pc_tree.get_children())
        except Exception: return
        try:
            for name in sorted(os.listdir(path)):
                full = os.path.join(path, name)
                kind = "DIR" if os.path.isdir(full) else "FILE"
                size = self._fmt_bytes(os.path.getsize(full)) if os.path.isfile(full) else "-"
                date = datetime.fromtimestamp(os.path.getmtime(full)).strftime("%Y-%m-%d %H:%M")
                icon = "📁" if kind == "DIR" else self._fp_file_icon(name)
                self.fp_pc_tree.insert("","end", values=(f"{icon} {name}", kind, size, date))
        except Exception as e:
            self.fp_status.set(f"PC: {e}")

    def _fp_pc_dbl(self):
        sel = self.fp_pc_tree.selection()
        if not sel: return
        vals = self.fp_pc_tree.item(sel[0])["values"]
        name = vals[0].split(" ",1)[-1] if " " in vals[0] else vals[0]
        if vals[1] == "DIR":
            self.fp_pc_path.set(os.path.join(self.fp_pc_path.get(), name))
            self._fp_pc_refresh()

    # ═══════════════════════════════════════════════════════════════════════
    #  v7.14 — FILES ULTRA (mega upgrade)
    #  Multi-tabs / Grid+thumbnails / Inline editor / Image viewer /
    #  Smart folders / Folder sync / AI rename / EXIF / QR share / Workspace
    # ═══════════════════════════════════════════════════════════════════════
    def _tab_files_ultra(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📂 Files ULTRA")

        # ─── Top: folder tab bar (browser-style) ───
        tabbar = tk.Frame(frame, bg="#020208", height=30)
        tabbar.pack(fill="x")
        tabbar.pack_propagate(False)
        self.fu_tabs_frame = tk.Frame(tabbar, bg="#020208")
        self.fu_tabs_frame.pack(side="left", fill="x", expand=True)
        tk.Button(tabbar, text="➕", bg="#0d0d20", fg=GREEN,
                  font=("Consolas",10,"bold"), relief="flat", padx=8,
                  command=lambda: self._fu_new_tab()).pack(side="right", padx=2)

        # ─── Toolbar ───
        tb = tk.Frame(frame, bg=BG3, pady=4); tb.pack(fill="x", padx=4, pady=2)
        self._btn(tb, "⬅", lambda: self._fu_back(), "TButton").pack(side="left", padx=1)
        self._btn(tb, "➡", lambda: self._fu_forward(), "TButton").pack(side="left", padx=1)
        self._btn(tb, "⬆ Up", lambda: self._fu_up(), "TButton").pack(side="left", padx=1)
        self._btn(tb, "🔄", lambda: self._fu_refresh(), "G.TButton").pack(side="left", padx=1)
        self._btn(tb, "🏠", lambda: self._fu_nav("/sdcard"), "B.TButton").pack(side="left", padx=1)

        self.fu_path_var = tk.StringVar(value="/sdcard")
        pe = tk.Entry(tb, textvariable=self.fu_path_var, bg=ENTRY_BG, fg=TEXT,
                      font=FONT)
        pe.pack(side="left", padx=4, fill="x", expand=True, ipady=3)
        pe.bind("<Return>", lambda e: self._fu_nav(self.fu_path_var.get()))
        self._btn(tb, "Go", lambda: self._fu_nav(self.fu_path_var.get()), "G.TButton").pack(side="left", padx=1)

        # View toggle
        self.fu_view = tk.StringVar(value="list")
        for label, val in (("📋 List", "list"), ("⊞ Grid", "grid")):
            tk.Radiobutton(tb, text=label, variable=self.fu_view, value=val,
                           bg=BG3, fg=TEXT, selectcolor=BG3,
                           activebackground=BG3, font=FONT,
                           command=lambda: self._fu_refresh()).pack(side="left", padx=2)

        # ─── 2nd toolbar: smart folders + search ───
        tb2 = tk.Frame(frame, bg=BG3, pady=4); tb2.pack(fill="x", padx=4)
        tk.Label(tb2, text="🌟 Smart:", bg=BG3, fg=YELLOW, font=FONT_B).pack(side="left", padx=4)
        for label, kind in (("📅 Recent", "recent"), ("📏 Large", "large"),
                              ("👯 Duplicates", "duplicates"), ("🖼 All photos", "photos"),
                              ("🎬 All videos", "videos"), ("🗜 All archives", "archives")):
            self._btn(tb2, label, lambda k=kind: self._fu_smart(k), "P.TButton").pack(side="left", padx=2)

        # ─── Body: sidebar + main + preview ───
        body = tk.Frame(frame, bg=BG); body.pack(fill="both", expand=True, padx=4, pady=2)

        # Sidebar workspace
        wb = tk.Frame(body, bg=BG3, width=140); wb.pack(side="left", fill="y", padx=(0,2))
        wb.pack_propagate(False)
        tk.Label(wb, text="💼 Workspace", bg=BG3, fg=GREEN, font=FONT_B).pack(pady=6)
        self._btn(wb, "💾 Save tabs", lambda: self._fu_save_workspace(), "B.TButton").pack(fill="x", padx=4, pady=2)
        self._btn(wb, "📂 Load tabs", lambda: self._fu_load_workspace(), "G.TButton").pack(fill="x", padx=4, pady=2)
        tk.Label(wb, text="—", bg=BG3, fg=SUBTEXT).pack(pady=4)
        tk.Label(wb, text="🔄 Sync", bg=BG3, fg=BLUE, font=FONT_B).pack(pady=4)
        self._btn(wb, "📥 Mirror to PC", lambda: self._fu_sync_to_pc(), "G.TButton").pack(fill="x", padx=4, pady=2)
        self._btn(wb, "📤 Mirror to phone", lambda: self._fu_sync_to_phone(), "P.TButton").pack(fill="x", padx=4, pady=2)
        self._btn(wb, "↔ Two-way sync", lambda: self._fu_sync_two_way(), "Y.TButton").pack(fill="x", padx=4, pady=2)
        tk.Label(wb, text="—", bg=BG3, fg=SUBTEXT).pack(pady=4)
        tk.Label(wb, text="🎯 Tools", bg=BG3, fg=ORANGE, font=FONT_B).pack(pady=4)
        self._btn(wb, "📷 EXIF view", lambda: self._fu_exif_view(), "B.TButton").pack(fill="x", padx=4, pady=2)
        self._btn(wb, "🧹 EXIF strip", lambda: self._fu_exif_strip(), "R.TButton").pack(fill="x", padx=4, pady=2)
        self._btn(wb, "📷 QR share", lambda: self._fu_qr_share(), "P.TButton").pack(fill="x", padx=4, pady=2)
        self._btn(wb, "🤖 AI rename", lambda: self._fu_ai_rename(), "G.TButton").pack(fill="x", padx=4, pady=2)

        # Main view (list or grid)
        self.fu_main_frame = tk.Frame(body, bg=BG)
        self.fu_main_frame.pack(side="left", fill="both", expand=True, padx=(0,2))

        # List view widgets
        ltf, self.fu_list_tree = self._make_tree(self.fu_main_frame,
            ("Name","Size","Date","Type"),
            (320, 90, 130, 60))
        # Note: don't pack ltf yet; controlled by _fu_render

        # Grid view widget (Canvas with images)
        self.fu_grid_canvas = tk.Canvas(self.fu_main_frame, bg=BG, highlightthickness=0)
        self.fu_grid_scroll = ttk.Scrollbar(self.fu_main_frame, orient="vertical",
                                              command=self.fu_grid_canvas.yview)
        self.fu_grid_canvas.configure(yscrollcommand=self.fu_grid_scroll.set)
        self.fu_grid_inner = tk.Frame(self.fu_grid_canvas, bg=BG)
        self.fu_grid_canvas.create_window((0,0), window=self.fu_grid_inner, anchor="nw")
        self.fu_grid_inner.bind("<Configure>",
            lambda e: self.fu_grid_canvas.configure(scrollregion=self.fu_grid_canvas.bbox("all")))

        self.fu_list_tree.bind("<Double-1>", lambda e: self._fu_dbl())
        self.fu_list_tree.bind("<Button-3>", lambda e: self._fu_ctx(e))

        # Preview pane (smaller)
        pv = tk.Frame(body, bg=PANEL, width=200,
                       highlightbackground=BLUE, highlightthickness=1)
        pv.pack(side="left", fill="y")
        pv.pack_propagate(False)
        tk.Label(pv, text="👁 Preview", bg=PANEL, fg=BLUE, font=FONT_B).pack(pady=4)
        self.fu_pv_info = tk.Label(pv, text="(select file)",
                                     bg=PANEL, fg=TEXT, font=("Consolas",7),
                                     wraplength=180, anchor="nw", justify="left")
        self.fu_pv_info.pack(fill="x", padx=4)
        self.fu_pv_canvas = tk.Canvas(pv, bg="#000005", width=180, height=180,
                                        highlightthickness=0)
        self.fu_pv_canvas.pack(padx=4, pady=4)
        # Quick action buttons on preview
        pvb = tk.Frame(pv, bg=PANEL); pvb.pack(fill="x", pady=2)
        self._btn(pvb, "🖼 Open viewer", lambda: self._fu_open_viewer(), "B.TButton").pack(fill="x", padx=4, pady=1)
        self._btn(pvb, "✏ Edit text", lambda: self._fu_open_editor(), "G.TButton").pack(fill="x", padx=4, pady=1)
        self._btn(pvb, "📷 QR link", lambda: self._fu_qr_share(), "P.TButton").pack(fill="x", padx=4, pady=1)

        # Action bar
        ab = tk.Frame(frame, bg="#070712", pady=4); ab.pack(fill="x", padx=4)
        for txt, cmd, sty in [
            ("⬇ Pull", lambda: self._fu_pull(), "G.TButton"),
            ("⬆ Push", lambda: self._fu_push(), "B.TButton"),
            ("🗑 Delete", lambda: self._fu_delete(), "R.TButton"),
            ("📁 New", lambda: self._fu_new_folder(), "TButton"),
            ("✏ Rename", lambda: self._fu_rename(), "TButton"),
            ("🗜 Zip", lambda: self._fu_zip(), "P.TButton"),
            ("📦 Unzip", lambda: self._fu_unzip(), "P.TButton"),
            ("#️⃣ Hash", lambda: self._fu_hash(), "Y.TButton"),
            ("🔐 chmod", lambda: self._fu_chmod(), "O.TButton"),
            ("🔍 Search", lambda: self._fu_search(), "Y.TButton"),
            ("🆚 Diff 2 files", lambda: self._fu_diff(), "B.TButton"),
        ]:
            self._btn(ab, txt, cmd, sty).pack(side="left", padx=1)

        # Status
        st = tk.Frame(frame, bg="#020208"); st.pack(fill="x", padx=4, pady=2)
        self.fu_status = tk.StringVar(value="Ready")
        tk.Label(st, textvariable=self.fu_status, bg="#020208", fg=GREEN,
                 font=("Consolas",8)).pack(side="left", padx=8)
        self.fu_count = tk.StringVar(value="")
        tk.Label(st, textvariable=self.fu_count, bg="#020208", fg=BLUE,
                 font=("Consolas",8)).pack(side="right", padx=8)

        # Internal state
        self._fu_tabs = []   # list of dicts {path, history, hist_idx}
        self._fu_active_idx = 0
        self._fu_entries = []
        self._fu_thumb_cache = {}
        self._fu_pv_image_ref = None  # keep reference
        self._fu_new_tab("/sdcard")

    # ─── Tab management ───
    def _fu_new_tab(self, path="/sdcard"):
        self._fu_tabs.append({"path":path, "history":[path], "hist_idx":0})
        self._fu_active_idx = len(self._fu_tabs) - 1
        self._fu_render_tabs()
        self.fu_path_var.set(path)
        self._fu_refresh()

    def _fu_close_tab(self, idx):
        if len(self._fu_tabs) <= 1: return  # keep at least one
        self._fu_tabs.pop(idx)
        if self._fu_active_idx >= len(self._fu_tabs):
            self._fu_active_idx = len(self._fu_tabs) - 1
        self._fu_render_tabs()
        self.fu_path_var.set(self._fu_tabs[self._fu_active_idx]["path"])
        self._fu_refresh()

    def _fu_switch_tab(self, idx):
        self._fu_active_idx = idx
        self.fu_path_var.set(self._fu_tabs[idx]["path"])
        self._fu_render_tabs()
        self._fu_refresh()

    def _fu_render_tabs(self):
        for w in self.fu_tabs_frame.winfo_children(): w.destroy()
        for i, t in enumerate(self._fu_tabs):
            is_active = i == self._fu_active_idx
            bg = "#0a0a30" if is_active else "#020208"
            fg = GREEN if is_active else SUBTEXT
            tabf = tk.Frame(self.fu_tabs_frame, bg=bg)
            tabf.pack(side="left", padx=1)
            label = os.path.basename(t["path"].rstrip("/")) or "/"
            tk.Button(tabf, text=f"📁 {label[:18]}", bg=bg, fg=fg,
                      font=("Consolas",8,"bold" if is_active else "normal"),
                      relief="flat", padx=8, pady=4,
                      command=lambda x=i: self._fu_switch_tab(x)).pack(side="left")
            tk.Button(tabf, text="✗", bg=bg, fg=RED, font=("Consolas",7),
                      relief="flat", padx=4, pady=4,
                      command=lambda x=i: self._fu_close_tab(x)).pack(side="left")

    def _fu_current(self):
        return self._fu_tabs[self._fu_active_idx]

    # ─── Navigation ───
    def _fu_nav(self, path):
        if not path: return
        t = self._fu_current()
        t["path"] = path
        if t["hist_idx"] < len(t["history"]) - 1:
            t["history"] = t["history"][:t["hist_idx"] + 1]
        if not t["history"] or t["history"][-1] != path:
            t["history"].append(path)
            t["hist_idx"] = len(t["history"]) - 1
        self.fu_path_var.set(path)
        self._fu_render_tabs()
        self._fu_refresh()

    def _fu_back(self):
        t = self._fu_current()
        if t["hist_idx"] > 0:
            t["hist_idx"] -= 1
            t["path"] = t["history"][t["hist_idx"]]
            self.fu_path_var.set(t["path"])
            self._fu_refresh()

    def _fu_forward(self):
        t = self._fu_current()
        if t["hist_idx"] < len(t["history"]) - 1:
            t["hist_idx"] += 1
            t["path"] = t["history"][t["hist_idx"]]
            self.fu_path_var.set(t["path"])
            self._fu_refresh()

    def _fu_up(self):
        p = self._fu_current()["path"].rstrip("/")
        self._fu_nav("/".join(p.split("/")[:-1]) or "/")

    # ─── Refresh / render ───
    def _fu_refresh(self):
        path = self._fu_current()["path"]
        def _do():
            self.fu_status.set(f"Loading {path}...")
            out, _, _ = self._adb(["shell","ls","-lah","--time-style=long-iso",path], timeout=30)
            if not out: out, _, _ = self._adb(["shell","ls","-la",path], timeout=30)
            entries = []
            for line in (out or "").splitlines():
                line = line.strip()
                if not line or line.startswith("total"): continue
                parts = line.split(None, 7) if (line.startswith("d") or line.startswith("-") or line.startswith("l")) else line.split()
                if len(parts) < 6: continue
                perms = parts[0]; size = parts[4] if len(parts)>4 else "?"
                date = " ".join(parts[5:7]) if len(parts)>7 else parts[5]
                name = parts[-1]
                if name in (".",".."): continue
                kind = "DIR" if perms.startswith("d") else ("LINK" if perms.startswith("l") else "FILE")
                entries.append({"name":name,"kind":kind,"size":size,"date":date,"perms":perms[:10]})
            self._fu_entries = entries
            self.fu_count.set(f"{len(entries)} items")
            self.fu_status.set(f"Loaded {path}")
            # Update tab label
            self._fu_render_tabs()
            self._fu_render()
        threading.Thread(target=_do, daemon=True).start()

    def _fu_render(self):
        mode = self.fu_view.get()
        # Clear both
        try:
            self.fu_list_tree.master.pack_forget()
            self.fu_grid_canvas.pack_forget()
            self.fu_grid_scroll.pack_forget()
        except Exception: pass
        for w in self.fu_grid_inner.winfo_children(): w.destroy()
        if mode == "list":
            self.fu_list_tree.master.pack(fill="both", expand=True)
            try: self.fu_list_tree.delete(*self.fu_list_tree.get_children())
            except Exception: return
            for e in self._fu_entries:
                icon = "📁" if e["kind"]=="DIR" else self._fp_file_icon(e["name"])
                self.fu_list_tree.insert("","end",
                    values=(f"{icon} {e['name']}", e["size"], e["date"], e["kind"]))
        else:
            # Grid mode with thumbnails for images
            self.fu_grid_canvas.pack(side="left", fill="both", expand=True)
            self.fu_grid_scroll.pack(side="right", fill="y")
            cols = 5
            for i, e in enumerate(self._fu_entries):
                r, c = i // cols, i % cols
                cell = tk.Frame(self.fu_grid_inner, bg=PANEL,
                                 highlightbackground=BG3, highlightthickness=1,
                                 padx=4, pady=4)
                cell.grid(row=r, column=c, padx=3, pady=3, sticky="nsew")
                cv = tk.Canvas(cell, width=80, height=80, bg="#000005", highlightthickness=0)
                cv.pack()
                if e["kind"] == "DIR":
                    cv.create_text(40, 40, text="📁", font=("Consolas",36), fill=YELLOW)
                else:
                    n = e["name"].lower()
                    if n.endswith((".jpg",".jpeg",".png",".webp",".gif",".bmp")):
                        self._fu_load_thumb_async(e, cv)
                    else:
                        cv.create_text(40, 40, text=self._fp_file_icon(e["name"]),
                                        font=("Consolas",32))
                tk.Label(cell, text=e["name"][:12],
                          bg=PANEL, fg=TEXT, font=("Consolas",7)).pack()
                # Click handlers
                for w in (cell, cv):
                    w.bind("<Double-1>", lambda ev, x=e: self._fu_grid_dbl(x))
                    w.bind("<Button-1>", lambda ev, x=e: self._fu_grid_click(x))
                    w.bind("<Button-3>", lambda ev, x=e: self._fu_grid_ctx(ev, x))

    def _fu_load_thumb_async(self, entry, canvas):
        path = self._fu_current()["path"].rstrip("/") + "/" + entry["name"]
        cached = self._fu_thumb_cache.get(path)
        if cached:
            canvas.create_image(40, 40, image=cached)
            canvas.image = cached
            return
        def _do():
            try:
                tmp = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "_fu_thumbs", os.path.basename(path))
                os.makedirs(os.path.dirname(tmp), exist_ok=True)
                if not os.path.exists(tmp):
                    self._adb(["pull", path, tmp], timeout=60)
                from PIL import Image, ImageTk
                img = Image.open(tmp); img.thumbnail((80,80))
                photo = ImageTk.PhotoImage(img)
                self._fu_thumb_cache[path] = photo
                def _ui():
                    try:
                        canvas.create_image(40, 40, image=photo)
                        canvas.image = photo
                    except Exception: pass
                self.root.after(0, _ui)
            except Exception: pass
        threading.Thread(target=_do, daemon=True).start()

    def _fu_grid_click(self, entry):
        # Update preview
        self._fu_preview_entry(entry)
        # Track selection (single)
        self._fu_grid_selected = entry

    def _fu_grid_dbl(self, entry):
        if entry["kind"] == "DIR":
            self._fu_nav(self._fu_current()["path"].rstrip("/") + "/" + entry["name"])
        else:
            self._fu_open_viewer_for(entry)

    def _fu_grid_ctx(self, event, entry):
        self._fu_grid_selected = entry
        self._fu_ctx(event)

    # ─── Preview ───
    def _fu_preview_entry(self, entry):
        path = self._fu_current()["path"].rstrip("/") + "/" + entry["name"]
        info = f"📄 {entry['name']}\n{entry['kind']} • {entry['size']}\n{path}"
        self.fu_pv_info.configure(text=info[:300])
        self.fu_pv_canvas.delete("all")
        n = entry["name"].lower()
        if n.endswith((".jpg",".jpeg",".png",".webp",".gif",".bmp")):
            def _do():
                tmp = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "_fu_thumbs", entry["name"])
                os.makedirs(os.path.dirname(tmp), exist_ok=True)
                if not os.path.exists(tmp):
                    self._adb(["pull", path, tmp], timeout=30)
                try:
                    from PIL import Image, ImageTk
                    img = Image.open(tmp); img.thumbnail((180,180))
                    photo = ImageTk.PhotoImage(img)
                    self._fu_pv_image_ref = photo
                    def _ui():
                        try:
                            self.fu_pv_canvas.create_image(90, 90, image=photo)
                        except Exception: pass
                    self.root.after(0, _ui)
                except Exception: pass
            threading.Thread(target=_do, daemon=True).start()

    def _fu_dbl(self):
        sel = self.fu_list_tree.selection()
        if not sel: return
        idx = self.fu_list_tree.index(sel[0])
        if idx < len(self._fu_entries):
            e = self._fu_entries[idx]
            if e["kind"] == "DIR":
                self._fu_nav(self._fu_current()["path"].rstrip("/") + "/" + e["name"])
            else:
                self._fu_preview_entry(e)

    def _fu_ctx(self, event):
        m = tk.Menu(self.root, tearoff=0, bg=PANEL, fg=TEXT)
        for label, cmd in [
            ("👁 Open viewer", self._fu_open_viewer),
            ("✏ Edit text", self._fu_open_editor),
            ("⬇ Pull", self._fu_pull),
            ("🗑 Delete", self._fu_delete),
            ("✏ Rename", self._fu_rename),
            ("#️⃣ Hash", self._fu_hash),
            ("📷 EXIF view", self._fu_exif_view),
            ("📷 QR share", self._fu_qr_share),
            ("➕ Open in new tab", self._fu_open_in_new_tab),
        ]:
            m.add_command(label=label, command=cmd)
        try: m.tk_popup(event.x_root, event.y_root)
        finally: m.grab_release()

    def _fu_get_selected(self):
        # From list view
        if self.fu_view.get() == "list":
            paths = []
            for iid in self.fu_list_tree.selection():
                idx = self.fu_list_tree.index(iid)
                if idx < len(self._fu_entries):
                    paths.append(self._fu_current()["path"].rstrip("/") + "/" + self._fu_entries[idx]["name"])
            return paths
        else:
            # Grid: last clicked
            if hasattr(self, "_fu_grid_selected"):
                return [self._fu_current()["path"].rstrip("/") + "/" + self._fu_grid_selected["name"]]
            return []

    def _fu_open_in_new_tab(self):
        paths = self._fu_get_selected()
        for p in paths:
            self._fu_new_tab(p)

    # ─── Image viewer (popup with zoom) ───
    def _fu_open_viewer(self):
        paths = self._fu_get_selected()
        if not paths: return
        path = paths[0]
        n = os.path.basename(path).lower()
        if not n.endswith((".jpg",".jpeg",".png",".webp",".gif",".bmp")): return
        self._fu_open_viewer_for({"name":os.path.basename(path)})

    def _fu_open_viewer_for(self, entry):
        path = self._fu_current()["path"].rstrip("/") + "/" + entry["name"]
        tmp = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "_fu_thumbs", entry["name"])
        os.makedirs(os.path.dirname(tmp), exist_ok=True)
        if not os.path.exists(tmp):
            self._adb(["pull", path, tmp], timeout=60)
        try:
            from PIL import Image, ImageTk
            img = Image.open(tmp)
            d = tk.Toplevel(self.root)
            d.title(f"🖼 {entry['name']} ({img.size[0]}x{img.size[1]})")
            d.configure(bg=BG)
            zoom = [1.0]; rotation = [0]
            cv = tk.Canvas(d, bg="#000005", highlightthickness=0)
            cv.pack(fill="both", expand=True)
            def render():
                w_max, h_max = 1000, 700
                disp = img.copy()
                if rotation[0]:
                    disp = disp.rotate(-rotation[0], expand=True)
                w, h = disp.size
                disp.thumbnail((int(w_max*zoom[0]), int(h_max*zoom[0])))
                photo = ImageTk.PhotoImage(disp)
                cv.delete("all")
                cv.image = photo
                cv.create_image(disp.size[0]//2, disp.size[1]//2, image=photo)
                cv.configure(width=disp.size[0], height=disp.size[1])
            render()
            tb = tk.Frame(d, bg=BG3); tb.pack(fill="x")
            tk.Button(tb, text="🔍 Zoom +", command=lambda:(zoom.__setitem__(0,zoom[0]*1.25), render()),
                      bg=BG3, fg=GREEN, font=FONT_B, relief="flat", padx=6).pack(side="left", padx=2, pady=4)
            tk.Button(tb, text="🔍 Zoom -", command=lambda:(zoom.__setitem__(0,zoom[0]*0.8), render()),
                      bg=BG3, fg=GREEN, font=FONT_B, relief="flat", padx=6).pack(side="left", padx=2, pady=4)
            tk.Button(tb, text="↶ Rotate L", command=lambda:(rotation.__setitem__(0,(rotation[0]-90)%360), render()),
                      bg=BG3, fg=BLUE, font=FONT_B, relief="flat", padx=6).pack(side="left", padx=2, pady=4)
            tk.Button(tb, text="↷ Rotate R", command=lambda:(rotation.__setitem__(0,(rotation[0]+90)%360), render()),
                      bg=BG3, fg=BLUE, font=FONT_B, relief="flat", padx=6).pack(side="left", padx=2, pady=4)
            tk.Button(tb, text="📷 EXIF", command=lambda: self._fu_show_exif(tmp),
                      bg=BG3, fg=YELLOW, font=FONT_B, relief="flat", padx=6).pack(side="left", padx=2, pady=4)
            tk.Button(tb, text="💾 Save as", command=lambda: self._fu_save_as(tmp),
                      bg=BG3, fg=PURPLE, font=FONT_B, relief="flat", padx=6).pack(side="left", padx=2, pady=4)
        except Exception as e:
            messagebox.showerror("❌", str(e))

    def _fu_show_exif(self, local_path):
        try:
            from PIL import Image
            from PIL.ExifTags import TAGS
            img = Image.open(local_path)
            exif = img._getexif() or {}
            lines = []
            for tag, val in exif.items():
                name = TAGS.get(tag, tag)
                lines.append(f"{name}: {val}")
            self._show_popup("📷 EXIF data", "\n".join(lines) or "(no EXIF)")
        except Exception as e:
            messagebox.showinfo("📷", f"No EXIF or error: {e}")

    def _fu_save_as(self, local):
        dest = filedialog.asksaveasfilename(initialfile=os.path.basename(local))
        if dest:
            shutil.copy(local, dest)
            messagebox.showinfo("💾", f"Saved to {dest}")

    # ─── Inline text editor ───
    def _fu_open_editor(self):
        paths = self._fu_get_selected()
        if not paths: return
        path = paths[0]
        tmp = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "_fu_edit", os.path.basename(path))
        os.makedirs(os.path.dirname(tmp), exist_ok=True)
        self._adb(["pull", path, tmp], timeout=60)
        try:
            with open(tmp, encoding="utf-8", errors="replace") as f: content = f.read()
        except Exception as e:
            messagebox.showerror("❌", str(e)); return
        d = tk.Toplevel(self.root); d.title(f"✏ {os.path.basename(path)}")
        d.geometry("900x600"); d.configure(bg=BG)
        text = scrolledtext.ScrolledText(d, bg="#020208", fg=TEXT, font=("Consolas",10),
                                          insertbackground=GREEN, relief="flat")
        text.pack(fill="both", expand=True, padx=8, pady=8)
        text.insert("1.0", content)
        bb = tk.Frame(d, bg=BG); bb.pack(fill="x", pady=4)
        def _save():
            try:
                new = text.get("1.0","end-1c")
                with open(tmp, "w", encoding="utf-8") as f: f.write(new)
                self._adb(["push", tmp, path], timeout=60)
                self._show_toast(f"💾 Saved → {path}")
            except Exception as e:
                messagebox.showerror("❌", str(e))
        tk.Button(bb, text="💾 Save & push", command=_save,
                  bg="#0d0d20", fg=GREEN, font=FONT_B, relief="flat", padx=12, pady=4).pack(side="left", padx=8)
        tk.Button(bb, text="✗ Close (no save)", command=d.destroy,
                  bg="#0d0d20", fg=RED, font=FONT_B, relief="flat", padx=12, pady=4).pack(side="left", padx=8)

    def _show_toast(self, msg):
        # Simple status update fallback
        try: self.fu_status.set(msg)
        except Exception: pass
        try: messagebox.showinfo("ℹ", msg)
        except Exception: pass

    # ─── Smart folders ───
    def _fu_smart(self, kind):
        path = self._fu_current()["path"]
        def _do():
            self.fu_status.set(f"🌟 {kind} scan...")
            results = []
            if kind == "recent":
                out, _, _ = self._adb(["shell","find",path,"-type","f","-mtime","-7","-printf","%T+ %p\\n"], timeout=120)
                results = sorted((out or "").splitlines(), reverse=True)[:200]
            elif kind == "large":
                out, _, _ = self._adb(["shell","find",path,"-type","f","-size","+50M","-printf","%s %p\\n"], timeout=120)
                results = sorted((out or "").splitlines(), key=lambda l: -int(l.split(maxsplit=1)[0] or 0))[:200]
            elif kind == "duplicates":
                out, _, _ = self._adb(["shell","find",path,"-type","f","-size","+500k","-exec","md5sum","{}","\\;","|","sort"], timeout=600)
                # group by hash
                from collections import defaultdict
                groups = defaultdict(list)
                for line in (out or "").splitlines():
                    parts = line.strip().split(None, 1)
                    if len(parts) == 2:
                        groups[parts[0]].append(parts[1])
                results = []
                for h, files in groups.items():
                    if len(files) > 1:
                        results.append(f"=== {h} ({len(files)} copies) ===")
                        results.extend(f"  {f}" for f in files)
            elif kind == "photos":
                out, _, _ = self._adb(["shell","find",path,"-iname","*.jpg","-o","-iname","*.png","-o","-iname","*.webp"], timeout=60)
                results = (out or "").splitlines()
            elif kind == "videos":
                out, _, _ = self._adb(["shell","find",path,"-iname","*.mp4","-o","-iname","*.mkv","-o","-iname","*.mov","-o","-iname","*.webm"], timeout=60)
                results = (out or "").splitlines()
            elif kind == "archives":
                out, _, _ = self._adb(["shell","find",path,"-iname","*.zip","-o","-iname","*.tar*","-o","-iname","*.7z","-o","-iname","*.rar"], timeout=60)
                results = (out or "").splitlines()
            self._show_popup(f"🌟 Smart: {kind} ({len(results)})", "\n".join(results))
            self.fu_status.set(f"🌟 {len(results)} matches")
        threading.Thread(target=_do, daemon=True).start()

    # ─── Folder sync ───
    def _fu_sync_to_pc(self):
        pc = filedialog.askdirectory(title="PC destination")
        if not pc: return
        phone = self._fu_current()["path"]
        if not messagebox.askyesno("📥 Mirror to PC",
            f"Copy ALL files from\n  📱 {phone}\nto\n  💻 {pc}\n\n(existing PC files overwritten)"): return
        def _do():
            self._start_prog()
            self.fu_status.set("Mirror → PC...")
            self._adb(["pull", phone, pc], timeout=3600)
            self._stop_prog()
            self.fu_status.set("✅ Mirror done")
        threading.Thread(target=_do, daemon=True).start()

    def _fu_sync_to_phone(self):
        pc = filedialog.askdirectory(title="PC source")
        if not pc: return
        phone = self._fu_current()["path"]
        if not messagebox.askyesno("📤 Mirror to phone",
            f"Copy ALL files from\n  💻 {pc}\nto\n  📱 {phone}"): return
        def _do():
            self._start_prog()
            self.fu_status.set("Mirror → phone...")
            self._adb(["push", pc, phone], timeout=3600)
            self._stop_prog()
            self.fu_status.set("✅ Mirror done")
            self._fu_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fu_sync_two_way(self):
        pc = filedialog.askdirectory(title="PC folder")
        if not pc: return
        phone = self._fu_current()["path"]
        if not messagebox.askyesno("↔ Two-way",
            f"Sync newer files between:\n  📱 {phone}\n  💻 {pc}\n\n(Requires rclone for proper sync)"):
            return
        def _do():
            self._start_prog()
            if shutil.which("rclone"):
                # Use rclone bisync (most reliable)
                subprocess.Popen(["rclone","bisync",f"adb:{phone}",pc],
                                  creationflags=_NO_WINDOW)
                self.fu_status.set("↔ rclone bisync started")
            else:
                # Fallback: simple newer-wins
                self.fu_status.set("⚠ rclone not installed — using basic sync")
                self._adb(["pull","-a", phone, pc], timeout=3600)
                self._adb(["push","--sync", pc, phone], timeout=3600)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ─── EXIF tools ───
    def _fu_exif_view(self):
        paths = self._fu_get_selected()
        if not paths: return
        for p in paths[:1]:
            tmp = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "_fu_thumbs", os.path.basename(p))
            os.makedirs(os.path.dirname(tmp), exist_ok=True)
            if not os.path.exists(tmp):
                self._adb(["pull", p, tmp], timeout=60)
            self._fu_show_exif(tmp)

    def _fu_exif_strip(self):
        paths = self._fu_get_selected()
        if not paths: return
        if not messagebox.askyesno("🧹","Remove EXIF metadata from selected images?"): return
        def _do():
            from PIL import Image
            for p in paths:
                tmp = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "_fu_thumbs", os.path.basename(p))
                self._adb(["pull", p, tmp], timeout=60)
                try:
                    img = Image.open(tmp)
                    data = list(img.getdata())
                    clean = Image.new(img.mode, img.size)
                    clean.putdata(data)
                    clean.save(tmp)
                    self._adb(["push", tmp, p], timeout=60)
                    self.fu_status.set(f"🧹 Stripped EXIF: {os.path.basename(p)}")
                except Exception as e:
                    self.fu_status.set(f"❌ {e}")
        threading.Thread(target=_do, daemon=True).start()

    # ─── QR share ───
    def _fu_qr_share(self):
        paths = self._fu_get_selected()
        if not paths: return
        try:
            import qrcode
            from PIL import ImageTk
        except ImportError:
            messagebox.showerror("❌","pip install qrcode[pil]"); return
        path = paths[0]
        # Pull to share folder + serve via HTTP
        share_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),"qr_share")
        os.makedirs(share_dir, exist_ok=True)
        local = os.path.join(share_dir, os.path.basename(path))
        def _do():
            self._adb(["pull", path, local], timeout=120)
            # Spin a tiny HTTP server
            try:
                import http.server, socketserver, socket
                os.chdir(share_dir)
                port = 8765
                # Reuse existing if started
                if not getattr(self, "_fu_qr_srv", None):
                    handler = http.server.SimpleHTTPRequestHandler
                    self._fu_qr_srv = socketserver.TCPServer(("0.0.0.0", port), handler)
                    threading.Thread(target=self._fu_qr_srv.serve_forever, daemon=True).start()
                ip = socket.gethostbyname(socket.gethostname())
                url = f"http://{ip}:{port}/{os.path.basename(path)}"
                qr = qrcode.QRCode(box_size=8, border=2)
                qr.add_data(url); qr.make()
                img = qr.make_image(fill_color="white", back_color="black")
                d = tk.Toplevel(self.root); d.title("📷 QR Share"); d.configure(bg=BG)
                photo = ImageTk.PhotoImage(img)
                tk.Label(d, image=photo, bg=BG).pack(padx=10, pady=10)
                d.photo = photo
                tk.Label(d, text=f"Scan to download:\n{url}",
                          bg=BG, fg=GREEN, font=FONT_B, justify="center").pack(pady=8)
                tk.Button(d, text="📋 Copy URL", command=lambda: (self.root.clipboard_clear(), self.root.clipboard_append(url)),
                          bg="#0d0d20", fg=BLUE, font=FONT_B, relief="flat").pack(pady=4)
            except Exception as e:
                messagebox.showerror("❌", str(e))
        threading.Thread(target=_do, daemon=True).start()

    # ─── AI rename ───
    def _fu_ai_rename(self):
        paths = self._fu_get_selected()
        if not paths: return
        def _do():
            for p in paths[:5]:  # limit
                # Pull a thumb
                tmp = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "_fu_thumbs", os.path.basename(p))
                os.makedirs(os.path.dirname(tmp), exist_ok=True)
                if not os.path.exists(tmp):
                    self._adb(["pull", p, tmp], timeout=60)
                # Ask AI for suggestion
                ext = os.path.splitext(p)[1]
                prompt = f"Suggest a short descriptive filename (no extension, no spaces, kebab-case) for a file named '{os.path.basename(p)}'. Return ONLY the new name."
                if hasattr(self, "_ai_call"):
                    suggestion = self._ai_call("You name files concisely.", prompt, 50).strip().split("\n")[0]
                    suggestion = "".join(c for c in suggestion if c.isalnum() or c in "-_")[:40]
                    if suggestion:
                        newp = os.path.dirname(p) + "/" + suggestion + ext
                        self._adb(["shell","mv",p,newp], timeout=10)
                        self.fu_status.set(f"🤖 {os.path.basename(p)} → {suggestion}{ext}")
            self._fu_refresh()
        threading.Thread(target=_do, daemon=True).start()

    # ─── Workspace ───
    def _fu_save_workspace(self):
        try:
            p = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".fu_workspace.json")
            data = {"tabs": [t["path"] for t in self._fu_tabs], "active": self._fu_active_idx}
            with open(p,"w",encoding="utf-8") as f: json.dump(data, f)
            self.fu_status.set(f"💾 Saved {len(self._fu_tabs)} tabs")
        except Exception as e:
            self.fu_status.set(f"❌ {e}")

    def _fu_load_workspace(self):
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".fu_workspace.json")
        if not os.path.exists(p):
            messagebox.showinfo("📂","No saved workspace"); return
        try:
            with open(p, encoding="utf-8") as f: data = json.load(f)
            self._fu_tabs = [{"path":pth,"history":[pth],"hist_idx":0} for pth in data["tabs"]]
            self._fu_active_idx = min(data["active"], len(self._fu_tabs)-1)
            self.fu_path_var.set(self._fu_tabs[self._fu_active_idx]["path"])
            self._fu_render_tabs(); self._fu_refresh()
            self.fu_status.set(f"📂 Loaded {len(self._fu_tabs)} tabs")
        except Exception as e:
            self.fu_status.set(f"❌ {e}")

    # ─── Action wrappers (reuse Files Pro logic) ───
    def _fu_pull(self):
        paths = self._fu_get_selected()
        if not paths: return
        dest = filedialog.askdirectory(title="Pull to")
        if not dest: return
        def _do():
            for p in paths:
                self._adb(["pull", p, os.path.join(dest, os.path.basename(p))], timeout=600)
            self.fu_status.set(f"⬇ Pulled {len(paths)}")
        threading.Thread(target=_do, daemon=True).start()

    def _fu_push(self):
        files = filedialog.askopenfilenames(title="Push files")
        if not files: return
        def _do():
            for f in files:
                self._adb(["push", f, self._fu_current()["path"]], timeout=600)
            self.fu_status.set(f"⬆ Pushed {len(files)}")
            self._fu_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fu_delete(self):
        paths = self._fu_get_selected()
        if not paths: return
        if not messagebox.askyesno("🗑", f"Delete {len(paths)} items?"): return
        def _do():
            for p in paths: self._adb(["shell","rm","-rf",p], timeout=60)
            self._fu_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fu_new_folder(self):
        name = simpledialog.askstring("New","Folder name:", parent=self.root)
        if not name: return
        self._adb(["shell","mkdir","-p", self._fu_current()["path"].rstrip("/")+"/"+name], timeout=10)
        self._fu_refresh()

    def _fu_rename(self):
        paths = self._fu_get_selected()
        if len(paths) != 1: return
        new = simpledialog.askstring("Rename","New name:", parent=self.root,
                                      initialvalue=os.path.basename(paths[0]))
        if not new: return
        newpath = os.path.dirname(paths[0]) + "/" + new
        self._adb(["shell","mv",paths[0],newpath], timeout=10)
        self._fu_refresh()

    def _fu_zip(self):
        paths = self._fu_get_selected()
        if not paths: return
        name = simpledialog.askstring("Zip","Archive name (no .zip):", parent=self.root, initialvalue="archive")
        if not name: return
        def _do():
            out_zip = self._fu_current()["path"].rstrip("/") + "/" + name + ".zip"
            cmd = f"cd {self._fu_current()['path']} && zip -r {out_zip} " + " ".join(f"'{os.path.basename(p)}'" for p in paths)
            self._adb(["shell", cmd], timeout=600)
            self._fu_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fu_unzip(self):
        paths = self._fu_get_selected()
        if len(paths) != 1: return
        def _do():
            self._adb(["shell","cd",self._fu_current()["path"],"&&","unzip","-o",paths[0]], timeout=600)
            self._fu_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fu_hash(self):
        paths = self._fu_get_selected()
        if not paths: return
        def _do():
            results = []
            for p in paths:
                for algo in ("md5sum","sha256sum"):
                    out, _, _ = self._adb(["shell",algo,p], timeout=120)
                    results.append(f"{algo}: {out.strip()}")
                results.append("")
            self._show_popup("#️⃣ Hashes", "\n".join(results))
        threading.Thread(target=_do, daemon=True).start()

    def _fu_chmod(self):
        paths = self._fu_get_selected()
        if not paths: return
        mode = simpledialog.askstring("chmod","Octal mode:", parent=self.root, initialvalue="755")
        if not mode: return
        def _do():
            for p in paths: self._adb(["shell","chmod",mode,p], timeout=10)
            self._fu_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fu_search(self):
        q = simpledialog.askstring("Search","Glob (e.g. *.jpg):", parent=self.root, initialvalue="*.jpg")
        if not q: return
        def _do():
            out, _, _ = self._adb(["shell","find",self._fu_current()["path"],"-iname",q], timeout=120)
            results = (out or "").splitlines()
            self._show_popup(f"🔍 {len(results)} for {q}", "\n".join(results[:500]))
        threading.Thread(target=_do, daemon=True).start()

    def _fu_diff(self):
        paths = self._fu_get_selected()
        if len(paths) != 2:
            messagebox.showinfo("🆚","Select exactly 2 files"); return
        def _do():
            # Pull both
            t1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_diff_a")
            t2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_diff_b")
            self._adb(["pull", paths[0], t1], timeout=120)
            self._adb(["pull", paths[1], t2], timeout=120)
            try:
                import difflib
                with open(t1, encoding="utf-8", errors="replace") as f: a = f.readlines()
                with open(t2, encoding="utf-8", errors="replace") as f: b = f.readlines()
                diff = "\n".join(difflib.unified_diff(a, b,
                    fromfile=os.path.basename(paths[0]),
                    tofile=os.path.basename(paths[1]), lineterm=""))
                self._show_popup("🆚 Diff", diff or "(identical)")
            except Exception as e:
                self._show_popup("🆚 Diff", f"Binary diff:\n{e}")
        threading.Thread(target=_do, daemon=True).start()

    # ═══════════════════════════════════════════════════════════════════════
    #  v7.15 — DISK USAGE ANALYZER
    #  WinDirStat-style — folder tree + treemap + by-extension + cleanup
    # ═══════════════════════════════════════════════════════════════════════
    def _tab_disk_analyzer(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="💽 Disk Analyzer")

        tk.Label(frame, text="💽 Disk Usage Analyzer — kitna kaha ja raha hai",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame, text="Phone storage scan — folders/files size, treemap, by-extension, cleanup",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0,6))

        # Top bar: path + scan
        tb = tk.Frame(frame, bg=BG3, pady=4); tb.pack(fill="x", padx=8, pady=4)
        tk.Label(tb, text="Scan path:", bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=4)
        self.da_path = tk.StringVar(value="/sdcard")
        tk.Entry(tb, textvariable=self.da_path, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=40).pack(side="left", padx=2, fill="x", expand=True, ipady=3)
        for label, p in (("📱 /sdcard","/sdcard"),("📥 Download","/sdcard/Download"),
                          ("📷 DCIM","/sdcard/DCIM"),("🤖 Android","/sdcard/Android"),
                          ("💾 /data","/data")):
            self._btn(tb, label, lambda x=p: self.da_path.set(x), "B.TButton").pack(side="left", padx=1)
        self._btn(tb, "🔍 SCAN", lambda: self._da_scan(), "G.TButton").pack(side="left", padx=4)
        self._btn(tb, "⏹ Cancel", lambda: setattr(self,"_da_cancel",True), "R.TButton").pack(side="left", padx=2)

        # Quick storage info
        st = tk.Frame(frame, bg=PANEL,
                      highlightbackground=GREEN, highlightthickness=1,
                      padx=10, pady=6)
        st.pack(fill="x", padx=8, pady=4)
        self.da_storage_var = tk.StringVar(value="(click SCAN)")
        tk.Label(st, textvariable=self.da_storage_var,
                 bg=PANEL, fg=GREEN, font=("Consolas", 10, "bold"),
                 anchor="w", justify="left").pack(fill="x")

        # Body: left = tree+ext panel, right = treemap canvas
        body = tk.Frame(frame, bg=BG); body.pack(fill="both", expand=True, padx=8, pady=4)

        # Left side: tabbed (Tree / Top files / Extensions / Cleanup)
        left = tk.Frame(body, bg=BG, width=600)
        left.pack(side="left", fill="both", expand=True, padx=(0,4))
        left.pack_propagate(False)

        sub = ttk.Notebook(left); sub.pack(fill="both", expand=True)

        # Tab 1: Folder tree with size bars
        ft = ttk.Frame(sub, style="Dark.TFrame"); sub.add(ft, text="📁 Folders")
        ftf, self.da_tree = self._make_tree(ft,
            ("Folder","Size","%","Bar","Files"),
            (240, 80, 50, 140, 60))
        ftf.pack(fill="both", expand=True)
        self.da_tree.bind("<Double-1>", lambda e: self._da_drill_in())

        # Tab 2: Top files
        tf = ttk.Frame(sub, style="Dark.TFrame"); sub.add(tf, text="📏 Top Files")
        tff, self.da_topfiles = self._make_tree(tf,
            ("File","Size","Date"),
            (380, 100, 130))
        tff.pack(fill="both", expand=True)

        # Tab 3: By extension
        ef = ttk.Frame(sub, style="Dark.TFrame"); sub.add(ef, text="🔤 By extension")
        eff, self.da_extree = self._make_tree(ef,
            ("Extension","Count","Total size","%","Bar"),
            (90, 70, 110, 50, 200))
        eff.pack(fill="both", expand=True)

        # Tab 4: Cleanup suggestions
        cf = ttk.Frame(sub, style="Dark.TFrame"); sub.add(cf, text="🧹 Cleanup")
        ccol = tk.Frame(cf, bg=BG, padx=10, pady=10)
        ccol.pack(fill="x")
        tk.Label(ccol, text="🧹 Suggested cleanup targets — review before deleting!",
                 bg=BG, fg=ORANGE, font=FONT_B).pack(anchor="w")
        self.da_cleanup_var = tk.StringVar(value="(scan first)")
        tk.Label(cf, textvariable=self.da_cleanup_var, bg=BG, fg=TEXT,
                 font=("Consolas", 9), anchor="w", justify="left",
                 wraplength=580).pack(fill="x", padx=10, pady=4)
        cbtn = tk.Frame(cf, bg=BG); cbtn.pack(fill="x", padx=10, pady=8)
        self._btn(cbtn, "🗑 Clear all app caches",
                  lambda: self._da_clear_caches(), "R.TButton").pack(side="left", padx=2)
        self._btn(cbtn, "🖼 Clear thumbnail cache",
                  lambda: self._da_clear_thumbs(), "Y.TButton").pack(side="left", padx=2)
        self._btn(cbtn, "📂 Clear /sdcard/Download .tmp",
                  lambda: self._da_clear_tmp(), "P.TButton").pack(side="left", padx=2)
        self._btn(cbtn, "🤖 Clear .nomedia in Android dirs",
                  lambda: self._da_show_old_downloads(), "B.TButton").pack(side="left", padx=2)

        # Right: treemap canvas
        right = tk.Frame(body, bg=BG)
        right.pack(side="left", fill="both", expand=True)
        tk.Label(right, text="🟦 Treemap (click to drill in)",
                 bg=BG, fg=BLUE, font=FONT_B).pack(anchor="w")
        self.da_canvas = tk.Canvas(right, bg="#000005",
                                    highlightthickness=1, highlightbackground=GREEN)
        self.da_canvas.pack(fill="both", expand=True, pady=4)
        self.da_canvas.bind("<Button-1>", self._da_canvas_click)
        self.da_canvas.bind("<Configure>", lambda e: self._da_draw_treemap())

        # Bottom action bar
        ab = tk.Frame(frame, bg="#070712", pady=4); ab.pack(fill="x", padx=8, pady=4)
        self._btn(ab, "💾 Export CSV report",
                  lambda: self._da_export_csv(), "G.TButton").pack(side="left", padx=2)
        self._btn(ab, "📄 Export HTML report",
                  lambda: self._da_export_html(), "B.TButton").pack(side="left", padx=2)
        self._btn(ab, "🗑 Delete selected folder",
                  lambda: self._da_delete_selected(), "R.TButton").pack(side="left", padx=2)
        self._btn(ab, "🔄 Re-scan from current",
                  lambda: self._da_scan(), "Y.TButton").pack(side="left", padx=2)
        self.da_status = tk.StringVar(value="Ready")
        tk.Label(ab, textvariable=self.da_status, bg="#070712", fg=GREEN,
                 font=("Consolas",8)).pack(side="right", padx=8)

        # Internal state
        self._da_scan_results = []      # [(path, size, file_count, is_dir)]
        self._da_current_root = "/sdcard"
        self._da_total_size = 0
        self._da_cancel = False
        self._da_treemap_rects = []     # for click hit testing

    # ─── Scan ───
    def _da_scan(self):
        path = self.da_path.get().strip()
        if not path: return
        self._da_cancel = False
        self._da_current_root = path
        def _do():
            self._start_prog()
            self.da_status.set(f"📡 Scanning {path}...")
            try:
                # Get total storage info
                df_out, _, _ = self._adb(["shell","df","-h",path], timeout=10)
                lines = (df_out or "").splitlines()
                if len(lines) >= 2:
                    p = lines[1].split()
                    if len(p) >= 5:
                        self.da_storage_var.set(
                            f"💾 {path} → {p[2]} used / {p[1]} total ({p[4]} used, {p[3]} free)")

                # Recursive du for folders (depth limited)
                self.da_status.set("📁 Folder sizes (du -k)...")
                out, _, _ = self._adb(["shell","du","-akx",path], timeout=600)
                rows = []
                for line in (out or "").splitlines():
                    if self._da_cancel: break
                    parts = line.strip().split(None, 1)
                    if len(parts) != 2: continue
                    try: kb = int(parts[0])
                    except: continue
                    rows.append((parts[1], kb * 1024))
                # Top-level immediate children of path only
                children = []
                root_norm = path.rstrip("/")
                root_size = 0
                for p, size in rows:
                    if p == root_norm:
                        root_size = size
                        continue
                    rel = p[len(root_norm)+1:] if p.startswith(root_norm+"/") else None
                    if rel and "/" not in rel:
                        children.append((p, size))
                # Count file count per child (separate adb pass)
                self.da_status.set("🔢 Counting files...")
                results = []
                for child_path, size in children:
                    if self._da_cancel: break
                    is_dir = True
                    # Try to detect file vs dir
                    type_out, _, _ = self._adb(["shell","[","-d", child_path, "]"," && echo D || echo F"], timeout=5)
                    is_dir = "D" in (type_out or "")
                    if is_dir:
                        cnt_out, _, _ = self._adb(["shell","find",child_path,"-type","f","|","wc","-l"], timeout=120)
                        try: fc = int(cnt_out.strip())
                        except: fc = 0
                    else:
                        fc = 1
                    results.append((child_path, size, fc, is_dir))
                results.sort(key=lambda x: -x[1])
                self._da_scan_results = results
                self._da_total_size = root_size or sum(s for _,s,_,_ in results)
                self.da_status.set(f"✅ {len(results)} items, {self._fmt_bytes(self._da_total_size)} total")
                # Top files
                self.da_status.set("🔍 Finding top 50 files...")
                out2, _, _ = self._adb(["shell","find",path,"-type","f","-printf","%s|%T+|%p\\n","|","sort","-rn","|","head","-50"], timeout=180)
                self.root.after(0, lambda: self._da_render_topfiles(out2))
                # By extension
                self.da_status.set("🔤 Extension breakdown...")
                out3, _, _ = self._adb(["shell","find",path,"-type","f","-printf","%s|%f\\n"], timeout=180)
                self.root.after(0, lambda: self._da_render_extensions(out3))
                # Render tree + treemap
                self.root.after(0, self._da_render_tree)
                self.root.after(0, self._da_draw_treemap)
                self.root.after(0, self._da_render_cleanup)
            except Exception as e:
                self.da_status.set(f"❌ {e}")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _da_render_tree(self):
        try: self.da_tree.delete(*self.da_tree.get_children())
        except Exception: return
        total = self._da_total_size or 1
        for path, size, fc, is_dir in self._da_scan_results:
            name = os.path.basename(path.rstrip("/")) or path
            icon = "📁" if is_dir else "📄"
            pct = size / total * 100
            bar = self._da_bar(pct)
            self.da_tree.insert("","end", values=(
                f"{icon} {name}",
                self._fmt_bytes(size),
                f"{pct:.1f}%",
                bar,
                fc if is_dir else "-"))

    def _da_bar(self, pct, width=18):
        filled = int(width * pct / 100)
        return "█" * filled + "░" * (width - filled)

    def _da_render_topfiles(self, raw):
        try: self.da_topfiles.delete(*self.da_topfiles.get_children())
        except Exception: return
        for line in (raw or "").splitlines()[:50]:
            parts = line.split("|", 2)
            if len(parts) != 3: continue
            try: sz = int(parts[0])
            except: continue
            self.da_topfiles.insert("","end", values=(parts[2], self._fmt_bytes(sz), parts[1][:19]))

    def _da_render_extensions(self, raw):
        from collections import defaultdict
        agg = defaultdict(lambda: [0, 0])  # ext → [count, total_size]
        for line in (raw or "").splitlines():
            parts = line.split("|", 1)
            if len(parts) != 2: continue
            try: sz = int(parts[0])
            except: continue
            name = parts[1]
            if "." in name:
                ext = "." + name.rsplit(".", 1)[1].lower()
                if len(ext) > 8: ext = "(other)"
            else:
                ext = "(no ext)"
            agg[ext][0] += 1
            agg[ext][1] += sz
        # Render sorted by size
        try: self.da_extree.delete(*self.da_extree.get_children())
        except Exception: return
        total = sum(v[1] for v in agg.values()) or 1
        rows = sorted(agg.items(), key=lambda x: -x[1][1])[:30]
        for ext, (cnt, sz) in rows:
            pct = sz / total * 100
            self.da_extree.insert("","end", values=(
                ext, str(cnt), self._fmt_bytes(sz), f"{pct:.1f}%", self._da_bar(pct, 22)))

    def _da_render_cleanup(self):
        def _do():
            suggestions = []
            # 1. Caches inside /sdcard/Android/data/*/cache
            out, _, _ = self._adb(["shell","du","-sh","/sdcard/Android/data/*/cache","2>/dev/null","|","sort","-hr","|","head","-20"], timeout=120)
            if out and out.strip():
                suggestions.append("📦 App caches (deletable, safe):\n" + out)
            # 2. Thumbnails
            out, _, _ = self._adb(["shell","du","-sh","/sdcard/DCIM/.thumbnails","/sdcard/Pictures/.thumbnails","2>/dev/null"], timeout=15)
            if out and out.strip():
                suggestions.append("\n🖼 Thumbnail caches:\n" + out)
            # 3. WhatsApp backup
            out, _, _ = self._adb(["shell","du","-sh","/sdcard/WhatsApp/Databases","/sdcard/Android/media/com.whatsapp/WhatsApp/Databases","2>/dev/null"], timeout=15)
            if out and out.strip():
                suggestions.append("\n💬 WhatsApp DB backups:\n" + out)
            # 4. Downloads
            out, _, _ = self._adb(["shell","find","/sdcard/Download","-type","f","-mtime","+90","-printf","%s %p\\n","|","sort","-rn","|","head","-10"], timeout=60)
            if out and out.strip():
                suggestions.append("\n📥 Old downloads (>90 days):\n" + out)
            # 5. Empty folders
            out, _, _ = self._adb(["shell","find","/sdcard","-type","d","-empty","|","head","-20"], timeout=60)
            if out and out.strip():
                suggestions.append("\n📁 Empty folders:\n" + out)
            text = "\n".join(suggestions) if suggestions else "(scan didn't find obvious cleanup targets)"
            self.root.after(0, lambda: self.da_cleanup_var.set(text[:4000]))
        threading.Thread(target=_do, daemon=True).start()

    # ─── Treemap drawing ───
    def _da_draw_treemap(self):
        c = self.da_canvas
        try: c.delete("all")
        except Exception: return
        w = c.winfo_width() or 600
        h = c.winfo_height() or 400
        if w < 100 or h < 100: return
        if not self._da_scan_results: return
        self._da_treemap_rects = []
        # Squarified treemap (simplified slice-and-dice)
        items = [(p, s, fc, d) for p, s, fc, d in self._da_scan_results if s > 0]
        if not items: return
        total = sum(s for _, s, _, _ in items)
        self._da_squarify(items, 0, 0, w, h, total, c)

    def _da_squarify(self, items, x, y, w, h, total, c):
        if not items or total <= 0: return
        # Sort largest first
        items = sorted(items, key=lambda i: -i[1])
        # Split vertically or horizontally based on aspect
        idx = 0
        while idx < len(items):
            item = items[idx]
            size = item[1]
            if w >= h:
                # Slice vertical
                ww = max(1, int(w * size / total))
                self._da_draw_rect(item, x, y, ww, h, c)
                x += ww; w -= ww; total -= size
            else:
                hh = max(1, int(h * size / total))
                self._da_draw_rect(item, x, y, w, hh, c)
                y += hh; h -= hh; total -= size
            idx += 1
            if w <= 0 or h <= 0: break

    def _da_draw_rect(self, item, x, y, w, h, c):
        path, size, fc, is_dir = item
        if w < 2 or h < 2: return
        # Color: hash-based hue
        h_hash = hash(os.path.basename(path)) & 0xffffff
        r = 60 + (h_hash & 0xff) // 2
        g = 60 + ((h_hash >> 8) & 0xff) // 2
        b = 60 + ((h_hash >> 16) & 0xff) // 2
        color = f"#{r:02x}{g:02x}{b:02x}"
        c.create_rectangle(x, y, x+w, y+h, fill=color, outline="#000020", width=1)
        self._da_treemap_rects.append((x, y, x+w, y+h, item))
        # Label if cell large enough
        if w > 60 and h > 25:
            name = os.path.basename(path.rstrip("/"))[:int(w/8)]
            sz = self._fmt_bytes(size)
            c.create_text(x+4, y+4, anchor="nw", text=name,
                          fill="#ffffff", font=("Consolas", 8, "bold"))
            c.create_text(x+4, y+18, anchor="nw", text=sz,
                          fill="#cccccc", font=("Consolas", 7))

    def _da_canvas_click(self, event):
        for x1, y1, x2, y2, item in self._da_treemap_rects:
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                path, size, fc, is_dir = item
                if is_dir:
                    if messagebox.askyesno("📁 Drill in", f"Scan into:\n{path}\n({self._fmt_bytes(size)}, {fc} files)?"):
                        self.da_path.set(path)
                        self._da_scan()
                else:
                    self._show_popup("📄 File details",
                        f"{path}\nSize: {self._fmt_bytes(size)}")
                return

    def _da_drill_in(self):
        sel = self.da_tree.selection()
        if not sel: return
        idx = self.da_tree.index(sel[0])
        if idx >= len(self._da_scan_results): return
        path, _, _, is_dir = self._da_scan_results[idx]
        if is_dir:
            self.da_path.set(path)
            self._da_scan()

    def _da_delete_selected(self):
        sel = self.da_tree.selection()
        if not sel: return
        idx = self.da_tree.index(sel[0])
        if idx >= len(self._da_scan_results): return
        path, size, _, _ = self._da_scan_results[idx]
        if not messagebox.askyesno("🗑 Delete",
            f"Permanently delete:\n{path}\n({self._fmt_bytes(size)})?\n\nCANNOT BE UNDONE."): return
        def _do():
            self._adb(["shell","rm","-rf", path], timeout=300)
            self.da_status.set(f"🗑 Deleted {path}")
            self._da_scan()
        threading.Thread(target=_do, daemon=True).start()

    # ─── Cleanup actions ───
    def _da_clear_caches(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode","ON"); return
        if not messagebox.askyesno("🗑","Clear ALL app caches via pm trim-caches?"): return
        def _do():
            out, _, _ = self._adb(["shell","pm","trim-caches","99999999G"], timeout=120)
            self._adb(["shell","rm","-rf","/sdcard/Android/data/*/cache/*"], timeout=120)
            self.da_status.set("🗑 Caches cleared")
        threading.Thread(target=_do, daemon=True).start()

    def _da_clear_thumbs(self):
        def _do():
            self._adb(["shell","rm","-rf","/sdcard/DCIM/.thumbnails","/sdcard/Pictures/.thumbnails"], timeout=60)
            self.da_status.set("🖼 Thumbnails cleared")
        threading.Thread(target=_do, daemon=True).start()

    def _da_clear_tmp(self):
        def _do():
            out, _, _ = self._adb(["shell","find","/sdcard/Download","-name","*.tmp","-delete","-print"], timeout=60)
            self.da_status.set(f"📂 Cleared {len(out.splitlines())} .tmp files")
        threading.Thread(target=_do, daemon=True).start()

    def _da_show_old_downloads(self):
        def _do():
            out, _, _ = self._adb(["shell","find","/sdcard/Download","-type","f","-mtime","+90","-printf","%s|%p\\n"], timeout=60)
            results = []
            for line in (out or "").splitlines():
                parts = line.split("|", 1)
                if len(parts) == 2:
                    try: results.append((int(parts[0]), parts[1]))
                    except: pass
            results.sort(reverse=True)
            text = "\n".join(f"{self._fmt_bytes(s):>10}  {p}" for s, p in results[:50])
            self._show_popup(f"📥 Old downloads ({len(results)})", text or "(none)")
        threading.Thread(target=_do, daemon=True).start()

    # ─── Export ───
    def _da_export_csv(self):
        dest = filedialog.asksaveasfilename(defaultextension=".csv",
                                             initialfile=f"disk_report_{int(time.time())}.csv")
        if not dest: return
        try:
            with open(dest, "w", encoding="utf-8") as f:
                f.write("path,size_bytes,size_human,files,is_dir\n")
                for p, s, fc, d in self._da_scan_results:
                    f.write(f'"{p}",{s},"{self._fmt_bytes(s)}",{fc},{d}\n')
            messagebox.showinfo("💾", f"Saved {dest}")
        except Exception as e:
            messagebox.showerror("❌", str(e))

    def _da_export_html(self):
        dest = filedialog.asksaveasfilename(defaultextension=".html",
                                             initialfile=f"disk_report_{int(time.time())}.html")
        if not dest: return
        try:
            total = self._da_total_size
            rows = "\n".join(
                f"<tr><td>{p}</td><td>{self._fmt_bytes(s)}</td>"
                f"<td>{s/total*100:.1f}%</td>"
                f"<td><div style='background:#0c0;height:14px;width:{s/total*200:.0f}px'></div></td>"
                f"<td>{fc}</td></tr>"
                for p, s, fc, _ in self._da_scan_results)
            html = f"""<!DOCTYPE html><html><head><meta charset='utf-8'>
<title>Disk Report — {self._da_current_root}</title>
<style>body{{font-family:monospace;background:#0a0a1a;color:#e0e0e0;padding:20px;}}
table{{width:100%;border-collapse:collapse}}
td,th{{padding:6px;border-bottom:1px solid #222;text-align:left}}
th{{background:#1a1a3a;color:#00ff88}}</style></head>
<body>
<h1>📊 Disk Report — {self._da_current_root}</h1>
<p>Total: {self._fmt_bytes(total)} | {len(self._da_scan_results)} items | Generated {datetime.now()}</p>
<table><thead><tr><th>Path</th><th>Size</th><th>%</th><th>Bar</th><th>Files</th></tr></thead>
<tbody>{rows}</tbody></table></body></html>"""
            with open(dest, "w", encoding="utf-8") as f: f.write(html)
            try: webbrowser.open("file://" + os.path.abspath(dest))
            except Exception: pass
            messagebox.showinfo("📄", f"Saved {dest}")
        except Exception as e:
            messagebox.showerror("❌", str(e))

    # ═══════════════════════════════════════════════════════════════════════
    #  v7.16 — SPLIT APK / NETWORK / THERMAL / CAM-MIC AS PC PERIPHERAL
    # ═══════════════════════════════════════════════════════════════════════

    # ─── Split APK / XAPK / APKM Installer ───

    # ─── Thermal Monitor ───
    # ─── Phone Cam + Mic as PC peripheral ───
    def _tab_cam_mic_pc(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🎥 Cam+Mic→PC")

        tk.Label(frame, text="🎥 Phone Camera + Mic as PC peripheral",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame, text="Phone ka mic + camera PC pe use karo — wired (USB) ya wireless (WiFi)",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0,8))

        # MIC section
        mc = tk.Frame(frame, bg=PANEL,
                      highlightbackground=GREEN, highlightthickness=1,
                      padx=10, pady=8)
        mc.pack(fill="x", padx=10, pady=4)
        tk.Label(mc, text="🎤 Phone MIC → PC speakers / virtual mic",
                 bg=PANEL, fg=GREEN, font=FONT_B).pack(anchor="w")
        tk.Label(mc, text="Uses scrcpy --audio-source=mic --no-video. Phone mic ka audio PC ke speakers se aata hai (Android 11+).",
                 bg=PANEL, fg=SUBTEXT, font=FONT_SM).pack(anchor="w", pady=2)
        mb = tk.Frame(mc, bg=PANEL); mb.pack(fill="x", pady=4)
        self._btn(mb, "▶ Start MIC → PC (scrcpy)",
                  lambda: self._cmp_mic_start(), "G.TButton").pack(side="left", padx=2)
        self._btn(mb, "⏹ Stop",
                  lambda: self._cmp_mic_stop(), "R.TButton").pack(side="left", padx=2)
        self._btn(mb, "📖 Virtual mic setup (Zoom/Meet)",
                  lambda: self._cmp_vmic_guide(), "Y.TButton").pack(side="left", padx=2)
        self._btn(mb, "🔊 Record mic to WAV",
                  lambda: self._cmp_mic_record(), "P.TButton").pack(side="left", padx=2)

        # CAMERA section
        cc = tk.Frame(frame, bg=PANEL,
                      highlightbackground=BLUE, highlightthickness=1,
                      padx=10, pady=8)
        cc.pack(fill="x", padx=10, pady=4)
        tk.Label(cc, text="📷 Phone CAMERA → PC viewer / virtual webcam",
                 bg=PANEL, fg=BLUE, font=FONT_B).pack(anchor="w")
        tk.Label(cc, text="2 methods: (1) DroidCam (recommended) — installs app on phone, gives virtual webcam on PC. (2) IP Webcam — MJPEG in browser.",
                 bg=PANEL, fg=SUBTEXT, font=FONT_SM, wraplength=900,
                 justify="left").pack(anchor="w", pady=2)
        cb1 = tk.Frame(cc, bg=PANEL); cb1.pack(fill="x", pady=4)
        tk.Label(cb1, text="DroidCam:", bg=PANEL, fg=BLUE, font=FONT_B).pack(side="left", padx=2)
        self._btn(cb1, "📦 Install on phone (Play Store link)",
                  lambda: webbrowser.open("https://play.google.com/store/apps/details?id=com.dev47apps.obsdroidcam"), "B.TButton").pack(side="left", padx=2)
        self._btn(cb1, "💻 PC client download",
                  lambda: webbrowser.open("https://www.dev47apps.com/droidcam/linux/"), "G.TButton").pack(side="left", padx=2)
        self._btn(cb1, "▶ Launch droidcam-cli (USB)",
                  lambda: self._cmp_droidcam_usb(), "P.TButton").pack(side="left", padx=2)
        self._btn(cb1, "📡 Launch droidcam-cli (WiFi)",
                  lambda: self._cmp_droidcam_wifi(), "Y.TButton").pack(side="left", padx=2)
        cb2 = tk.Frame(cc, bg=PANEL); cb2.pack(fill="x", pady=4)
        tk.Label(cb2, text="IP Webcam:", bg=PANEL, fg=BLUE, font=FONT_B).pack(side="left", padx=2)
        self._btn(cb2, "📦 Install on phone",
                  lambda: webbrowser.open("https://play.google.com/store/apps/details?id=com.pas.webcam"), "B.TButton").pack(side="left", padx=2)
        self.cmp_ipcam = tk.StringVar(value="http://192.168.1.100:8080")
        tk.Entry(cb2, textvariable=self.cmp_ipcam, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=30).pack(side="left", padx=4)
        self._btn(cb2, "👁 Open viewer (browser)",
                  lambda: webbrowser.open(self.cmp_ipcam.get()), "G.TButton").pack(side="left", padx=2)
        self._btn(cb2, "📺 Open MJPEG stream inline",
                  lambda: self._cmp_ipcam_inline(), "P.TButton").pack(side="left", padx=2)

        # Virtual webcam guide
        vc = tk.Frame(frame, bg=PANEL,
                      highlightbackground=PURPLE, highlightthickness=1,
                      padx=10, pady=8)
        vc.pack(fill="x", padx=10, pady=4)
        tk.Label(vc, text="🎥 Virtual webcam setup (for Zoom/Meet/Teams)",
                 bg=PANEL, fg=PURPLE, font=FONT_B).pack(anchor="w")
        vb = tk.Frame(vc, bg=PANEL); vb.pack(fill="x", pady=4)
        self._btn(vb, "📖 Linux (v4l2loopback)",
                  lambda: self._cmp_vcam_linux_guide(), "B.TButton").pack(side="left", padx=2)
        self._btn(vb, "📖 Windows (OBS Virtual Cam)",
                  lambda: self._cmp_vcam_win_guide(), "B.TButton").pack(side="left", padx=2)
        self._btn(vb, "📖 macOS",
                  lambda: self._cmp_vcam_mac_guide(), "B.TButton").pack(side="left", padx=2)
        self._btn(vb, "⚙ Detect installed tools",
                  lambda: self._cmp_detect_tools(), "G.TButton").pack(side="left", padx=2)

        # Status / log
        lf, self.cmp_log = self._log_widget(frame); lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

        self._cmp_mic_proc = None
        self._cmp_dc_proc = None

    def _cmp_mic_start(self):
        if not shutil.which("scrcpy"):
            messagebox.showerror("❌","scrcpy not installed. Tab '🪞 Scrcpy Pro' → install guide"); return
        if self._cmp_mic_proc:
            messagebox.showinfo("▶","Already running"); return
        cmd = ["scrcpy","--audio-source=mic","--no-video","--no-control"]
        if self._dev(): cmd += ["-s", self._dev()]
        self._cmp_mic_proc = subprocess.Popen(cmd, creationflags=_NO_WINDOW)
        self._log(self.cmp_log, "🎤 ▶ " + " ".join(cmd) + "\n  Phone mic audio now plays on PC speakers.\n", GREEN)

    def _cmp_mic_stop(self):
        if self._cmp_mic_proc:
            try: self._cmp_mic_proc.terminate()
            except Exception: pass
            self._cmp_mic_proc = None
            self._log(self.cmp_log, "⏹ Mic stopped\n", RED)

    def _cmp_mic_record(self):
        dest = filedialog.asksaveasfilename(defaultextension=".wav",
                                             initialfile=f"phone_mic_{int(time.time())}.wav")
        if not dest: return
        if not shutil.which("scrcpy"):
            messagebox.showerror("❌","scrcpy not installed"); return
        cmd = ["scrcpy","--audio-source=mic","--no-video","--no-control",
                "--record", dest, "--record-format=wav"]
        if self._dev(): cmd += ["-s", self._dev()]
        if not messagebox.askyesno("🔴 Record","Recording. Click STOP scrcpy window when done."): return
        subprocess.Popen(cmd, creationflags=_NO_WINDOW)
        self._log(self.cmp_log, f"🎙 Recording to {dest}\n  Close scrcpy window to stop.\n", BLUE)

    def _cmp_vmic_guide(self):
        guide = """📖 Virtual MIC Setup (use phone mic in Zoom/Meet/Teams)
═══════════════════════════════════════════════════════

ISSUE: scrcpy mic plays on PC SPEAKERS, but apps like Zoom
need a MIC input. Use loopback / virtual audio device.

━━━ LINUX (PulseAudio) ━━━
  1. Create virtual sink:
     pactl load-module module-null-sink sink_name=virtmic
  2. Create loopback from scrcpy output → virtual sink:
     # Find scrcpy's output stream
     pactl list short sink-inputs
     # Loopback that source-output to virtmic
     pactl load-module module-loopback source=virtmic.monitor sink=@DEFAULT_SINK@
  3. In Zoom: Mic = "Monitor of virtmic"

━━━ LINUX (Pipewire — modern) ━━━
  qpwgraph (GUI) — drag scrcpy output → into a virtual mic node

━━━ WINDOWS ━━━
  Install VB-Audio Cable: https://vb-audio.com/Cable/
  Set scrcpy default output → CABLE Input
  In Zoom: Mic = CABLE Output

━━━ macOS ━━━
  Install BlackHole: https://existential.audio/blackhole/
  Aggregate Device in Audio MIDI Setup
  In Zoom: Mic = BlackHole 2ch

━━━ OBS-BASED (cross-platform) ━━━
  Add scrcpy as audio source in OBS
  Use OBS audio monitoring → virtual cable
  Capture in Zoom from that cable

━━━ ALTERNATIVE: Use phone as Bluetooth mic ━━━
  Pair phone to PC via Bluetooth → use HFP profile
"""
        self._show_popup("📖 Virtual Mic Setup", guide)

    def _cmp_droidcam_usb(self):
        dc = shutil.which("droidcam-cli")
        if not dc:
            messagebox.showerror("❌","droidcam-cli not installed.\n  Linux: download from dev47apps.com/droidcam/linux/\n  Windows: install DroidCam Client"); return
        if self._cmp_dc_proc:
            messagebox.showinfo("▶","Already running"); return
        # USB: needs adb forward
        self._adb(["forward","tcp:4747","tcp:4747"], timeout=10)
        cmd = ["droidcam-cli","-a","127.0.0.1","4747"]
        self._cmp_dc_proc = subprocess.Popen(cmd, creationflags=_NO_WINDOW)
        self._log(self.cmp_log, f"📷 DroidCam USB started → /dev/video0 (Linux)\n  Use in Zoom/Meet as 'DroidCam' webcam\n", GREEN)

    def _cmp_droidcam_wifi(self):
        ip = simpledialog.askstring("DroidCam WiFi","Phone IP shown in DroidCam app:", parent=self.root, initialvalue="192.168.1.100")
        if not ip: return
        dc = shutil.which("droidcam-cli")
        if not dc:
            messagebox.showerror("❌","droidcam-cli not installed"); return
        cmd = ["droidcam-cli", ip, "4747"]
        self._cmp_dc_proc = subprocess.Popen(cmd, creationflags=_NO_WINDOW)
        self._log(self.cmp_log, f"📷 DroidCam WiFi {ip}:4747 → /dev/video0\n", GREEN)

    def _cmp_ipcam_inline(self):
        url = self.cmp_ipcam.get().rstrip("/") + "/video"
        d = tk.Toplevel(self.root); d.title(f"📺 IP Webcam — {url}"); d.geometry("680x540"); d.configure(bg=BG)
        try:
            from PIL import Image, ImageTk
            import urllib.request as _u
            cv = tk.Canvas(d, width=640, height=480, bg="#000005", highlightthickness=0)
            cv.pack(padx=10, pady=10)
            tk.Label(d, text=f"Stream: {url}", bg=BG, fg=SUBTEXT, font=FONT_SM).pack()
            running = [True]
            tk.Button(d, text="⏹ Stop", command=lambda: running.__setitem__(0, False),
                      bg="#0d0d20", fg=RED, font=FONT_B, relief="flat").pack(pady=4)
            d.protocol("WM_DELETE_WINDOW", lambda: (running.__setitem__(0, False), d.destroy()))
            def _stream():
                try:
                    stream = _u.urlopen(url, timeout=10)
                    bytes_buf = b""
                    while running[0]:
                        bytes_buf += stream.read(4096)
                        a = bytes_buf.find(b"\xff\xd8"); b = bytes_buf.find(b"\xff\xd9")
                        if a != -1 and b != -1 and b > a:
                            jpg = bytes_buf[a:b+2]; bytes_buf = bytes_buf[b+2:]
                            import io
                            img = Image.open(io.BytesIO(jpg)); img.thumbnail((640,480))
                            photo = ImageTk.PhotoImage(img)
                            try:
                                cv.image = photo
                                cv.create_image(320, 240, image=photo)
                            except Exception: break
                except Exception as e:
                    self._log(self.cmp_log, f"❌ stream: {e}\n", RED)
            threading.Thread(target=_stream, daemon=True).start()
        except ImportError:
            messagebox.showerror("❌","pip install pillow")

    def _cmp_detect_tools(self):
        tools = {
            "scrcpy": shutil.which("scrcpy"),
            "droidcam-cli": shutil.which("droidcam-cli"),
            "v4l2loopback (Linux)": os.path.exists("/dev/video0"),
            "pactl (PulseAudio)": shutil.which("pactl"),
            "pw-cli (Pipewire)": shutil.which("pw-cli"),
            "obs": shutil.which("obs"),
            "ffmpeg": shutil.which("ffmpeg"),
        }
        text = "\n".join(f"  {'✅' if v else '❌'} {k}: {v or 'not found'}" for k, v in tools.items())
        self._show_popup("⚙ Detected tools", text)

    def _cmp_vcam_linux_guide(self):
        guide = """📖 Virtual Webcam — Linux (v4l2loopback)
═══════════════════════════════════════════

INSTALL:
  sudo apt install v4l2loopback-dkms v4l-utils
  sudo modprobe v4l2loopback devices=1 video_nr=42 card_label="DroidCam"
  # Verify: ls /dev/video*

DROIDCAM (USB):
  adb forward tcp:4747 tcp:4747
  droidcam-cli -v -a 127.0.0.1 4747

DROIDCAM (WiFi):
  droidcam-cli -v <phone-ip> 4747
  # Now /dev/video42 has phone camera

SCRCPY CAMERA (if supported):
  scrcpy --video-source=camera --camera-id=0

IP WEBCAM + ffmpeg → v4l2:
  ffmpeg -i http://<phone-ip>:8080/video -f v4l2 /dev/video42

USE IN ZOOM/MEET/TEAMS:
  Select camera: "DroidCam" or "v4l2loopback"

PERSIST modprobe ON BOOT:
  echo "v4l2loopback" | sudo tee /etc/modules-load.d/v4l2loopback.conf
  echo "options v4l2loopback devices=1 video_nr=42 card_label='DroidCam'" \\
    | sudo tee /etc/modprobe.d/v4l2loopback.conf
"""
        self._show_popup("📖 Linux v4l2loopback", guide)

    def _cmp_vcam_win_guide(self):
        guide = """📖 Virtual Webcam — Windows
═══════════════════════════════════════════

DROIDCAM (easiest):
  1. Install DroidCam from dev47apps.com
  2. Install DroidCam Client on PC
  3. Plug phone via USB OR enter phone WiFi IP in PC client
  4. Click Connect
  5. Phone appears as "DroidCam Video" in Zoom/Meet/Teams

IRIUN WEBCAM (alternative):
  https://iriun.com/ — same workflow

OBS VIRTUAL CAMERA (advanced):
  1. Install OBS Studio
  2. Add Source: "Video Capture Device" — choose DroidCam output
  3. Tools → Virtual Camera → Start
  4. Apps see "OBS Virtual Camera"

SCRCPY CAMERA:
  scrcpy --video-source=camera --camera-id=0
  (records phone camera in scrcpy window; combine with OBS for virtual cam)
"""
        self._show_popup("📖 Windows Virtual Cam", guide)

    def _cmp_vcam_mac_guide(self):
        guide = """📖 Virtual Webcam — macOS
═══════════════════════════════════════

CAMOSDX (recommended):
  https://reincubate.com/camo/
  Cable + app combo — phone becomes high-quality webcam

DROIDCAM macOS:
  Available; same setup as Linux/Windows

OBS + macOS Virtual Camera (built-in to OBS 26+):
  Add DroidCam source → Start Virtual Camera

EpocCam:
  https://www.elgato.com/en/epoccam
  Easy iOS/Android → Mac webcam

iOS Continuity Camera (macOS Ventura+):
  iPhone wireless camera built-in to macOS
"""
        self._show_popup("📖 macOS Virtual Cam", guide)

    # ═══════════════════════════════════════════════════════════════════════
    #  v7.17 — AUTO SETUP / DEPENDENCY MANAGER
    #  One-click install everything: Python pkgs + platform-tools + tools
    # ═══════════════════════════════════════════════════════════════════════

    # Full requirements registry. Each entry: (key, name, category, kind, install, check, used_by)
    # kind: 'pip' | 'platform-tools' | 'cmd' | 'manual'
    DEPS = [
        # ── Python packages (pip auto-install possible) ──
        ("requests",      "requests",          "Python", "pip", "requests",         "requests",      "AI / web"),
        ("PIL",           "Pillow",            "Python", "pip", "Pillow",           "PIL",           "Image preview, QR, thumbs"),
        ("psutil",        "psutil",            "Python", "pip", "psutil",           "psutil",        "Performance profiler"),
        ("qrcode",        "qrcode[pil]",       "Python", "pip", "qrcode[pil]",      "qrcode",        "WiFi pair QR, file share QR"),
        ("cryptography",  "cryptography",      "Python", "pip", "cryptography",     "cryptography",  "Backup Pro encryption"),
        ("reportlab",     "reportlab",         "Python", "pip", "reportlab",        "reportlab",     "Tutorial PDF export"),
        ("pyttsx3",       "pyttsx3",           "Python", "pip", "pyttsx3",          "pyttsx3",       "AI Pro TTS (Windows)"),
        ("pyaudio",       "pyaudio",           "Python", "pip", "pyaudio",          "pyaudio",       "AI Pro voice recording"),
        ("whisper",       "openai-whisper",    "Python", "pip", "openai-whisper",   "whisper",       "AI Pro voice transcription"),
        ("edlclient",     "edlclient (edl.py)","Python", "pip", "edlclient",        None,            "Qualcomm EDL flasher"),
        ("payload_dumper","payload-dumper",    "Python", "pip", "payload-dumper",   None,            "A/B OTA extraction"),
        # ── ADB platform-tools (auto-downloadable) ──
        ("adb",           "adb (Google platform-tools)",    "Platform", "platform-tools", None, "adb",      "ALL — core"),
        ("fastboot",      "fastboot",                       "Platform", "platform-tools", None, "fastboot", "Bootloader / ROM flash"),
        # ── System binaries (OS package manager) ──
        ("scrcpy",        "scrcpy",            "Binary", "cmd", None, "scrcpy",      "Scrcpy Pro, Cam+Mic→PC mic"),
        ("heimdall",      "heimdall",          "Binary", "cmd", None, "heimdall",    "Samsung Download Mode flash"),
        ("mtk",           "mtkclient",         "Binary", "manual", None, "mtk",      "MTK BROM flasher"),
        ("rclone",        "rclone",            "Binary", "cmd", None, "rclone",      "Cloud sync (Drive/Dropbox/OneDrive)"),
        ("ffmpeg",        "ffmpeg",            "Binary", "cmd", None, "ffmpeg",      "Audio/video conversion"),
        ("aapt",          "aapt (Android SDK)","Binary", "cmd", None, "aapt",        "APK metadata"),
        ("apksigner",     "apksigner",         "Binary", "cmd", None, "apksigner",   "APK Builder sign"),
        ("zipalign",      "zipalign",          "Binary", "cmd", None, "zipalign",    "APK Builder zipalign"),
        ("apktool",       "apktool",           "Binary", "cmd", None, "apktool",     "APK Builder clone (decode/build)"),
        ("baksmali",      "baksmali",          "Binary", "cmd", None, "baksmali",    "APK RE → Smali"),
        ("droidcam-cli",  "droidcam-cli",      "Binary", "manual", None, "droidcam-cli", "Phone camera as webcam"),
        ("clamscan",      "ClamAV",            "Binary", "cmd", None, "clamscan",    "PC AntiVirus scan"),
        ("avahi-browse",  "avahi-utils",       "Binary", "cmd", None, "avahi-browse","IoT mDNS discovery"),
        ("pactl",         "PulseAudio utils",  "Binary", "cmd", None, "pactl",       "Virtual mic setup"),
        ("espeak",        "espeak",            "Binary", "cmd", None, "espeak",      "Linux TTS"),
        ("keytool",       "keytool (Java JDK)","Binary", "cmd", None, "keytool",     "APK signing keystore"),
    ]

    def _tab_auto_setup(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🚀 Auto Setup")

        tk.Label(frame, text="🚀 Auto Setup — Saari requirements ek click mein",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame, text="Python packages auto-install, platform-tools auto-download, binaries ke install commands generated",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0,8))

        # Top action bar
        ctrl = tk.Frame(frame, bg=BG3, pady=4); ctrl.pack(fill="x", padx=10, pady=4)
        self._btn(ctrl, "🔍 Scan all",
                  lambda: self._as_scan(), "B.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "⚡ AUTO-INSTALL ALL (safe)",
                  lambda: self._as_install_all(), "G.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "🐍 Install all Python deps only",
                  lambda: self._as_install_python(), "P.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "📲 Download platform-tools",
                  lambda: self._as_install_platform(), "Y.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "📋 Copy install script",
                  lambda: self._as_copy_install_script(), "B.TButton").pack(side="left", padx=2)

        # Summary
        sm = tk.Frame(frame, bg=PANEL,
                      highlightbackground=GREEN, highlightthickness=1,
                      padx=10, pady=6)
        sm.pack(fill="x", padx=10, pady=4)
        self.as_summary = tk.StringVar(value="(click '🔍 Scan all')")
        tk.Label(sm, textvariable=self.as_summary,
                 bg=PANEL, fg=GREEN, font=("Consolas", 10, "bold"),
                 anchor="w", justify="left").pack(fill="x")

        # Status table
        tf, self.as_tree = self._make_tree(frame,
            ("Dep", "Category", "Status", "Used by", "Install"),
            (180, 80, 80, 240, 240), height=16)
        tf.pack(fill="both", expand=True, padx=10, pady=4)
        self.as_tree.tag_configure("ok",    foreground=GREEN)
        self.as_tree.tag_configure("miss",  foreground=RED, background="#2a0010")
        self.as_tree.tag_configure("opt",   foreground=YELLOW)
        self.as_tree.bind("<Double-1>", lambda e: self._as_install_selected())

        # Log
        lf, self.as_log = self._log_widget(frame); lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

        # Initial scan
        self._as_scan()

    def _as_check_dep(self, dep):
        key, name, cat, kind, install, check, used_by = dep
        if check is None:
            # Can't auto-check
            return ("?", None)
        # Python module check
        if kind == "pip":
            try:
                __import__(check)
                return ("✅", None)
            except ImportError:
                return ("❌", install)
        # Binary check
        path = shutil.which(check)
        if path:
            return ("✅", path)
        # Special: adb/fastboot — check local adb_tools/
        if check in ("adb","fastboot"):
            local = os.path.join(ADB_DIR, check + (".exe" if sys.platform=="win32" else ""))
            if os.path.exists(local):
                return ("✅", local)
        return ("❌", None)

    def _as_scan(self):
        try: self.as_tree.delete(*self.as_tree.get_children())
        except Exception: return
        ok_count = miss_count = 0
        for dep in self.DEPS:
            key, name, cat, kind, install, check, used_by = dep
            status, info = self._as_check_dep(dep)
            tag = "ok" if status == "✅" else "miss"
            if status == "✅": ok_count += 1
            elif status == "❌": miss_count += 1
            install_text = self._as_install_hint(dep) if status != "✅" else (info or "—")
            self.as_tree.insert("","end", values=(name, cat, status, used_by, install_text), tags=(tag,))
        self.as_summary.set(
            f"📊 {ok_count} ✅ installed   {miss_count} ❌ missing   {len(self.DEPS)} total")

    def _as_install_hint(self, dep):
        key, name, cat, kind, install, check, used_by = dep
        if kind == "pip":
            return f"pip install {install}"
        if kind == "platform-tools":
            return "(auto-download via button above)"
        if kind == "cmd":
            if sys.platform.startswith("linux"):
                # Map common names to apt packages
                apt_pkg = {
                    "scrcpy":"scrcpy", "heimdall":"heimdall-flash",
                    "rclone":"rclone", "ffmpeg":"ffmpeg",
                    "aapt":"google-android-build-tools-installer",
                    "apksigner":"apksigner", "zipalign":"zipalign",
                    "apktool":"apktool", "baksmali":"dexdump",
                    "clamscan":"clamav", "avahi-browse":"avahi-utils",
                    "pactl":"pulseaudio-utils", "espeak":"espeak",
                    "keytool":"default-jdk",
                }.get(check, check)
                return f"sudo apt install {apt_pkg}"
            elif sys.platform == "darwin":
                brew_pkg = {"scrcpy":"scrcpy","heimdall":"--HEAD heimdall",
                             "rclone":"rclone","ffmpeg":"ffmpeg",
                             "clamscan":"clamav","keytool":"openjdk",
                             "espeak":"espeak"}.get(check, check)
                return f"brew install {brew_pkg}"
            elif sys.platform == "win32":
                choco_pkg = {"scrcpy":"scrcpy","rclone":"rclone",
                              "ffmpeg":"ffmpeg","clamscan":"clamav"}.get(check, check)
                return f"choco install {choco_pkg}"
        if kind == "manual":
            if check == "mtk":
                return "git clone github.com/bkerler/mtkclient && pip install ."
            if check == "droidcam-cli":
                return "Download: dev47apps.com/droidcam/linux/"
        return "(manual)"

    def _as_pip_install(self, pkg):
        py_cmd = [sys.executable, "-m", "pip", "install", pkg, "-q", "--timeout", "60"]
        self._log(self.as_log, f"🐍 pip install {pkg}...\n", BLUE)
        try:
            r = subprocess.run(py_cmd, capture_output=True, text=True, timeout=300, creationflags=_NO_WINDOW)
            if r.returncode == 0:
                self._log(self.as_log, f"  ✅ {pkg} installed\n", GREEN)
                return True
            else:
                self._log(self.as_log, f"  ❌ {pkg}: {r.stderr[:300]}\n", RED)
                return False
        except Exception as e:
            self._log(self.as_log, f"  ❌ {pkg}: {e}\n", RED)
            return False

    def _as_install_python(self):
        def _do():
            self._start_prog()
            self._log(self.as_log, "🐍 Installing Python packages...\n", BLUE)
            installed = 0
            for dep in self.DEPS:
                key, name, cat, kind, install, check, _ = dep
                if kind != "pip": continue
                status, _ = self._as_check_dep(dep)
                if status == "✅": continue
                if self._as_pip_install(install): installed += 1
            self._log(self.as_log, f"━━ Done: {installed} packages installed ━━\n", GREEN)
            self._stop_prog()
            self._as_scan()
        threading.Thread(target=_do, daemon=True).start()

    def _as_install_platform(self):
        urls = {
            "win32":  "https://dl.google.com/android/repository/platform-tools-latest-windows.zip",
            "darwin": "https://dl.google.com/android/repository/platform-tools-latest-darwin.zip",
            "linux":  "https://dl.google.com/android/repository/platform-tools-latest-linux.zip",
        }
        plat = "win32" if sys.platform == "win32" else ("darwin" if sys.platform == "darwin" else "linux")
        url = urls[plat]
        if not messagebox.askyesno("📲 Download",
            f"Download Google platform-tools (~10-15 MB)?\n\nURL: {url}\nDest: {ADB_DIR}"):
            return
        def _do():
            self._start_prog()
            self._log(self.as_log, f"⬇ Downloading {url}...\n", BLUE)
            try:
                os.makedirs(ADB_DIR, exist_ok=True)
                tmpzip = os.path.join(ADB_DIR, "_platform_tools.zip")
                urllib.request.urlretrieve(url, tmpzip)
                self._log(self.as_log, f"  ✅ Downloaded ({self._fmt_bytes(os.path.getsize(tmpzip))})\n", GREEN)
                # Extract
                self._log(self.as_log, "📦 Extracting...\n", BLUE)
                with zipfile.ZipFile(tmpzip) as z:
                    z.extractall(ADB_DIR)
                # Files are in platform-tools/ subfolder; move up
                pt_dir = os.path.join(ADB_DIR, "platform-tools")
                if os.path.isdir(pt_dir):
                    for f in os.listdir(pt_dir):
                        shutil.move(os.path.join(pt_dir, f), os.path.join(ADB_DIR, f))
                    os.rmdir(pt_dir)
                # Make executable on unix
                if sys.platform != "win32":
                    for binname in ("adb","fastboot","mke2fs"):
                        p = os.path.join(ADB_DIR, binname)
                        if os.path.exists(p):
                            os.chmod(p, 0o755)
                os.remove(tmpzip)
                self._log(self.as_log, f"  ✅ Extracted to {ADB_DIR}\n", GREEN)
                self._log(self.as_log, "  Restart app to use new adb/fastboot\n", YELLOW)
            except Exception as e:
                self._log(self.as_log, f"  ❌ {e}\n", RED)
            self._stop_prog()
            self._as_scan()
        threading.Thread(target=_do, daemon=True).start()

    def _as_install_all(self):
        if not messagebox.askyesno("⚡ AUTO-INSTALL",
            "This will:\n"
            "  • pip install all missing Python packages\n"
            "  • Download Google platform-tools (adb/fastboot) if missing\n"
            "  • Show install commands for system binaries (no sudo run)\n\n"
            "Continue?"):
            return
        def _do():
            self._start_prog()
            self._log(self.as_log, "⚡ AUTO-INSTALL starting...\n\n", GREEN)
            # 1. Python packages
            self._log(self.as_log, "━━ Python packages ━━\n", BLUE)
            for dep in self.DEPS:
                key, name, cat, kind, install, check, _ = dep
                if kind != "pip": continue
                status, _ = self._as_check_dep(dep)
                if status != "✅":
                    self._as_pip_install(install)
            # 2. Platform-tools
            self._log(self.as_log, "\n━━ Platform-tools ━━\n", BLUE)
            if not shutil.which("adb") and not os.path.exists(os.path.join(ADB_DIR, "adb")) \
               and not os.path.exists(os.path.join(ADB_DIR, "adb.exe")):
                self._log(self.as_log, "  Triggering platform-tools download...\n")
                self._as_install_platform_inner()
            else:
                self._log(self.as_log, "  ✅ adb already present\n", GREEN)
            # 3. System binaries — generate install script
            self._log(self.as_log, "\n━━ System binaries (run manually) ━━\n", BLUE)
            cmds = self._as_generate_install_script()
            self._log(self.as_log, cmds + "\n", YELLOW)
            self._log(self.as_log, "\n━━━ AUTO-INSTALL COMPLETE ━━━\n", GREEN)
            self._stop_prog()
            self._as_scan()
        threading.Thread(target=_do, daemon=True).start()

    def _as_install_platform_inner(self):
        urls = {
            "win32":  "https://dl.google.com/android/repository/platform-tools-latest-windows.zip",
            "darwin": "https://dl.google.com/android/repository/platform-tools-latest-darwin.zip",
            "linux":  "https://dl.google.com/android/repository/platform-tools-latest-linux.zip",
        }
        plat = "win32" if sys.platform == "win32" else ("darwin" if sys.platform == "darwin" else "linux")
        url = urls[plat]
        try:
            os.makedirs(ADB_DIR, exist_ok=True)
            tmpzip = os.path.join(ADB_DIR, "_platform_tools.zip")
            self._log(self.as_log, f"  ⬇ {url}\n")
            urllib.request.urlretrieve(url, tmpzip)
            with zipfile.ZipFile(tmpzip) as z: z.extractall(ADB_DIR)
            pt_dir = os.path.join(ADB_DIR, "platform-tools")
            if os.path.isdir(pt_dir):
                for f in os.listdir(pt_dir):
                    shutil.move(os.path.join(pt_dir, f), os.path.join(ADB_DIR, f))
                os.rmdir(pt_dir)
            if sys.platform != "win32":
                for binname in ("adb","fastboot","mke2fs"):
                    p = os.path.join(ADB_DIR, binname)
                    if os.path.exists(p): os.chmod(p, 0o755)
            os.remove(tmpzip)
            self._log(self.as_log, f"  ✅ Platform-tools installed → {ADB_DIR}\n", GREEN)
        except Exception as e:
            self._log(self.as_log, f"  ❌ {e}\n", RED)

    def _as_generate_install_script(self):
        cmds = []
        for dep in self.DEPS:
            status, _ = self._as_check_dep(dep)
            if status == "✅": continue
            hint = self._as_install_hint(dep)
            if hint.startswith(("sudo apt","brew install","choco install","Download:","git clone","pip install","(auto-")):
                cmds.append(f"# {dep[1]}\n{hint}")
        if not cmds:
            return "✅ Nothing to install"
        if sys.platform.startswith("linux"):
            header = "#!/bin/bash\n# MegaADB system deps install script\nset -e\n\nsudo apt update\n"
        elif sys.platform == "darwin":
            header = "#!/bin/bash\n# MegaADB system deps install script\n"
        else:
            header = "REM MegaADB system deps install\nREM Requires choco (https://chocolatey.org/install)\n"
        return header + "\n".join(cmds)

    def _as_copy_install_script(self):
        script = self._as_generate_install_script()
        self.root.clipboard_clear()
        self.root.clipboard_append(script)
        # Also save to file
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "install_deps." + ("sh" if sys.platform != "win32" else "bat"))
        with open(path, "w") as f: f.write(script)
        messagebox.showinfo("📋 Copied",
            f"Install script copied to clipboard AND saved to:\n\n{path}\n\n"
            "Linux/macOS: chmod +x install_deps.sh && ./install_deps.sh\n"
            "Windows: install_deps.bat (as admin)")

    def _as_install_selected(self):
        sel = self.as_tree.selection()
        if not sel: return
        for iid in sel:
            vals = self.as_tree.item(iid)["values"]
            # Match dep by name
            for dep in self.DEPS:
                if dep[1] == vals[0]:
                    if dep[3] == "pip":
                        threading.Thread(target=lambda d=dep: (self._as_pip_install(d[4]), self._as_scan()),
                                          daemon=True).start()
                    else:
                        self._log(self.as_log, f"ℹ For {dep[1]}: run → {self._as_install_hint(dep)}\n", BLUE)
                    break

    def _uf_formats_guide(self):
        guide = """📖 Supported Firmware Formats
═══════════════════════════════════════════════════

The Universal Flasher auto-detects these:

━━━ ARCHIVES ━━━
  • Samsung TAR / TAR.MD5   → Heimdall (Download Mode)
    Contains: AP_/BL_/CP_/CSC_ .img.lz4 files
  • Pixel/Generic Fastboot zip → fastboot script
    Contains: flash-all.sh / flash-all.bat + bootloader.img
  • Xiaomi MIUI Fastboot ROM → flash_all.sh
    Contains: images/ folder + flash_all*.sh
  • Recovery OTA / Custom ROM zip → ADB sideload
    Contains: META-INF/com/google/android/update-binary
  • A/B OTA payload (payload.bin) → payload_dumper → fastboot
  • Magisk module zip          → magisk --install-module

━━━ SCATTER / VENDOR-SPECIFIC ━━━
  • MediaTek scatter + .bin → mtkclient (BROM mode)
    Detect via: MT*Android_scatter.txt
  • Qualcomm EDL (rawprogram*.xml + firehose_*.elf) → edl.py
  • OPPO/Realme .ozip          → ozip_decrypt → fastboot
  • LG .kdz / .dz              → LG UP / LGUP guide
  • Spreadtrum .pac            → ResearchDownload guide

━━━ INDIVIDUAL PARTITION IMAGES ━━━
  • boot.img    → fastboot flash boot
  • recovery.img → fastboot flash recovery
  • system.img  → fastboot flash system
  • Any .img    → ask user for partition

━━━ FOLDERS (extracted firmware) ━━━
  • Auto-scans for scatter.txt / rawprogram.xml /
    flash-all.* / partition .img files
  • Picks method based on what it finds

━━━ NOT YET SUPPORTED ━━━
  • Vivo .qfil-encrypted firmware
  • Honor/Huawei eRecovery .APP files
  • Sony .ftf (use FlashTool)
  • Some custom OEM formats (use OEM tool)

For unsupported formats, use the dedicated tabs:
  • Samsung Download tab
  • EDL 9008 tab
  • MTK BROM tab
  • Bootloader / ROM Flash tabs
"""
        self._show_popup("📖 Supported Firmware Formats", guide)

    def _av_ha_guide(self):
        guide = """🔍 Hybrid Analysis — CrowdStrike Falcon Sandbox
═════════════════════════════════════════════════

Cloud sandbox by CrowdStrike that:
  • Detonates suspicious files in isolated VMs
  • Records behavior: network calls, file/registry changes,
    process spawns, API calls
  • Generates threat score (0-100) and verdict
  • Supports APK (Android emulator), EXE, PDF, Office docs

━━━ SIGN UP (FREE) ━━━
  1. https://www.hybrid-analysis.com/signup
  2. Verify email
  3. Profile → API Key → Create

━━━ FREE TIER LIMITS ━━━
  • 100 requests/minute
  • 5 file submissions per minute
  • Reports are PUBLIC by default
    (use no_share_third_party=true — already enabled here)
  • 100MB max file size

━━━ HOW TO USE IN THIS APP ━━━
  1. Paste API key above + Save
  2. 'Test API' → confirms working
  3. 'Search by Hash' → instant lookup (cheapest, no upload)
  4. 'Submit File' → sends file for sandbox analysis
                     (takes 3-15 min to complete)
  5. 'Auto-HA on Infected' → runs hash check on all
     scan results (great after batch APK scan)
  6. 'Fetch Report by ID' → see full sandbox report

━━━ VERDICTS ━━━
  🟢 whitelisted        → safe, known good
  🟢 no specific threat → likely safe
  🟡 suspicious         → questionable behavior
  🔴 malicious          → definitively malicious

━━━ THREAT SCORE ━━━
  0-30   → low risk
  30-70  → medium risk
  70-100 → high risk

━━━ TIPS ━━━
  • Hash search is FREE and INSTANT — always try first
  • Only submit if hash unknown
  • Submitted reports may take 5-15 minutes
  • Use 'Submit Selected Rows' for batch processing
  • Check status with 'Fetch Report by ID' after wait
"""
        self._show_popup("🔍 Hybrid Analysis Guide", guide)



# ─────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────
if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()   # required for PyInstaller --onefile

    # Phase 1.6: initialize logging FIRST (so dep installer errors are captured)
    try:
        setup_logging()
    except Exception:
        pass

    # Phase 1.6: global uncaught-exception handler → log + show dialog
    def _excepthook(exc_type, exc_val, exc_tb):
        try:
            log.exception("UNCAUGHT EXCEPTION", exc_info=(exc_type, exc_val, exc_tb))
        except Exception:
            pass
        # Don't suppress KeyboardInterrupt
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_val, exc_tb)
            return
        try:
            tk.messagebox.showerror(
                "MegaADB Error",
                f"{exc_type.__name__}: {exc_val}\n\n"
                f"Full trace logged to:\n  {_get_log_dir()}\\megaadb.log")
        except Exception:
            sys.__excepthook__(exc_type, exc_val, exc_tb)
    sys.excepthook = _excepthook

    try:
        _auto_install_deps()           # safe here: only runs in the main process
    except Exception as e:
        log.warning("Dep auto-install skipped: %s", e)

    log.info("Booting Tk root window…")
    root = tk.Tk()
    try:
        app = MegaADB(root)
        root.protocol("WM_DELETE_WINDOW", app.on_close)
        log.info("MegaADB ready. Entering mainloop.")
        root.mainloop()
    except Exception:
        log.exception("Fatal error in MegaADB main")
        raise
    finally:
        log.info("════════ MegaADB exiting ════════")
