"""Repair Shop tab — FRP / Pattern / IMEI / Knox / brand bypass guides + jobs/invoice tracker.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import threading
import webbrowser
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW, FASTBOOT_PATH,
    BG, BG3, PANEL, BLUE, GREEN, ORANGE, RED, SUBTEXT, TEXT, YELLOW,
    FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class RepairShopTabMixin(TabMixinBase):
    """Adds the '🛠 Repair Shop' tab to MegaADB."""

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
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.READ_PHONE_STATE"], timeout=8)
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
        chars = []
        for line in raw.splitlines():
            for m in re.finditer(r"'(.{0,4})'", line):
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
                                   text=True, timeout=60, creationflags=NO_WINDOW)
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
        return os.path.join(_project_root(), "repair_jobs.txt")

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
                except Exception: pass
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
