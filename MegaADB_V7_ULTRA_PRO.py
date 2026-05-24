import tkinter as tk
from tkinter import ttk
import subprocess, threading, os, sys
import logging
import logging.handlers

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
    # Phase 2C: shared helpers — widgets, ADB core, theme, AI core, autofix, state, tools
    from megaadb.ui.widgets import UiWidgetsMixin
    from megaadb.ui.adb_core import AdbCoreMixin
    from megaadb.ui.theme import ThemeMixin
    from megaadb.ui.tools import UtilToolsMixin
    from megaadb.ui.icons import IconsMixin, TAB_CATEGORY
    from megaadb.ui.sidebar import SidebarNotebook
    from megaadb.ai.core import AiCoreMixin
    from megaadb.autofix import AutofixMixin
    from megaadb.state import StateMixin
    # Phase 2B: tab mixins (91 extracted)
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
    class UiWidgetsMixin:          # type: ignore
        pass
    class AdbCoreMixin:            # type: ignore
        pass
    class AiCoreMixin:             # type: ignore
        pass
    class AutofixMixin:            # type: ignore
        pass
    class ThemeMixin:              # type: ignore
        pass
    class StateMixin:              # type: ignore
        pass
    class UtilToolsMixin:          # type: ignore
        pass
    class IconsMixin:              # type: ignore
        pass
    TAB_CATEGORY = {}              # type: ignore
    SidebarNotebook = None         # type: ignore — main file's _build_ui falls back to ttk.Notebook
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
    # Phase 2C shared helpers
    UiWidgetsMixin,
    AdbCoreMixin,
    AiCoreMixin,
    AutofixMixin,
    ThemeMixin,
    StateMixin,
    UtilToolsMixin,
    IconsMixin,
    # Phase 2B tab mixins (91 extracted)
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

        # ── Notebook — left sidebar with category groups (drop-in replacement
        # for ttk.Notebook so the 91 tab mixins keep working unchanged)
        if SidebarNotebook is not None:
            self.nb = SidebarNotebook(self.root)
        else:
            self.nb = ttk.Notebook(self.root)
        self.nb.pack(fill="both", expand=True, padx=2, pady=(4, 2))

        # Stub the old indicator Canvas — sidebar has its own selection styling.
        # _tab_indicator still needs to exist because _draw_tab_indicator references it.
        self._tab_indicator = tk.Canvas(self.root, height=1, bg="#020208",
                                         highlightthickness=0)
        # Don't pack the indicator — sidebar doesn't need an underline.
        self.nb.bind("<<NotebookTabChanged>>", self._on_tab_changed)

        # Phase 4: Critical tabs built immediately (visible on startup)
        for cat, builder in [
            ("dashboard",  self._tab_dashboard),
            ("files",      self._tab_file_explorer),
            ("apps",       self._tab_apps),
            ("diagnostics", self._tab_device_info),
            ("devtools",   self._tab_logcat),
            ("devtools",   self._tab_terminal),
            ("ai",         self._tab_ai_assistant),
            ("settings",   self._tab_settings_v5),
        ]:
            if hasattr(self.nb, "set_pending_category"):
                self.nb.set_pending_category(cat)
            builder()
            if hasattr(self.nb, "set_pending_category"):
                self.nb.set_pending_category(None)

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
    def _builder_tab_name(self, builder_fn):
        """Extract the tab category name from a `_tab_<name>` builder method."""
        name = getattr(builder_fn, "__name__", "")
        if name.startswith("_tab_"):
            return name[5:]
        if name.startswith("tab_"):
            return name[4:]
        return name.lstrip("_")

    def _apply_tab_icon(self, tab_id, builder_fn):
        """Set the category PhotoImage on `tab_id`. Safe no-op if loader missing."""
        if not hasattr(self, "_get_tab_icon"):
            return
        try:
            icon = self._get_tab_icon(self._builder_tab_name(builder_fn))
            if icon is not None:
                self.nb.tab(tab_id, image=icon, compound=tk.LEFT)
        except Exception:
            pass

    def _builder_category(self, builder_fn):
        """Resolve the sidebar category for `builder_fn` via TAB_CATEGORY."""
        name = self._builder_tab_name(builder_fn)
        return TAB_CATEGORY.get(name, "generic") if TAB_CATEGORY else "generic"

    def _add_lazy_tab(self, label, builder_fn):
        """Add a placeholder tab. Content is built on first click."""
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        if hasattr(self.nb, "set_pending_category"):
            self.nb.set_pending_category(self._builder_category(builder_fn))
        self.nb.add(frame, text=label)
        if hasattr(self.nb, "set_pending_category"):
            self.nb.set_pending_category(None)
        self._apply_tab_icon(str(frame), builder_fn)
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
                    if hasattr(self.nb, "set_pending_category"):
                        self.nb.set_pending_category(self._builder_category(builder_fn))
                    builder_fn()                    # adds real tab at end
                    if hasattr(self.nb, "set_pending_category"):
                        self.nb.set_pending_category(None)
                    tabs = self.nb.tabs()
                    new_tab = tabs[-1]              # builder just appended it
                    # Move it to original index
                    self.nb.insert(tab_index, new_tab)
                    # Builder's own nb.add() didn't know about the icon — re-apply it.
                    self._apply_tab_icon(new_tab, builder_fn)
                    self.nb.select(new_tab)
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
    #  v7.3 — DEV TOOLS / MODS / NETWORK / AI PRO
    # ═══════════════════════════════════════════════════════════════════════





    # ═══════════════════════════════════════════════════════════════════════
    #  v7.4 — CLOUD/REMOTE / FARM / POWER USER / STORAGE+PRIVACY
    # ═══════════════════════════════════════════════════════════════════════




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
