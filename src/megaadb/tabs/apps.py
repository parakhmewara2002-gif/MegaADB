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
    BG, BG3, ENTRY_BG, PANEL,
    BLUE, GREEN, RED, YELLOW, ORANGE, PURPLE, SUBTEXT, TEXT,
    FONT, FONT_B, FONT_SM,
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
            ("🧹 Debloat Tool", self._open_debloater, "P.TButton"),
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
            self._setstatus("✅ Apps (cached)")
        else:
            out, _, _ = self._adb(["shell", f"pm list packages {flags}"], timeout=60)
            self._app_list_cache[cache_key] = (time.time(), out)
            self.root.after(0, lambda: self._populate_apps(out))
        self._stop_prog()

    def _populate_apps(self, output):
        for i in self.app_tree.get_children(): self.app_tree.delete(i)
        pkgs = [l.replace("package:","").strip() for l in output.split('\n') if l.startswith("package:")]
        SYSTEM_PREFIXES = (
            "com.android.", "com.google.android.", "android.", "com.sec.android.",
            "com.samsung.android.", "com.miui.", "com.xiaomi.", "com.oneplus.",
            "com.qualcomm.", "com.mediatek.", "com.htc.", "com.lge.", "com.motorola.",
            "com.huawei.", "com.honor.", "com.realme.", "com.oppo.", "com.vivo.",
            "com.asus.", "com.sony.", "com.nokia.", "com.tcl.",
        )
        for p in sorted(pkgs):
            atype = "System" if any(p.startswith(pfx) for pfx in SYSTEM_PREFIXES) else "User"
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

    def _open_debloater(self):
        """Open Android Debloater dialog — disable/uninstall known bloatware."""
        # Common bloatware packages by category
        BLOATWARE = {
            "Samsung Bloat": [
                "com.samsung.android.bixby.agent", "com.samsung.android.bixby.wakeup",
                "com.samsung.android.app.spage", "com.samsung.android.livestreaming",
                "com.samsung.android.game.gamehome", "com.samsung.android.kidsinstaller",
                "com.samsung.android.messaging", "com.sec.android.app.samsungapps",
                "com.samsung.android.app.tips", "com.samsung.android.arzone",
                "com.samsung.android.aremoji", "com.samsung.android.visionintelligence",
            ],
            "Google Bloat": [
                "com.google.android.apps.tachyon", "com.google.android.youtube",
                "com.google.android.apps.magazines", "com.google.android.videos",
                "com.google.android.music", "com.google.android.apps.subscriptions.red",
            ],
            "Xiaomi/MIUI Bloat": [
                "com.miui.cleanmaster", "com.miui.gameturbo", "com.miui.msa.global",
                "com.miui.analytics", "com.xiaomi.mipicks", "com.miui.aod",
                "com.miui.bugreport", "com.miui.antispam",
            ],
            "OnePlus Bloat": [
                "com.oneplus.brickmode", "com.oneplus.community",
                "com.oneplus.games", "com.oneplus.ota",
            ],
            "Adware/Tracking": [
                "com.facebook.appmanager", "com.facebook.services",
                "com.facebook.system", "com.amazon.appmanager",
            ],
        }

        win = tk.Toplevel(self.root)
        win.title("🧹 Android Debloater")
        win.configure(bg=BG)
        win.geometry("820x560")

        tk.Label(win, text="🧹 Android Debloater", bg=BG, fg=GREEN, font=FONT_B).pack(pady=(10,2))
        tk.Label(win, text="Select packages to disable/uninstall. Disabled = safe (can re-enable). Uninstall = permanent.",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack()

        # Filter by category
        cat_frame = tk.Frame(win, bg=BG3, pady=4); cat_frame.pack(fill="x", padx=8, pady=4)
        tk.Label(cat_frame, text="Category:", bg=BG3, fg=TEXT, font=FONT).pack(side="left", padx=6)
        self._dbl_cat = tk.StringVar(value="All")
        cats = ["All"] + list(BLOATWARE.keys())
        cat_cb = ttk.Combobox(cat_frame, textvariable=self._dbl_cat, values=cats, state="readonly", width=25)
        cat_cb.pack(side="left", padx=4)

        # Search
        self._dbl_search = tk.StringVar()
        tk.Label(cat_frame, text="🔍", bg=BG3, fg=SUBTEXT, font=FONT).pack(side="left", padx=(12,2))
        tk.Entry(cat_frame, textvariable=self._dbl_search, bg=ENTRY_BG, fg=TEXT, font=FONT, width=22).pack(side="left", padx=2)

        # Package list
        pf = tk.Frame(win, bg=BG); pf.pack(fill="both", expand=True, padx=8, pady=4)
        scrollbar = ttk.Scrollbar(pf, orient="vertical")
        self._dbl_listbox = tk.Listbox(pf, selectmode="extended", bg="#0a0a1a", fg=TEXT,
                                        font=("Consolas",9), relief="flat",
                                        yscrollcommand=scrollbar.set, selectbackground=PURPLE)
        scrollbar.config(command=self._dbl_listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self._dbl_listbox.pack(fill="both", expand=True)

        self._dbl_all = BLOATWARE
        def _populate(cat=None, q=""):
            self._dbl_listbox.delete(0, "end")
            for category, pkgs in BLOATWARE.items():
                if cat and cat != "All" and cat != category: continue
                for p in pkgs:
                    if q and q.lower() not in p.lower(): continue
                    self._dbl_listbox.insert("end", f"[{category[:8]}] {p}")

        _populate()
        cat_cb.bind("<<ComboboxSelected>>", lambda e: _populate(self._dbl_cat.get(), self._dbl_search.get()))
        self._dbl_search.trace_add("write", lambda *_: _populate(self._dbl_cat.get(), self._dbl_search.get()))

        # Also load installed packages to check which are present
        self._dbl_installed = set()
        def _load_installed():
            out,_,_ = self._shell("pm list packages 2>/dev/null")
            self._dbl_installed = {l.replace("package:","").strip() for l in out.splitlines() if l.startswith("package:")}
        import threading as _t
        _t.Thread(target=_load_installed, daemon=True).start()

        # Action row
        ab2 = tk.Frame(win, bg=BG3, pady=6); ab2.pack(fill="x", padx=8, pady=4)
        def _debloat_action(action):
            sels = self._dbl_listbox.curselection()
            if not sels:
                messagebox.showwarning("⚠","Select packages first!"); return
            pkgs = []
            for i in sels:
                entry = self._dbl_listbox.get(i)
                pkg = entry.split("] ", 1)[-1].strip()
                pkgs.append(pkg)
            if not messagebox.askyesno(f"Confirm {action}", f"{action} {len(pkgs)} package(s)?\n\n" + "\n".join(pkgs[:10]) + ("\n..." if len(pkgs)>10 else "")):
                return
            log_win = tk.Toplevel(win); log_win.title("Results"); log_win.configure(bg=BG)
            import tkinter.scrolledtext as _st
            log = _st.ScrolledText(log_win, bg="#07070f", fg=TEXT, font=("Consolas",9), width=70, height=20)
            log.pack(fill="both", expand=True, padx=8, pady=8)
            def _do():
                for p in pkgs:
                    if action == "Disable":
                        out,_,_ = self._shell(f"pm disable-user --user 0 {p} 2>&1")
                    elif action == "Uninstall (user)":
                        out,_,_ = self._shell(f"pm uninstall --user 0 {p} 2>&1")
                    else:
                        out,_,_ = self._shell(f"pm uninstall {p} 2>&1")
                    color_tag = "ok" if "Success" in out or "disabled" in out.lower() else "fail"
                    log.configure(state="normal")
                    log.insert("end", f"{'✅' if color_tag=='ok' else '❌'} {p}: {out.strip()}\n")
                    log.configure(state="disabled")
                    log.see("end")
            _t.Thread(target=_do, daemon=True).start()

        tk.Label(ab2, text="Selected packages:", bg=BG3, fg=TEXT, font=FONT_SM).pack(side="left", padx=6)
        self._btn(ab2, "🔒 Disable (Safe)", lambda: _debloat_action("Disable"), "O.TButton").pack(side="left", padx=2)
        self._btn(ab2, "🗑 Uninstall (User)", lambda: _debloat_action("Uninstall (user)"), "R.TButton").pack(side="left", padx=2)
        self._btn(ab2, "💥 Uninstall (System)", lambda: _debloat_action("Uninstall (system)"), "R.TButton").pack(side="left", padx=2)
        self._btn(ab2, "🔓 Re-enable", lambda: _debloat_action("Enable"), "G.TButton").pack(side="left", padx=2)
