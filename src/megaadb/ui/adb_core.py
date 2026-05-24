"""Shared ADB core helpers used by every MegaADB tab mixin.

Provides:
  • `_adb` / `_shell` — run adb commands
  • `_dev` / `_require_device` — current device selector
  • `_check_adb_async` / `_check_adb_thread` — auto-download adb on startup
  • `_refresh_devices` / `_refresh_dev_thread` / `_update_dev_combo` —
    re-scan connected devices and update the header combobox
  • USB_MODE_IDS class attr + `_usb_list_raw` / `_usb_detect_special_modes` —
    detect special USB modes (Samsung Download, Qualcomm EDL, MediaTek BROM,
    Spreadtrum, LG, Huawei, Sony)
  • `_detect_adb_devices` / `_detect_fastboot_devices` /
    `_detect_recovery_sideload`
  • `_fmt_bytes` — human-readable byte size
  • `_adb_manual_browse` — let user pick a local platform-tools folder

Pulled out of main MegaADB in Phase 2C.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import threading
import urllib.request
import zipfile
from tkinter import messagebox, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW, ADB_DIR, ADB_PATH, FASTBOOT_PATH, ADB_URL,
)

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class AdbCoreMixin:
    """Mixin providing shared ADB / device helpers."""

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

    def _adb(self, args, timeout=60, device=None):
        dev = device or self._dev()
        cmd = [ADB_PATH]
        if dev:
            cmd += ["-s", dev]
        cmd += args
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                             creationflags=NO_WINDOW)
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
                                   creationflags=NO_WINDOW)
                for line in (r.stdout or "").splitlines():
                    m = re.search(r"VID_([0-9A-Fa-f]{4})&PID_([0-9A-Fa-f]{4})", line)
                    if m:
                        vid, pid = m.group(1).lower(), m.group(2).lower()
                        desc = line.split("||", 1)[1] if "||" in line else ""
                        results.append((f"{vid}:{pid}", desc.strip()))
            else:
                # Linux/macOS: lsusb
                r = subprocess.run(["lsusb"], capture_output=True, text=True, timeout=5)
                for line in (r.stdout or "").splitlines():
                    # "Bus 003 Device 015: ID 04e8:685d Samsung Electronics Co., Ltd"
                    m = re.search(r"ID\s+([0-9a-f]{4}):([0-9a-f]{4})\s*(.*)$", line)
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
                               text=True, timeout=10, creationflags=NO_WINDOW)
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
                               text=True, timeout=10, creationflags=NO_WINDOW)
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

    def _fmt_bytes(self, n):
        for unit in ("B","KB","MB","GB"):
            if n < 1024: return f"{n:.1f}{unit}"
            n /= 1024
        return f"{n:.1f}TB"
