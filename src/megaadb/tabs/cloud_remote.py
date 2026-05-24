"""Cloud Remote tab — rclone uploads + Telegram bot + Discord webhooks.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import threading
import time
import tkinter as tk
import urllib.parse
import urllib.request
from tkinter import ttk, messagebox, simpledialog, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW,
    BG, ENTRY_BG, PANEL, BLUE, GREEN, PURPLE, RED, SUBTEXT, TEAL, TEXT, YELLOW,
    FONT, FONT_B, FONT_BIG, FONT_SM,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class CloudRemoteTabMixin(TabMixinBase):
    """Adds the '☁ Cloud' tab to MegaADB."""

    def _tab_cloud_remote(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="☁ Cloud")

        tk.Label(frame, text="☁ Cloud Sync + Remote Control",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame,
                 text="Upload backups to Drive/Dropbox, control ADB via Telegram bot, send Discord alerts.",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0,8))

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

        tg = tk.Frame(frame, bg=PANEL,
                      highlightbackground=TEAL, highlightthickness=1,
                      padx=10, pady=8)
        tg.pack(fill="x", padx=10, pady=4)
        tk.Label(tg, text="📲 Telegram Bot Remote Control",
                 bg=PANEL, fg=TEAL, font=FONT_B).pack(anchor="w")

        self.cr_tg_token  = tk.StringVar(value="")
        self.cr_tg_chatid = tk.StringVar(value="")
        pf = os.path.join(_project_root(), ".megaadb_prefs")
        try:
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
                                creationflags=NO_WINDOW)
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
                                     text=True, creationflags=NO_WINDOW)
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
                                     text=True, creationflags=NO_WINDOW)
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
                                 text=True, creationflags=NO_WINDOW)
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
            pf = os.path.join(_project_root(), ".megaadb_prefs")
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
                url = f"https://api.telegram.org/bot{tok}/sendMessage"
                data = urllib.parse.urlencode({"chat_id":cid,
                                       "text":"📲 MegaADB test ping from your PC!"}).encode()
                with urllib.request.urlopen(url, data=data, timeout=15) as r:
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
            offset = 0
            while getattr(self, "_tg_running", False):
                try:
                    url = f"https://api.telegram.org/bot{tok}/getUpdates?timeout=10&offset={offset}"
                    with urllib.request.urlopen(url, timeout=15) as r:
                        data = json.loads(r.read().decode())
                    for upd in data.get("result", []):
                        offset = upd["update_id"] + 1
                        msg = upd.get("message",{})
                        if str(msg.get("chat",{}).get("id")) != cid: continue
                        text = msg.get("text","").strip()
                        if not text: continue
                        self._log(self.cr_log, f"📥 TG: {text}\n", BLUE)
                        reply = self._cr_tg_handle(text)
                        send_url = f"https://api.telegram.org/bot{tok}/sendMessage"
                        d2 = urllib.parse.urlencode({"chat_id":cid,
                                             "text":reply[:4000]}).encode()
                        urllib.request.urlopen(send_url, data=d2, timeout=15)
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
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.BATTERY_STATS"], timeout=8)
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
                req = urllib.request.Request(url, data=json.dumps({"content":msg}).encode(),
                                  headers={"Content-Type":"application/json"})
                with urllib.request.urlopen(req, timeout=15) as r:
                    self._log(self.cr_log, f"✅ Discord {r.status}\n", GREEN)
            except Exception as e:
                self._log(self.cr_log, f"❌ {e}\n", RED)
        threading.Thread(target=_do, daemon=True).start()
