"""Forensics & Recovery tab — extract personal data, root-required dumps.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import threading
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from typing import TYPE_CHECKING

import re
import time as _time

from megaadb.config import (
    BG, BG3, BLUE, GREEN, ORANGE, RED, SUBTEXT, YELLOW,
    FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class ForensicsTabMixin(TabMixinBase):
    """Adds the '🔬 Forensics' tab to MegaADB."""

    def _tab_forensics(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔬 Forensics")

        tk.Label(frame, text="🔬 Forensics & Recovery — Data Extract / Restore",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame,
                 text="⚠ LEGAL: Use only on devices you OWN or with WRITTEN authorization.",
                 bg=BG, fg=RED, font=FONT_B).pack(pady=(0,8))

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

        lf, self.fx_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

    def _fx_grant_perms(self):
        """Silently grant common permissions needed for forensic queries."""
        for p in [
            "android.permission.READ_CONTACTS", "android.permission.READ_SMS",
            "android.permission.READ_CALL_LOG", "android.permission.READ_LOGS",
            "android.permission.DUMP",
        ]:
            self._shell(f"pm grant com.android.shell {p} 2>/dev/null")

    def _fx_format_dates(self, raw):
        """Convert epoch ms timestamps in content query output to readable dates."""
        def _fix(m):
            try:
                ts = int(m.group(1))
                if ts > 1_000_000_000_000:
                    ts //= 1000
                return "date=" + _time.strftime("%Y-%m-%d %H:%M:%S", _time.localtime(ts))
            except (ValueError, OSError):
                return m.group(0)
        out = re.sub(r'\bdate=(\d{10,13})\b', _fix, raw)
        out = re.sub(r'\btype=1\b', 'type=INCOMING', out)
        out = re.sub(r'\btype=2\b', 'type=OUTGOING', out)
        out = re.sub(r'\btype=3\b', 'type=MISSED',   out)
        out = re.sub(r'\btype=4\b', 'type=VOICEMAIL', out)
        return out

    def _fx_query(self, uri, projection=""):
        args = ["shell","content","query","--uri",uri]
        if projection:
            args += ["--projection",projection]
        out, _, _ = self._adb(args, timeout=30)
        return out

    def _fx_call_log(self):
        def _do():
            self._start_prog()
            self._fx_grant_perms()
            self._log(self.fx_log, "📞 Reading call log...\n", BLUE)
            out = self._fx_query("content://call_log/calls", "number:date:duration:type:name")
            if out and "Row:" in out:
                out = self._fx_format_dates(out)
                self._log(self.fx_log, out + "\n")
                def _save():
                    dest = filedialog.asksaveasfilename(defaultextension=".txt", initialfile="call_log.txt")
                    if dest:
                        with open(dest, "w", encoding="utf-8") as f: f.write(out)
                        self._log(self.fx_log, f"💾 Saved: {dest}\n", GREEN)
                self.root.after(0, _save)
            else:
                self._log(self.fx_log,
                    "⚠ Call log empty or permission denied.\n"
                    "Tried granting READ_CALL_LOG — if still empty, Android 10+ requires\n"
                    "the app to be set as default dialer or have root access.\n", YELLOW)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fx_sms(self):
        def _do():
            self._start_prog()
            self._fx_grant_perms()
            self._log(self.fx_log, "💬 Reading SMS inbox + sent...\n", BLUE)
            inbox = self._fx_query("content://sms/inbox", "address:date:body")
            sent  = self._fx_query("content://sms/sent",  "address:date:body")
            if inbox and "Row:" in inbox:
                inbox = self._fx_format_dates(inbox)
            else:
                inbox = "⚠ SMS inbox empty/restricted (Android 9+ needs default SMS app)"
            if sent and "Row:" in sent:
                sent = self._fx_format_dates(sent)
            else:
                sent = "⚠ SMS sent empty/restricted"
            combined = "━━━ INBOX ━━━\n" + inbox + "\n━━━ SENT ━━━\n" + sent
            self._log(self.fx_log, combined[:5000] + ("\n[truncated]\n" if len(combined)>5000 else "\n"))
            def _save():
                dest = filedialog.asksaveasfilename(defaultextension=".txt", initialfile="sms_dump.txt")
                if dest:
                    with open(dest, "w", encoding="utf-8") as f: f.write(combined)
                    self._log(self.fx_log, f"💾 Saved: {dest}\n", GREEN)
            self._stop_prog()
            self.root.after(0, _save)
        threading.Thread(target=_do, daemon=True).start()

    def _fx_contacts(self):
        def _do():
            self._start_prog()
            self._fx_grant_perms()
            self._log(self.fx_log, "👥 Reading contacts...\n", BLUE)
            out = self._fx_query("content://contacts/phones", "display_name:number")
            if not out or "Row:" not in out:
                # fallback URI
                out = self._fx_query("content://com.android.contacts/raw_contacts", "display_name")
            if out and "Row:" in out:
                self._log(self.fx_log, out + "\n")
                def _save():
                    dest = filedialog.asksaveasfilename(defaultextension=".txt", initialfile="contacts.txt")
                    if dest:
                        with open(dest, "w", encoding="utf-8") as f: f.write(out)
                        self._log(self.fx_log, f"💾 Saved: {dest}\n", GREEN)
                self.root.after(0, _save)
            else:
                self._log(self.fx_log,
                    "⚠ Contacts empty or permission denied.\n"
                    "Android 10+ restricts contact access.\n"
                    "Try: Contacts app → Export VCF → pull via Files tab.\n", YELLOW)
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
                _p = p  # capture loop variable
                def _save(local=local, _p=_p):
                    dest = filedialog.asksaveasfilename(
                        title=f"Save {os.path.basename(_p)}",
                        defaultextension=".db",
                        initialfile=os.path.basename(_p)+".db")
                    if dest:
                        self._adb(["pull", local, dest], timeout=30)
                        self._adb(["shell","rm", local], timeout=5)
                        self._log(self.fx_log, f"💾 Pulled: {dest}\n", GREEN)
                        self._log(self.fx_log, "  Open with DB Browser for SQLite to read URLs.\n", SUBTEXT)
                self.root.after(0, _save)
                break
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fx_clipboard(self):
        def _do():
            self._start_prog()
            out, err, _ = self._adb(["shell","cmd","clipboard","get-clipboard"], timeout=10)
            if "command" in err.lower() or not out.strip():
                out2, _, _ = self._adb(["shell","service","call","clipboard","2"], timeout=10)
                out = out + "\n" + out2
            self._log(self.fx_log, "📋 Clipboard:\n" + (out or "(empty/restricted)") + "\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fx_notifications(self):
        def _do():
            self._start_prog()
            self._fx_grant_perms()
            out, _, _ = self._adb(["shell","dumpsys","notification","--noredact"], timeout=20)
            if not out or len(out.strip()) < 20:
                self._log(self.fx_log,
                    "⚠ Notification log empty or restricted.\n"
                    "Tried granting DUMP+READ_LOGS — if still empty,\n"
                    "Android 10+ restricts this without system/root.\n", YELLOW)
                self._stop_prog()
                return
            self._log(self.fx_log, "🔔 Notifications (recent):\n" + out[:6000] + "\n", BLUE)
            def _save():
                dest = filedialog.asksaveasfilename(defaultextension=".txt",
                                                     initialfile="notifications.txt")
                if dest and out:
                    with open(dest, "w", encoding="utf-8") as f: f.write(out)
                    self._log(self.fx_log, f"💾 Saved: {dest}\n", GREEN)
            self._stop_prog()
            self.root.after(0, _save)
        threading.Thread(target=_do, daemon=True).start()

    def _fx_wifi_pwd(self):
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
            def _save():
                dest = filedialog.asksaveasfilename(defaultextension=".pcap",
                                                     initialfile="capture.pcap")
                if dest:
                    self._adb(["pull", "/sdcard/capture.pcap", dest], timeout=30)
                    self._log(self.fx_log, f"💾 Saved: {dest}\n  Open in Wireshark.\n", GREEN)
            self._stop_prog()
            self.root.after(0, _save)
        threading.Thread(target=_do, daemon=True).start()
