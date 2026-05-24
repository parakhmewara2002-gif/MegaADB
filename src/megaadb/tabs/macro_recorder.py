"""Macro Recorder tab — record/save/schedule/replay ADB command macros.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import json
import os
import sys
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG2, BG3, PANEL,
    GREEN, RED, SUBTEXT, SUCCESS, TEXT, YELLOW,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class MacroRecorderTabMixin(TabMixinBase):
    """Adds the '⚡ Macros' tab to MegaADB."""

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
            f = os.path.join(_project_root(), ".megaadb_macros.json")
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
