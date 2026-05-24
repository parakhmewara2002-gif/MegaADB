"""Power User tab — themes/plugins/language/per-device profiles.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox, simpledialog, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, PANEL, BLUE, GREEN, ORANGE, PURPLE, RED, SUBTEXT, TEXT,
    FONT, FONT_B, FONT_BIG, FONT_SM,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class PowerUserTabMixin(TabMixinBase):
    """Adds the '⚡ Power User' tab to MegaADB."""

    def _tab_power_user(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="⚡ Power User")

        tk.Label(frame, text="⚡ Power User Kit — Themes / Plugins / Language / Profiles",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))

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
                      bg="#0d0d20", fg=primary,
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
        try:
            self._pu_pending_theme = (primary, accent)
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
        d = os.path.join(_project_root(), "plugins")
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
                    spec = importlib.util.spec_from_file_location(fn[:-3], os.path.join(d, fn))
                    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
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
        return os.path.join(_project_root(), ".device_profiles.json")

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
