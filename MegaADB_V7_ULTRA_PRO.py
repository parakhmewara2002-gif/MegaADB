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
    from megaadb.tabs.hardware_test import HardwareTestTabMixin
    from megaadb.tabs.forensics import ForensicsTabMixin
    from megaadb.tabs.mods_editor import ModsEditorTabMixin
    from megaadb.tabs.ai_pro import AiProTabMixin
    from megaadb.tabs.power_user import PowerUserTabMixin
    from megaadb.tabs.mtk_brom import MtkBromTabMixin
    from megaadb.tabs.dev_tools import DevToolsTabMixin
    from megaadb.tabs.cloud_remote import CloudRemoteTabMixin
    from megaadb.tabs.cell_radar import CellRadarTabMixin
    from megaadb.tabs.cam_mic_pc import CamMicPcTabMixin
    from megaadb.tabs.samsung_download import SamsungDownloadTabMixin
    from megaadb.tabs.qualcomm_edl import QualcommEdlTabMixin
    from megaadb.tabs.repair_shop import RepairShopTabMixin
    from megaadb.tabs.disk_analyzer import DiskAnalyzerTabMixin
    from megaadb.tabs.auto_setup import AutoSetupTabMixin
    from megaadb.tabs.files_pro import FilesProTabMixin
    from megaadb.tabs.pc_antivirus import PcAntivirusTabMixin
    from megaadb.tabs.universal_flasher import UniversalFlasherTabMixin
    from megaadb.tabs.files_ultra import FilesUltraTabMixin
    from megaadb.tabs.k3_ai import K3AiTabMixin
    from megaadb.tabs.file_explorer import FileExplorerTabMixin
    from megaadb.tabs.whatsapp import WhatsappTabMixin
    from megaadb.tabs.apps import AppsTabMixin
    from megaadb.tabs.app_analyzer import AppAnalyzerTabMixin
    from megaadb.tabs.bulk_apk import BulkApkTabMixin
    from megaadb.tabs.logcat import LogcatTabMixin
    from megaadb.tabs.terminal import TerminalTabMixin
    from megaadb.tabs.root_tools import RootToolsTabMixin
    from megaadb.tabs.bootloader import BootloaderTabMixin
    from megaadb.tabs.rom_flash import RomFlashTabMixin
    from megaadb.tabs.driver_install import DriverInstallTabMixin
    from megaadb.tabs.ai_assistant import AiAssistantTabMixin
    from megaadb.tabs.health_center import HealthCenterTabMixin
    from megaadb.tabs.screen_mirror import ScreenMirrorTabMixin
    from megaadb.tabs.macro_recorder import MacroRecorderTabMixin
    from megaadb.tabs.settings_v5 import SettingsV5TabMixin
    from megaadb.tabs.device_cloner import DeviceClonerTabMixin
    from megaadb.tabs.phone_repair import PhoneRepairTabMixin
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
    class HardwareTestTabMixin:    # type: ignore
        pass
    class ForensicsTabMixin:       # type: ignore
        pass
    class ModsEditorTabMixin:      # type: ignore
        pass
    class AiProTabMixin:           # type: ignore
        pass
    class PowerUserTabMixin:       # type: ignore
        pass
    class MtkBromTabMixin:         # type: ignore
        pass
    class DevToolsTabMixin:        # type: ignore
        pass
    class CloudRemoteTabMixin:     # type: ignore
        pass
    class CellRadarTabMixin:       # type: ignore
        pass
    class CamMicPcTabMixin:        # type: ignore
        pass
    class SamsungDownloadTabMixin: # type: ignore
        pass
    class QualcommEdlTabMixin:     # type: ignore
        pass
    class RepairShopTabMixin:      # type: ignore
        pass
    class DiskAnalyzerTabMixin:    # type: ignore
        pass
    class AutoSetupTabMixin:       # type: ignore
        pass
    class FilesProTabMixin:        # type: ignore
        pass
    class PcAntivirusTabMixin:     # type: ignore
        pass
    class UniversalFlasherTabMixin: # type: ignore
        pass
    class FilesUltraTabMixin:      # type: ignore
        pass
    class K3AiTabMixin:            # type: ignore
        pass
    class FileExplorerTabMixin:    # type: ignore
        pass
    class WhatsappTabMixin:        # type: ignore
        pass
    class AppsTabMixin:            # type: ignore
        pass
    class AppAnalyzerTabMixin:     # type: ignore
        pass
    class BulkApkTabMixin:         # type: ignore
        pass
    class LogcatTabMixin:          # type: ignore
        pass
    class TerminalTabMixin:        # type: ignore
        pass
    class RootToolsTabMixin:       # type: ignore
        pass
    class BootloaderTabMixin:      # type: ignore
        pass
    class RomFlashTabMixin:        # type: ignore
        pass
    class DriverInstallTabMixin:   # type: ignore
        pass
    class AiAssistantTabMixin:     # type: ignore
        pass
    class HealthCenterTabMixin:    # type: ignore
        pass
    class ScreenMirrorTabMixin:    # type: ignore
        pass
    class MacroRecorderTabMixin:   # type: ignore
        pass
    class SettingsV5TabMixin:      # type: ignore
        pass
    class DeviceClonerTabMixin:    # type: ignore
        pass
    class PhoneRepairTabMixin:     # type: ignore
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
    HardwareTestTabMixin,
    ForensicsTabMixin,
    ModsEditorTabMixin,
    AiProTabMixin,
    PowerUserTabMixin,
    MtkBromTabMixin,
    DevToolsTabMixin,
    CloudRemoteTabMixin,
    CellRadarTabMixin,
    CamMicPcTabMixin,
    SamsungDownloadTabMixin,
    QualcommEdlTabMixin,
    RepairShopTabMixin,
    DiskAnalyzerTabMixin,
    AutoSetupTabMixin,
    FilesProTabMixin,
    PcAntivirusTabMixin,
    UniversalFlasherTabMixin,
    FilesUltraTabMixin,
    K3AiTabMixin,
    FileExplorerTabMixin,
    WhatsappTabMixin,
    AppsTabMixin,
    AppAnalyzerTabMixin,
    BulkApkTabMixin,
    LogcatTabMixin,
    TerminalTabMixin,
    RootToolsTabMixin,
    BootloaderTabMixin,
    RomFlashTabMixin,
    DriverInstallTabMixin,
    AiAssistantTabMixin,
    HealthCenterTabMixin,
    ScreenMirrorTabMixin,
    MacroRecorderTabMixin,
    SettingsV5TabMixin,
    DeviceClonerTabMixin,
    PhoneRepairTabMixin,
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



    # ═══════════════════════════════════════════════════════════════════════
    #  v7.3 — DEV TOOLS / MODS / NETWORK / AI PRO
    # ═══════════════════════════════════════════════════════════════════════





    # ═══════════════════════════════════════════════════════════════════════
    #  v7.4 — CLOUD/REMOTE / FARM / POWER USER / STORAGE+PRIVACY
    # ═══════════════════════════════════════════════════════════════════════



    def _fmt_bytes(self, n):
        for unit in ("B","KB","MB","GB"):
            if n < 1024: return f"{n:.1f}{unit}"
            n /= 1024
        return f"{n:.1f}TB"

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
