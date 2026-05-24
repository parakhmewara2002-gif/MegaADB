"""Webhook Event System tab.

Watches device events (battery, charging, disconnect, new app installs)
and POSTs JSON payloads to user-configured webhook URLs (Slack/Discord/Zapier).

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import json
import os
import re
import threading
import time
import tkinter as tk
import urllib.request
from tkinter import ttk, simpledialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, PANEL, ENTRY_BG, BLUE, GREEN, RED, TEXT, SUBTEXT,
    FONT, FONT_B, FONT_SM, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class WebhookTabMixin(TabMixinBase):
    """Adds the '🪝 Webhooks' tab to MegaADB."""

    def _tab_webhook(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🪝 Webhooks")
        tk.Label(frame, text="🪝 Webhook Event System",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10, 2))
        tk.Label(frame, text="Device events → POST to webhook URL (Slack, Discord, Zapier, IFTTT, custom)",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0, 8))

        cfg = tk.Frame(frame, bg=PANEL, padx=10, pady=8); cfg.pack(fill="x", padx=10, pady=4)
        tk.Label(cfg, text="Hooks:", bg=PANEL, fg=BLUE, font=FONT_B).pack(anchor="w")
        self.wh_battery_low = tk.StringVar()
        self.wh_charging = tk.StringVar()
        self.wh_disconnect = tk.StringVar()
        self.wh_unknown_app = tk.StringVar()
        for label, var in (
            ("Battery <20%", self.wh_battery_low),
            ("Charging start", self.wh_charging),
            ("Device disconnect", self.wh_disconnect),
            ("Unknown app installed", self.wh_unknown_app),
        ):
            r = tk.Frame(cfg, bg=PANEL); r.pack(fill="x", pady=2)
            tk.Label(r, text=f"{label}:", bg=PANEL, fg=TEXT, font=FONT, width=22, anchor="w").pack(side="left")
            tk.Entry(r, textvariable=var, bg=ENTRY_BG, fg=TEXT,
                     font=FONT, width=60).pack(side="left", padx=2, fill="x", expand=True)

        act = tk.Frame(frame, bg=BG3, pady=4); act.pack(fill="x", padx=10, pady=4)
        self._btn(act, "▶ Start watcher", lambda: self._wh_start(), "G.TButton").pack(side="left", padx=2)
        self._btn(act, "⏹ Stop",
                  lambda: setattr(self, "_wh_running", False), "R.TButton").pack(side="left", padx=2)
        self._btn(act, "🧪 Test webhook", lambda: self._wh_test(), "P.TButton").pack(side="left", padx=2)
        self._btn(act, "💾 Save config", lambda: self._wh_save(), "B.TButton").pack(side="left", padx=2)
        self._btn(act, "📂 Load config", lambda: self._wh_load(), "Y.TButton").pack(side="left", padx=2)

        lf, self.wh_log = self._log_widget(frame); lf.pack(fill="both", expand=True, padx=10, pady=(4, 8))
        self._wh_running = False
        self._wh_load()

    def _wh_post(self, url, payload):
        try:
            req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                          headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=15) as r:
                return r.status
        except Exception as e:
            return f"ERR: {e}"

    def _wh_start(self):
        if self._wh_running:
            return
        self._wh_running = True
        self._log(self.wh_log, "▶ Watcher started\n", GREEN)

        def _loop():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.BATTERY_STATS"], timeout=8)
            last_battery = None
            last_charging = None
            last_devices = set()
            last_pkgs = None
            while self._wh_running:
                out, _, _ = self._adb(["shell", "dumpsys", "battery"], timeout=8)
                lvl = re.search(r"level:\s*(\d+)", out or "")
                chg = re.search(r"AC powered:\s*(true|false)", out or "")
                if lvl:
                    L = int(lvl.group(1))
                    if last_battery is not None and L < 20 and last_battery >= 20 and self.wh_battery_low.get():
                        s = self._wh_post(self.wh_battery_low.get(), {"event": "battery_low", "level": L})
                        self._log(self.wh_log, f"🪝 battery_low → {s}\n", BLUE)
                    last_battery = L
                if chg:
                    c = chg.group(1) == "true"
                    if last_charging is False and c and self.wh_charging.get():
                        s = self._wh_post(self.wh_charging.get(), {"event": "charging_start"})
                        self._log(self.wh_log, f"🪝 charging_start → {s}\n", BLUE)
                    last_charging = c
                cur = set(s for s, _ in self._detect_adb_devices())
                gone = last_devices - cur
                for g in gone:
                    if self.wh_disconnect.get():
                        s = self._wh_post(self.wh_disconnect.get(), {"event": "disconnect", "serial": g})
                        self._log(self.wh_log, f"🪝 disconnect {g} → {s}\n", BLUE)
                last_devices = cur
                out, _, _ = self._adb(["shell", "pm", "list", "packages", "-3"], timeout=10)
                cur_pkgs = set(line.replace("package:", "").strip()
                                for line in (out or "").splitlines() if line.strip())
                if last_pkgs is not None:
                    new = cur_pkgs - last_pkgs
                    for n in new:
                        if self.wh_unknown_app.get():
                            s = self._wh_post(self.wh_unknown_app.get(), {"event": "new_app", "pkg": n})
                            self._log(self.wh_log, f"🪝 new_app {n} → {s}\n", BLUE)
                last_pkgs = cur_pkgs
                time.sleep(15)
        threading.Thread(target=_loop, daemon=True).start()

    def _wh_test(self):
        url = simpledialog.askstring("Test", "Webhook URL:", parent=self.root)
        if not url:
            return
        s = self._wh_post(url, {"event": "test", "msg": "MegaADB webhook test", "ts": int(time.time())})
        self._log(self.wh_log, f"🧪 → {s}\n", GREEN)

    def _wh_save(self):
        try:
            # Note: prefs file lives next to MegaADB_V7_ULTRA_PRO.py, not this module
            import sys
            base = os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", "")))
            p = os.path.join(base or os.getcwd(), ".webhooks.json")
            data = {"battery_low": self.wh_battery_low.get(),
                    "charging": self.wh_charging.get(),
                    "disconnect": self.wh_disconnect.get(),
                    "unknown_app": self.wh_unknown_app.get()}
            with open(p, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            self._log(self.wh_log, "💾 Saved\n", GREEN)
        except Exception as e:
            self._log(self.wh_log, f"❌ {e}\n", RED)

    def _wh_load(self):
        try:
            import sys
            base = os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", "")))
            p = os.path.join(base or os.getcwd(), ".webhooks.json")
            if not os.path.exists(p):
                return
            with open(p, encoding="utf-8") as f:
                data = json.load(f)
            self.wh_battery_low.set(data.get("battery_low", ""))
            self.wh_charging.set(data.get("charging", ""))
            self.wh_disconnect.set(data.get("disconnect", ""))
            self.wh_unknown_app.set(data.get("unknown_app", ""))
        except Exception:
            pass
