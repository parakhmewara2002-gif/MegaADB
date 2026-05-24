"""Apps tab (original v7.0 'App Manager') — install/uninstall/launch/disable apps.

Owns _load_apps + all _app_*/_pkg helpers. power_user mixin calls
self._load_apps via MRO.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
Phase 2C: app helpers consolidated from main into this mixin.
"""

from __future__ import annotations

import os
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG3, PANEL,
    BLUE, GREEN, SUBTEXT, TEXT,
    FONT, FONT_B,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class AppsTabMixin(TabMixinBase):
    """Adds the '📦 Apps' tab to MegaADB."""

    def _tab_apps(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📦 Apps")

        top = tk.Frame(frame, bg=BG3, pady=6)
        top.pack(fill="x", padx=4)
        tk.Label(top, text="📦 App Manager", bg=BG3, fg=GREEN, font=FONT_B).pack(side="left", padx=8)
        self._btn(top, "🔄 Load All", self._load_apps, "B.TButton").pack(side="left", padx=4)
        self._btn(top, "👤 User Only", lambda: self._load_apps(user_only=True), "G.TButton").pack(side="left", padx=2)
        self._btn(top, "⚙ System Only", lambda: self._load_apps(system=True)).pack(side="left", padx=2)
        self._btn(top, "🚫 Disabled", lambda: self._load_apps(disabled=True)).pack(side="left", padx=2)
        tk.Label(top, text="🔍", bg=BG3, fg=SUBTEXT, font=FONT).pack(side="left", padx=(15,2))
        self.app_filter_var = tk.StringVar()
        fe, _ = self._entry(top, self.app_filter_var, width=25)
        fe.pack(side="left", ipady=3)
        fe.bind("<KeyRelease>", lambda e: self._filter_apps())

        tf, self.app_tree = self._make_tree(frame,
            ("Package","Type","Version","Size","Install Date"),
            (290, 80, 100, 80, 140))
        tf.pack(fill="both", expand=True, padx=4, pady=4)
        self.app_tree.bind("<Button-3>", self._app_ctx)

        ab = tk.Frame(frame, bg="#070712", pady=5)
        ab.pack(fill="x", padx=4)
        for txt, cmd, sty in [
            ("⬇ Extract APK", self._extract_apk, "G.TButton"),
            ("⬆ Install APK", self._install_apk, "B.TButton"),
            ("🗑 Uninstall", self._uninstall_app, "R.TButton"),
            ("🚀 Launch", self._launch_app, "TButton"),
            ("🛑 Force Stop", self._force_stop, "R.TButton"),
            ("🧹 Clear Data", self._clear_data, "Y.TButton"),
            ("🔒 Disable", self._disable_app, "O.TButton"),
            ("🔓 Enable", self._enable_app, "G.TButton"),
            ("📋 App Info", self._show_app_info, "TButton"),
            ("🔄 Kill All BG", self._kill_background, "R.TButton"),
        ]:
            self._btn(ab, txt, cmd, sty).pack(side="left", padx=2)
        self.app_count_var = tk.StringVar(value="0 apps")
        tk.Label(ab, textvariable=self.app_count_var, bg="#070712", fg=SUBTEXT, font=("Consolas",8)).pack(side="right", padx=10)

    # ── App helpers (power_user mixin calls _load_apps via MRO) ──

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
