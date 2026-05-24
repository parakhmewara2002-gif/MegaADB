"""Smart Automation Engine tab — Tasker-style if-this-then-that rules."""

from __future__ import annotations

import json
import os
import re
import sys
import threading
import time
import tkinter as tk
import urllib.parse
import urllib.request
from tkinter import ttk
from typing import TYPE_CHECKING

from megaadb.config import BG, PANEL, BLUE, GREEN, RED, FONT_B, FONT_BIG, SUBTEXT, FONT_SM
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class AutomationTabMixin(TabMixinBase):
    """Adds the '🤖 Automation' tab to MegaADB."""

    def _tab_automation(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🤖 Automation")
        tk.Label(frame, text="🤖 Smart Automation — If-this-then-that rules",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10, 2))
        tk.Label(frame, text="Define rules: trigger → action. Runs in background.",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0, 8))

        rl = tk.Frame(frame, bg=PANEL, padx=10, pady=6); rl.pack(fill="x", padx=10, pady=4)
        tk.Label(rl, text="📋 Active rules:", bg=PANEL, fg=BLUE, font=FONT_B).pack(anchor="w")
        tf, self.au_tree = self._make_tree(rl, ["When", "Then", "Status"],
                                              widths=[280, 280, 100], height=8)
        tf.pack(fill="x", pady=4)

        rb = tk.Frame(rl, bg=PANEL); rb.pack(fill="x", pady=4)
        self._btn(rb, "➕ New rule", lambda: self._au_new(), "G.TButton").pack(side="left", padx=2)
        self._btn(rb, "🗑 Delete selected", lambda: self._au_del(), "R.TButton").pack(side="left", padx=2)
        self._btn(rb, "▶ Start engine", lambda: self._au_start(), "B.TButton").pack(side="left", padx=2)
        self._btn(rb, "⏹ Stop", lambda: setattr(self, "_au_running", False), "R.TButton").pack(side="left", padx=2)
        self._btn(rb, "💾 Save rules", lambda: self._au_save(), "Y.TButton").pack(side="left", padx=2)
        self._btn(rb, "📂 Load rules", lambda: self._au_load(), "P.TButton").pack(side="left", padx=2)

        lf, self.au_log = self._log_widget(frame); lf.pack(fill="both", expand=True, padx=10, pady=(4, 8))

        self._au_rules = []
        self._au_running = False
        self._au_load()

    def _au_new(self):
        d = tk.Toplevel(self.root); d.title("➕ New Rule"); d.geometry("520x340"); d.configure(bg=BG)
        tk.Label(d, text="WHEN (trigger):", bg=BG, fg=BLUE, font=FONT_B).pack(anchor="w", padx=10, pady=(8, 2))
        when = tk.StringVar(value="battery < 20")
        ttk.Combobox(d, textvariable=when, width=60, values=[
            "battery < 20", "battery > 90", "temp > 40", "charging start", "charging stop",
            "wifi connect", "wifi disconnect", "screen on", "screen off",
            "cron 0 9 * * *", "cron */15 * * * *",
            "app foreground com.whatsapp", "app foreground com.google.android.youtube",
        ]).pack(padx=10, pady=2, fill="x")
        tk.Label(d, text="THEN (action):", bg=BG, fg=BLUE, font=FONT_B).pack(anchor="w", padx=10, pady=(8, 2))
        then = tk.StringVar(value="adb shell settings put global airplane_mode_on 1")
        ttk.Combobox(d, textvariable=then, width=60, values=[
            "adb shell settings put global airplane_mode_on 1",
            "adb shell settings put global airplane_mode_on 0",
            "adb shell cmd connectivity airplane-mode enable",
            "adb shell svc wifi disable", "adb shell svc wifi enable",
            "adb shell svc data disable", "adb shell svc data enable",
            "adb shell input keyevent KEYCODE_POWER",
            "adb shell am broadcast -a android.intent.action.BATTERY_CHANGED",
            "webhook https://example.com/webhook",
            "tg_send 'low battery alert'",
            "kill_bg_apps",
        ]).pack(padx=10, pady=2, fill="x")

        def _ok():
            self._au_rules.append({"when": when.get(), "then": then.get(), "enabled": True})
            self._au_refresh()
            d.destroy()
        tk.Button(d, text="💾 Save Rule", command=_ok,
                  bg="#0d0d20", fg=GREEN, font=FONT_B, relief="flat", padx=12, pady=6).pack(pady=12)

    def _au_refresh(self):
        try:
            self.au_tree.delete(*self.au_tree.get_children())
        except Exception:
            return
        for r in self._au_rules:
            self.au_tree.insert("", "end", values=(r["when"], r["then"], "ON" if r["enabled"] else "OFF"))

    def _au_del(self):
        sel = self.au_tree.selection()
        for iid in sel:
            idx = self.au_tree.index(iid)
            if 0 <= idx < len(self._au_rules):
                self._au_rules.pop(idx)
        self._au_refresh()

    def _au_start(self):
        if self._au_running:
            return
        self._au_running = True
        self._log(self.au_log, "▶ Automation engine started\n", GREEN)

        def _loop():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.BATTERY_STATS"], timeout=8)
            last_battery = None
            last_charging = None
            tick = 0
            while self._au_running:
                state = {}
                out, _, _ = self._adb(["shell", "dumpsys", "battery"], timeout=8)
                lvl = re.search(r"level:\s*(\d+)", out or "")
                tmp = re.search(r"temperature:\s*(\d+)", out or "")
                chg = re.search(r"AC powered:\s*(true|false)", out or "")
                if lvl:
                    state["battery"] = int(lvl.group(1))
                if tmp:
                    state["temp"] = int(tmp.group(1)) / 10
                state["charging"] = chg and chg.group(1) == "true"
                for r in self._au_rules:
                    if not r["enabled"]:
                        continue
                    if self._au_match(r["when"], state, tick, last_battery, last_charging):
                        self._au_exec(r["then"])
                last_battery = state.get("battery")
                last_charging = state.get("charging")
                tick += 1
                time.sleep(10)
        threading.Thread(target=_loop, daemon=True).start()

    def _au_match(self, when, state, tick, last_battery, last_charging):
        try:
            if when.startswith("battery <"):
                return state.get("battery", 100) < int(when.split("<")[1])
            if when.startswith("battery >"):
                return state.get("battery", 0) > int(when.split(">")[1])
            if when.startswith("temp >"):
                return state.get("temp", 0) > int(when.split(">")[1])
            if when == "charging start":
                return state.get("charging") and last_charging is False
            if when == "charging stop":
                return not state.get("charging") and last_charging is True
            if when.startswith("cron"):
                if "*/15" in when:
                    return tick % 90 == 0
                if "*/5" in when:
                    return tick % 30 == 0
                return False
        except Exception:
            pass
        return False

    def _au_exec(self, then):
        self._log(self.au_log, f"⚡ {then[:80]}\n", BLUE)
        try:
            if then.startswith("adb"):
                args = then.split()[1:]
                self._adb(args, timeout=15)
            elif then == "kill_bg_apps":
                self._gb_kill_bg()
            elif then.startswith("webhook"):
                url = then.split(" ", 1)[1]
                urllib.request.urlopen(url, timeout=10)
            elif then.startswith("tg_send"):
                msg = then.split(" ", 1)[1].strip("'\"")
                if hasattr(self, "cr_tg_token"):
                    url = f"https://api.telegram.org/bot{self.cr_tg_token.get()}/sendMessage"
                    data = urllib.parse.urlencode({"chat_id": self.cr_tg_chatid.get(), "text": msg}).encode()
                    urllib.request.urlopen(url, data=data, timeout=10)
        except Exception as e:
            self._log(self.au_log, f"  ❌ {e}\n", RED)

    def _au_save(self):
        p = os.path.join(_project_root(), ".automation_rules.json")
        try:
            with open(p, "w", encoding="utf-8") as f:
                json.dump(self._au_rules, f, indent=2)
            self._log(self.au_log, f"💾 Saved {len(self._au_rules)} rules\n", GREEN)
        except Exception as e:
            self._log(self.au_log, f"❌ {e}\n", RED)

    def _au_load(self):
        p = os.path.join(_project_root(), ".automation_rules.json")
        if not os.path.exists(p):
            return
        try:
            with open(p, encoding="utf-8") as f:
                self._au_rules = json.load(f)
            self._au_refresh()
        except Exception:
            pass
