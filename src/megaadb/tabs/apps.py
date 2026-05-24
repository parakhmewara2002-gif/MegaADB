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
    BLUE, GREEN, RED, YELLOW, SUBTEXT, TEXT,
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
            ("📋 Permissions", self._show_app_permissions, "TButton"),
            ("🔋 Battery Use", self._show_app_battery, "TButton"),
            ("📶 Data Use", self._show_app_data, "TButton"),
            ("📦 Bulk Extract", self._bulk_extract_apks, "G.TButton"),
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
                self._adb(["pull", apk_path, dest], timeout=120)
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

    def _show_app_permissions(self):
        pkg = self._get_sel_pkg()
        if not pkg: return
        def _do():
            out,_,_ = self._shell(f"dumpsys package {pkg} | grep -E 'permission|Permission' | grep -v 'declared|requested' | head -60")
            perms,_,_ = self._shell("pm list permissions -g -u 2>/dev/null | head -40")
            granted,_,_ = self._shell(f"dumpsys package {pkg} | grep 'granted=true' | head -40")
            result = f"=== Permissions for {pkg} ===\n\nGRANTED:\n{granted or '(none)'}\n\nALL DECLARED:\n{out or '(none)'}"
            self.root.after(0, lambda: self._show_popup(f"📋 {pkg} Permissions", result))
        import threading; threading.Thread(target=_do, daemon=True).start()

    def _show_app_battery(self):
        pkg = self._get_sel_pkg()
        if not pkg: return
        def _do():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.BATTERY_STATS"], timeout=8)
            out,_,_ = self._shell(f"dumpsys batterystats --charged {pkg} 2>/dev/null | head -80")
            if not out or len(out.strip()) < 10:
                out,_,_ = self._shell(f"dumpsys batterystats | grep -A 5 '{pkg}' | head -40")
            usage,_,_ = self._shell(f"dumpsys battery | grep -i '{pkg}' | head -10")
            result = f"=== Battery Usage: {pkg} ===\n\n{out or '(no data — try after some usage)'}\n\n{usage}"
            self.root.after(0, lambda: self._show_popup(f"🔋 {pkg} Battery", result))
        import threading; threading.Thread(target=_do, daemon=True).start()

    def _show_app_data(self):
        pkg = self._get_sel_pkg()
        if not pkg: return
        def _do():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.DUMP"], timeout=8)
            uid_out,_,_ = self._shell(f"dumpsys package {pkg} | grep 'userId=' | head -3")
            uid = ""
            for ln in uid_out.splitlines():
                if "userId=" in ln:
                    uid = ln.strip().split("userId=")[-1].split()[0]
                    break
            if uid:
                net,_,_ = self._shell(f"dumpsys netstats | grep -A 10 'uid={uid}' | head -30")
            else:
                net,_,_ = self._shell(f"dumpsys netstats | grep -A 5 '{pkg}' | head -30")
            result = f"=== Data Usage: {pkg} (uid={uid or '?'}) ===\n\n{net or '(no data available)'}\n\nTip: More accurate data in Settings → Data Usage."
            self.root.after(0, lambda: self._show_popup(f"📶 {pkg} Data", result))
        import threading; threading.Thread(target=_do, daemon=True).start()

    def _bulk_extract_apks(self):
        dest = filedialog.askdirectory(title="Save all APKs to folder:")
        if not dest: return
        def _do():
            self._start_prog()
            self._setstatus("Loading package list for bulk extract…")
            out,_,_ = self._shell("pm list packages -3 2>/dev/null")
            pkgs = [l.replace("package:","").strip() for l in out.splitlines() if l.startswith("package:")]
            self._setstatus(f"Extracting {len(pkgs)} APKs…")
            ok = 0; fail = 0
            for p in pkgs:
                path_out,_,_ = self._shell(f"pm path {p} 2>/dev/null")
                for ln in path_out.splitlines():
                    if ln.startswith("package:"):
                        apk = ln.replace("package:","").strip()
                        r, err, rc = self._adb(["pull", apk, os.path.join(dest, f"{p}.apk")], timeout=60)
                        if rc == 0 and "error" not in (r + err).lower():
                            ok += 1
                        else:
                            fail += 1
                        break
            self._stop_prog()
            self.root.after(0, lambda: messagebox.showinfo("✅ Bulk Extract Done",
                f"Extracted: {ok} APKs\nFailed: {fail}\nSaved to: {dest}"))
        import threading; threading.Thread(target=_do, daemon=True).start()

    def _open_debloater(self):  # noqa: C901  (intentionally large method)
        """Fully-featured Android Debloater — 200+ packages, Treeview with status/risk, backup, log panel."""
        import threading as _t
        import tkinter.scrolledtext as _st
        import datetime as _dt

        # ── Package database ─────────────────────────────────────────────────────
        # Structure: { category: [(package, risk)] }
        # Risk: "SAFE" | "CAUTION" | "RISKY"
        BLOATWARE = {
            "Samsung Bloat": [
                ("com.samsung.android.bixby.agent",             "SAFE"),
                ("com.samsung.android.bixby.wakeup",            "SAFE"),
                ("com.samsung.android.bixby.voiceinput",        "SAFE"),
                ("com.samsung.android.bixby.service",           "CAUTION"),
                ("com.samsung.android.app.spage",               "SAFE"),
                ("com.samsung.android.livestreaming",           "SAFE"),
                ("com.samsung.android.game.gamehome",           "SAFE"),
                ("com.samsung.android.game.gametools",          "SAFE"),
                ("com.samsung.android.game.gos",                "CAUTION"),
                ("com.samsung.android.kidsinstaller",           "SAFE"),
                ("com.samsung.android.messaging",               "CAUTION"),
                ("com.sec.android.app.samsungapps",             "SAFE"),
                ("com.samsung.android.app.tips",                "SAFE"),
                ("com.samsung.android.arzone",                  "SAFE"),
                ("com.samsung.android.aremoji",                 "SAFE"),
                ("com.samsung.android.visionintelligence",      "SAFE"),
                ("com.samsung.android.spay",                    "CAUTION"),
                ("com.samsung.android.samsungpay.gear",         "CAUTION"),
                ("com.samsung.android.health",                  "CAUTION"),
                ("com.samsung.android.shealth.band",            "SAFE"),
                ("com.samsung.android.app.watchmanagerstub",    "SAFE"),
                ("com.samsung.android.dex.pip",                 "SAFE"),
                ("com.sec.android.desktopmode.uiservice",       "SAFE"),
                ("com.samsung.android.knox.analytics.uploader", "SAFE"),
                ("com.samsung.android.knox.containeragent",     "CAUTION"),
                ("com.samsung.android.smartswitchassistant",    "SAFE"),
                ("com.samsung.android.smartswitch.phoneagent",  "SAFE"),
                ("com.samsung.android.spen.useraction",         "SAFE"),
                ("com.samsung.android.app.social",              "SAFE"),
                ("com.samsung.android.mdx",                     "SAFE"),
                ("com.samsung.android.app.routines",            "SAFE"),
                ("com.samsung.android.app.galaxyfinder",        "SAFE"),
                ("com.samsung.android.stickercenter",           "SAFE"),
                ("com.samsung.android.scloud",                  "CAUTION"),
            ],
            "Google Bloat": [
                ("com.google.android.apps.tachyon",             "SAFE"),
                ("com.google.android.apps.meet",                "SAFE"),
                ("com.google.android.youtube",                  "SAFE"),
                ("com.google.android.apps.magazines",           "SAFE"),
                ("com.google.android.videos",                   "SAFE"),
                ("com.google.android.music",                    "SAFE"),
                ("com.google.android.apps.subscriptions.red",   "SAFE"),
                ("com.google.android.apps.maps",                "SAFE"),
                ("com.google.android.apps.docs",                "SAFE"),
                ("com.google.android.apps.docs.editors.sheets", "SAFE"),
                ("com.google.android.apps.docs.editors.slides", "SAFE"),
                ("com.google.android.apps.chromecast.app",      "SAFE"),
                ("com.google.ar.core",                          "CAUTION"),
                ("com.google.android.marvin.talkback",          "CAUTION"),
                ("com.google.android.apps.wellbeing",           "SAFE"),
                ("com.google.android.gm",                       "SAFE"),
                ("com.google.android.feedback",                 "SAFE"),
                ("com.google.android.apps.nbu.paisa.user",      "CAUTION"),
                ("com.google.android.projection.gearhead",      "SAFE"),
                ("com.google.android.apps.googleassistant",     "CAUTION"),
                ("com.google.android.GoogleCamera",             "CAUTION"),
            ],
            "Xiaomi/MIUI Bloat": [
                ("com.miui.cleanmaster",                        "SAFE"),
                ("com.miui.gameturbo",                          "SAFE"),
                ("com.miui.msa.global",                         "SAFE"),
                ("com.miui.analytics",                          "SAFE"),
                ("com.xiaomi.mipicks",                          "SAFE"),
                ("com.miui.aod",                                "SAFE"),
                ("com.miui.bugreport",                          "SAFE"),
                ("com.miui.antispam",                           "SAFE"),
                ("com.miui.yellowpage",                         "SAFE"),
                ("com.miui.hybrid",                             "CAUTION"),
                ("com.miui.hybrid.accessory",                   "SAFE"),
                ("com.xiaomi.payment",                          "CAUTION"),
                ("com.miui.micredit",                           "SAFE"),
                ("com.miui.player",                             "SAFE"),
                ("com.miui.video",                              "SAFE"),
                ("com.miui.fm",                                 "SAFE"),
                ("com.miui.mishare.connectivity",               "SAFE"),
                ("com.xiaomi.glgm",                             "SAFE"),
                ("com.xiaomi.gamecenter",                       "SAFE"),
                ("com.miui.compass",                            "SAFE"),
                ("com.miui.calculator",                         "SAFE"),
                ("com.miui.weather",                            "SAFE"),
                ("com.miui.notes",                              "SAFE"),
                ("com.miui.scandevice",                         "SAFE"),
                ("com.miui.virtualsim",                         "CAUTION"),
            ],
            "OnePlus/OxygenOS": [
                ("com.oneplus.brickmode",                       "SAFE"),
                ("com.oneplus.community",                       "SAFE"),
                ("com.oneplus.games",                           "SAFE"),
                ("com.oneplus.ota",                             "CAUTION"),
                ("com.oneplus.gallery",                         "SAFE"),
                ("com.oneplus.store",                           "SAFE"),
                ("com.oneplus.account",                         "CAUTION"),
                ("com.oneplus.weather",                         "SAFE"),
                ("com.oneplus.notes",                           "SAFE"),
                ("com.oneplus.fm",                              "SAFE"),
                ("com.oneplus.filemanager",                     "SAFE"),
                ("net.oneplus.odeum",                           "SAFE"),
                ("com.oneplus.healthservice",                   "CAUTION"),
                ("com.oneplus.roaming",                         "SAFE"),
                ("com.oneplus.tips",                            "SAFE"),
            ],
            "Realme/ColorOS": [
                ("com.realme.store",                            "SAFE"),
                ("com.realme.community",                        "SAFE"),
                ("com.realme.ota",                              "CAUTION"),
                ("com.coloros.gamespace",                       "SAFE"),
                ("com.coloros.weather2",                        "SAFE"),
                ("com.coloros.note",                            "SAFE"),
                ("com.nearme.gamecenter",                       "SAFE"),
                ("com.opos.cs",                                 "SAFE"),
                ("com.coloros.healthservice",                   "CAUTION"),
                ("com.finshell.wallet",                         "CAUTION"),
            ],
            "Oppo": [
                ("com.oppo.market",                             "SAFE"),
                ("com.oppo.community",                          "SAFE"),
                ("com.oppo.games",                              "SAFE"),
                ("com.heytap.cloud",                            "CAUTION"),
                ("com.heytap.browser",                          "SAFE"),
                ("com.heytap.music",                            "SAFE"),
                ("com.heytap.usercenter",                       "CAUTION"),
                ("com.oppo.update",                             "CAUTION"),
                ("com.coloros.alarmclock",                      "SAFE"),
                ("com.coloros.calculator",                      "SAFE"),
            ],
            "Vivo/Funtouch": [
                ("com.vivo.appstore",                           "SAFE"),
                ("com.vivo.browser",                            "SAFE"),
                ("com.vivo.game",                               "SAFE"),
                ("com.vivo.health",                             "CAUTION"),
                ("com.vivo.music",                              "SAFE"),
                ("com.vivo.notes",                              "SAFE"),
                ("com.vivo.smartshot",                          "SAFE"),
                ("com.vivo.abe",                                "SAFE"),
                ("com.bbk.theme",                               "SAFE"),
                ("com.vivo.finance",                            "CAUTION"),
            ],
            "Huawei/EMUI": [
                ("com.huawei.appmarket",                        "SAFE"),
                ("com.huawei.browser",                          "SAFE"),
                ("com.huawei.health",                           "CAUTION"),
                ("com.huawei.music",                            "SAFE"),
                ("com.huawei.tips",                             "SAFE"),
                ("com.huawei.hiview",                           "SAFE"),
                ("com.huawei.intelligent",                      "CAUTION"),
                ("com.huawei.vassistant",                       "SAFE"),
                ("com.huawei.gamecenter",                       "SAFE"),
                ("com.huawei.wallet",                           "CAUTION"),
            ],
            "Facebook": [
                ("com.facebook.appmanager",                     "SAFE"),
                ("com.facebook.services",                       "SAFE"),
                ("com.facebook.system",                         "SAFE"),
                ("com.facebook.orca",                           "SAFE"),
                ("com.facebook.katana",                         "SAFE"),
                ("com.facebook.lite",                           "SAFE"),
                ("com.instagram.android",                       "SAFE"),
                ("com.whatsapp",                                "CAUTION"),
            ],
            "Adware/Trackers": [
                ("com.amazon.appmanager",                       "SAFE"),
                ("com.amazon.kindle",                           "SAFE"),
                ("com.amazon.mShop.android.shopping",           "SAFE"),
                ("com.opera.preinstall",                        "SAFE"),
                ("com.opera.mini.native",                       "SAFE"),
                ("com.snapchat.android",                        "SAFE"),
                ("com.zhiliaoapp.musically",                    "SAFE"),
                ("com.ss.android.ugc.trill",                    "SAFE"),
                ("com.linkedin.android",                        "SAFE"),
                ("com.netflix.mediaclient",                     "SAFE"),
                ("com.booking",                                 "SAFE"),
                ("com.tripadvisor.tripadvisor",                 "SAFE"),
                ("com.spotify.music",                           "SAFE"),
                ("com.ebay.mobile",                             "SAFE"),
                ("com.hulu.plus",                               "SAFE"),
            ],
            "Microsoft Bloat": [
                ("com.microsoft.bing",                          "SAFE"),
                ("com.microsoft.skydrive",                      "SAFE"),
                ("com.skype.raider",                            "SAFE"),
                ("com.microsoft.teams",                         "SAFE"),
                ("com.microsoft.launcher",                      "SAFE"),
                ("com.microsoft.office.outlook",                "SAFE"),
                ("com.microsoft.office.word",                   "SAFE"),
                ("com.microsoft.office.excel",                  "SAFE"),
                ("com.microsoft.office.powerpoint",             "SAFE"),
                ("com.microsoft.xboxapp",                       "SAFE"),
            ],
            "Carrier Bloat": [
                ("com.qualcomm.timeservice",                    "CAUTION"),
                ("com.vzw.hss.myverizon",                       "SAFE"),
                ("com.att.myWireless",                          "SAFE"),
                ("com.tmobile.pr.adapt",                        "SAFE"),
                ("com.sprint.ms.smf.services",                  "SAFE"),
                ("com.metropcs.service.metrozone",              "SAFE"),
                ("com.asurion.mobilityassistant",               "SAFE"),
                ("com.synchronoss.dcs.att.r2copier",            "SAFE"),
                ("com.regalcinemas",                            "SAFE"),
                ("com.audible.application",                     "SAFE"),
            ],
            "Gaming": [
                ("com.gameloft.android.ANMP.GloftA9HM",         "SAFE"),
                ("com.ea.games.r3_row",                         "SAFE"),
                ("com.king.candycrushsaga",                     "SAFE"),
                ("com.supercell.clashofclans",                  "SAFE"),
                ("com.mojang.minecraftpe",                      "SAFE"),
            ],
            "Tecno/HIOS Bloat": [
                # Analytics & telemetry
                ("com.transsion.analytics",                      "SAFE"),
                ("com.transsion.phonemaster",                    "SAFE"),
                ("com.transsion.appmanager",                     "SAFE"),
                ("com.transsion.autoregistration",               "SAFE"),
                ("com.transsion.carlcare",                       "SAFE"),
                ("com.transsion.eupdater",                       "SAFE"),
                ("com.transsion.omacp",                          "SAFE"),
                ("com.transsion.provision",                      "CAUTION"),
                ("com.transsion.push",                           "SAFE"),
                ("com.transsion.statistics",                     "SAFE"),
                # HiOS system apps
                ("com.hios.health",                              "SAFE"),
                ("com.hios.gamebox",                             "SAFE"),
                ("com.hios.gamebooster",                         "SAFE"),
                ("com.hios.hispace",                             "SAFE"),
                ("com.hios.launcher3",                           "CAUTION"),
                ("com.hios.phonemaster",                         "SAFE"),
                ("com.hios.weather",                             "SAFE"),
                ("com.hios.palmstore",                           "SAFE"),
                ("com.hios.video",                               "SAFE"),
                ("com.hios.browser",                             "SAFE"),
                ("com.hios.hicare",                              "SAFE"),
                ("com.hios.note",                                "SAFE"),
                ("com.hios.scanner",                             "SAFE"),
                # Tecno-branded apps
                ("com.tecno.music",                              "SAFE"),
                ("com.tecno.weather",                            "SAFE"),
                ("com.tecno.appstore",                           "SAFE"),
                ("com.tecno.carlcare",                           "SAFE"),
                ("com.tecno.filemanager",                        "SAFE"),
                ("com.tecno.hidisk",                             "SAFE"),
                ("com.tecno.hicloud",                            "SAFE"),
                ("com.tecno.gamestore",                          "SAFE"),
                ("com.tecno.securefolder",                       "CAUTION"),
                ("com.tecno.tipsandtricks",                      "SAFE"),
                ("com.tecno.quickapp",                           "SAFE"),
                # Infinix (same Transsion group)
                ("com.infinix.xhide",                           "SAFE"),
                ("com.infinix.applock",                          "SAFE"),
                ("com.infinix.xlauncher",                        "CAUTION"),
                ("com.infinix.xshare",                           "SAFE"),
                # Pre-installed 3rd party on Tecno
                ("com.bigo.live",                                "SAFE"),
                ("com.kika.inputmethod",                         "SAFE"),
                ("com.opera.mini.native",                        "SAFE"),
                ("com.palmstore.client",                         "SAFE"),
                ("com.whatsapp",                                 "CAUTION"),
                ("com.snaptube.premium",                         "SAFE"),
                ("com.cleanmaster.mguard_cn",                    "SAFE"),
                ("com.phoenix.browser",                          "SAFE"),
            ],
            "Nokia/HMD Bloat": [
                ("com.hmdglobal.app.myphone",                    "SAFE"),
                ("com.hmdglobal.app.helpandsupport",             "SAFE"),
                ("com.hmdglobal.app.setup",                      "CAUTION"),
                ("com.hmdglobal.evenwell.powersaver",            "CAUTION"),
                ("com.hmdglobal.evenwell.batteryguardian",       "CAUTION"),
                ("com.hmdglobal.app.nokia.camera",               "SAFE"),
                ("com.withings.health",                          "SAFE"),
                ("com.nokia.healthcare",                         "SAFE"),
                ("com.hmd.android.hmdcare",                      "SAFE"),
                ("com.hmdglobal.cods",                           "SAFE"),
                ("com.hmdglobal.fota",                           "SAFE"),
                ("com.hmdglobal.updater",                        "SAFE"),
            ],
            "Motorola/Lenovo Bloat": [
                ("com.motorola.actions",                         "SAFE"),
                ("com.motorola.display",                         "SAFE"),
                ("com.motorola.motocare",                        "SAFE"),
                ("com.motorola.motosignature.app",               "SAFE"),
                ("com.motorola.launcher3",                       "CAUTION"),
                ("com.motorola.myaccount",                       "SAFE"),
                ("com.motorola.targetnotif",                     "SAFE"),
                ("com.motorola.ccc",                             "SAFE"),
                ("com.motorola.demo",                            "SAFE"),
                ("com.motorola.helpme",                          "SAFE"),
                ("com.motorola.mods.service",                    "CAUTION"),
                ("com.lenovo.anyshare.gps",                      "SAFE"),
                ("com.lenovo.lsf.jumper",                        "SAFE"),
                ("com.lenovo.smartsetting",                      "SAFE"),
                ("com.lenovo.systemui.pushad",                   "SAFE"),
                ("com.lenovo.id",                                "SAFE"),
            ],
            "Asus/ROG Bloat": [
                ("com.asus.mobilemanager",                       "SAFE"),
                ("com.asus.launcher",                            "CAUTION"),
                ("com.asus.arcore",                              "SAFE"),
                ("com.asus.webstorage",                          "SAFE"),
                ("com.asus.zentalk",                             "SAFE"),
                ("com.asus.zeniverse",                           "SAFE"),
                ("com.asus.linktonephoneapp",                    "SAFE"),
                ("com.asus.rogaudiovideo",                       "SAFE"),
                ("com.asus.rog.gamegenie",                       "SAFE"),
                ("com.asus.rog.armoury",                         "SAFE"),
                ("com.asus.rog.airkey",                          "SAFE"),
                ("com.asus.rog.scenario",                        "SAFE"),
                ("com.asus.systemapp.zenimoji",                  "SAFE"),
                ("com.asus.app.filter",                          "SAFE"),
                ("com.asus.rclocale",                            "CAUTION"),
            ],
            "Sony Xperia Bloat": [
                ("com.sony.xperialounge",                        "SAFE"),
                ("com.sonyericsson.playmemories",                "SAFE"),
                ("com.sonyericsson.transfer",                     "SAFE"),
                ("com.sonyericsson.android.socialife",           "SAFE"),
                ("com.sonymobile.androidapp.myxperia",           "SAFE"),
                ("com.sonymobile.coverdesigner",                 "SAFE"),
                ("com.sonymobile.sketch",                        "SAFE"),
                ("com.sonymobile.theme.provider",                "SAFE"),
                ("com.sonymobile.lifelog",                       "SAFE"),
                ("com.sonymobile.supportinfo",                   "SAFE"),
                ("com.sonymobile.cameraaddon.ar",                "SAFE"),
                ("com.sonymobile.xperiaidverification",          "SAFE"),
            ],
            "ZTE/Nubia Bloat": [
                ("com.zte.nubia.cloud",                          "SAFE"),
                ("com.zte.nubia.market",                         "SAFE"),
                ("com.zte.nubia.browser",                        "SAFE"),
                ("com.zte.nubia.weather",                        "SAFE"),
                ("com.zte.nubia.themecenter",                    "SAFE"),
                ("com.nubia.gamespace",                          "SAFE"),
                ("com.nubia.redmagic.gamecenter",                "SAFE"),
                ("com.nubia.camera",                             "SAFE"),
                ("com.zte.market",                               "SAFE"),
                ("com.zte.zdm",                                  "SAFE"),
            ],
            "Poco/Redmi Extra": [
                ("com.poco.poco",                                "SAFE"),
                ("com.poco.service",                             "SAFE"),
                ("com.poco.getapps",                             "SAFE"),
                ("com.xiaomi.midrop",                            "SAFE"),
                ("com.redmi.note",                               "SAFE"),
                ("com.xiaomi.market",                            "SAFE"),
                ("com.xiaomi.joyose",                            "SAFE"),
                ("com.xiaomi.ab",                                "CAUTION"),
                ("com.xiaomi.mirecycle",                         "SAFE"),
                ("com.xiaomi.miai",                              "SAFE"),
                ("com.xiaomi.scanner",                           "SAFE"),
            ],
            "iQOO/Vivo Extra": [
                ("com.vivo.game.gamecenter",                     "SAFE"),
                ("com.vivo.appstore",                            "SAFE"),
                ("com.vivo.vivopay",                             "CAUTION"),
                ("com.vivo.browser",                             "SAFE"),
                ("com.vivo.music",                               "SAFE"),
                ("com.vivo.assistant",                           "SAFE"),
                ("com.vivo.cloud",                               "SAFE"),
                ("com.vivo.aiassist",                            "SAFE"),
                ("com.iqoo.antivirus",                           "SAFE"),
                ("com.iqoo.engineermode",                        "CAUTION"),
                ("com.iqoo.gamecube",                            "SAFE"),
                ("com.iqoo.phonemanager",                        "SAFE"),
                ("com.vivo.securepay",                           "CAUTION"),
                ("com.vivo.easyshare",                           "SAFE"),
            ],
            "Meizu/Flyme Bloat": [
                ("com.meizu.cloud",                              "SAFE"),
                ("com.meizu.browser",                            "SAFE"),
                ("com.meizu.media.music",                        "SAFE"),
                ("com.meizu.media.video",                        "SAFE"),
                ("com.meizu.flyme.pay",                          "CAUTION"),
                ("com.meizu.flyme.gameplatform",                 "SAFE"),
                ("com.meizu.flyme.launcher",                     "CAUTION"),
                ("com.meizu.findmyphone",                        "SAFE"),
                ("com.meizu.account",                            "CAUTION"),
                ("com.meizu.aura",                               "SAFE"),
            ],
            "Facebook/Meta Full": [
                ("com.facebook.katana",                          "SAFE"),
                ("com.facebook.orca",                            "SAFE"),
                ("com.facebook.lite",                            "SAFE"),
                ("com.facebook.mlite",                           "SAFE"),
                ("com.facebook.appmanager",                      "SAFE"),
                ("com.facebook.services",                        "SAFE"),
                ("com.facebook.system",                          "SAFE"),
                ("com.instagram.android",                        "SAFE"),
                ("com.whatsapp.w4b",                             "SAFE"),
                ("com.facebook.work",                            "SAFE"),
                ("com.facebook.marketplace",                     "SAFE"),
                ("com.facebook.gaming",                          "SAFE"),
            ],
            "India Carrier Bloat": [
                ("com.jio.myjio",                                "SAFE"),
                ("com.jio.media.jiocinema",                      "SAFE"),
                ("com.jio.jiomusic",                             "SAFE"),
                ("com.jio.jiogames",                             "SAFE"),
                ("com.jio.join",                                 "SAFE"),
                ("com.jio.jiomeet",                              "SAFE"),
                ("com.jio.nxtgen",                               "SAFE"),
                ("com.jio.jiocloudcall",                         "SAFE"),
                ("com.airtel.android.myairtel",                  "SAFE"),
                ("com.airtel.android.airtelplay",                "SAFE"),
                ("com.airtel.android.airtelthanks",              "SAFE"),
                ("com.vodafone.myvodafone",                      "SAFE"),
                ("com.vodafone.idea.myvi",                       "SAFE"),
                ("com.bssnl.mServiceApp",                        "SAFE"),
            ],
            "US Carrier Bloat": [
                ("com.tmobile.pr.mytmobile",                     "SAFE"),
                ("com.tmobile.tv.tablet",                        "SAFE"),
                ("com.tmobile.pr.adapt",                         "CAUTION"),
                ("com.verizon.mips.services",                    "CAUTION"),
                ("com.verizon.obdm_permissions",                 "SAFE"),
                ("com.verizon.vzwavs",                           "SAFE"),
                ("com.att.mobile.android.preinstall",            "SAFE"),
                ("com.att.callprotect",                          "SAFE"),
                ("com.att.wificalling",                          "SAFE"),
                ("com.sprint.ms.smf.services",                   "CAUTION"),
            ],
            "Adware/Preinstalled Apps": [
                ("com.zhiliaoapp.musically",                     "SAFE"),
                ("com.ss.android.ugc.trill",                     "SAFE"),
                ("com.spotify.music",                            "SAFE"),
                ("com.netflix.mediaclient",                      "SAFE"),
                ("com.netflix.partner.activation",               "SAFE"),
                ("com.booking",                                  "SAFE"),
                ("com.alibaba.aliexpresshd",                     "SAFE"),
                ("com.snapchat.android",                         "SAFE"),
                ("com.linkedin.android",                         "SAFE"),
                ("com.microsoft.bing",                           "SAFE"),
                ("com.opera.browser",                            "SAFE"),
                ("com.opera.mini.native",                        "SAFE"),
                ("com.UCMobile.intl",                            "SAFE"),
                ("com.truecaller",                               "CAUTION"),
                ("com.shareit.lite",                             "SAFE"),
                ("com.lenovo.anyshare.lite",                     "SAFE"),
                ("com.apus.launcher",                            "SAFE"),
                ("com.cleanmaster.mguard",                       "SAFE"),
                ("mobi.mgeek.tunnybrowser",                      "SAFE"),
            ],
        }

        # Flat list: (pkg, category, risk)
        ALL_PKGS = [
            (pkg, cat, risk)
            for cat, entries in BLOATWARE.items()
            for pkg, risk in entries
        ]

        # ── Window ────────────────────────────────────────────────────────────────
        win = tk.Toplevel(self.root)
        win.title("🧹 Android Debloater — MegaADB")
        win.configure(bg=BG)
        win.geometry("950x700")
        win.grab_set()

        # ── Header ────────────────────────────────────────────────────────────────
        hdr = tk.Frame(win, bg=BG3, pady=6)
        hdr.pack(fill="x")
        tk.Label(hdr, text="🧹 Android Debloater", bg=BG3, fg=GREEN, font=FONT_B).pack(side="left", padx=10)
        tk.Label(hdr, text=f"{len(ALL_PKGS)} packages in database", bg=BG3, fg=SUBTEXT, font=FONT_SM).pack(side="left", padx=4)

        # ── Filter bar ────────────────────────────────────────────────────────────
        fb = tk.Frame(win, bg=PANEL, pady=5)
        fb.pack(fill="x", padx=6, pady=(4, 0))

        tk.Label(fb, text="Category:", bg=PANEL, fg=TEXT, font=FONT_SM).pack(side="left", padx=(6, 2))
        _dbl_cat = tk.StringVar(value="All")
        cats = ["All"] + list(BLOATWARE.keys())
        cat_cb = ttk.Combobox(fb, textvariable=_dbl_cat, values=cats, state="readonly", width=22)
        cat_cb.pack(side="left", padx=2)

        tk.Label(fb, text="🔍", bg=PANEL, fg=SUBTEXT, font=FONT).pack(side="left", padx=(8, 2))
        _dbl_search = tk.StringVar()
        tk.Entry(fb, textvariable=_dbl_search, bg=ENTRY_BG, fg=TEXT, font=FONT, width=20,
                 insertbackground=TEXT).pack(side="left", padx=2)

        _installed_only = tk.BooleanVar(value=False)
        tk.Checkbutton(fb, text="Installed Only", variable=_installed_only,
                       bg=PANEL, fg=YELLOW, activebackground=PANEL, activeforeground=YELLOW,
                       selectcolor=BG, font=FONT_SM).pack(side="left", padx=(10, 2))

        # ── Selection buttons ─────────────────────────────────────────────────────
        sb = tk.Frame(win, bg=BG, pady=3)
        sb.pack(fill="x", padx=6)

        # ── Treeview ──────────────────────────────────────────────────────────────
        tree_frame = tk.Frame(win, bg=BG)
        tree_frame.pack(fill="both", expand=True, padx=6, pady=(2, 0))

        cols = ("Package", "Category", "Status", "Risk")
        tv = ttk.Treeview(tree_frame, columns=cols, show="headings", selectmode="extended",
                          height=18)
        tv.heading("Package",  text="Package Name")
        tv.heading("Category", text="Category")
        tv.heading("Status",   text="Status")
        tv.heading("Risk",     text="Risk")
        tv.column("Package",   width=380, anchor="w")
        tv.column("Category",  width=160, anchor="w")
        tv.column("Status",    width=110, anchor="center")
        tv.column("Risk",      width=90,  anchor="center")

        tv.tag_configure("installed",  foreground="#50fa7b")   # green
        tv.tag_configure("disabled",   foreground="#ffb86c")   # orange
        tv.tag_configure("notfound",   foreground="#6272a4")   # gray-blue
        tv.tag_configure("unknown",    foreground=TEXT)
        tv.tag_configure("risk_safe",    foreground="#50fa7b")
        tv.tag_configure("risk_caution", foreground=YELLOW)
        tv.tag_configure("risk_risky",   foreground=RED)

        vsb = ttk.Scrollbar(tree_frame, orient="vertical",   command=tv.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=tv.xview)
        tv.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        vsb.pack(side="right",  fill="y")
        hsb.pack(side="bottom", fill="x")
        tv.pack(fill="both", expand=True)

        # ── State ─────────────────────────────────────────────────────────────────
        self._dbl_installed  = set()   # packages present on device
        self._dbl_disabled   = set()   # packages disabled on device

        # ── Populate treeview ─────────────────────────────────────────────────────
        def _status_tag(pkg):
            if pkg in self._dbl_disabled:   return "Disabled",  "disabled"
            if pkg in self._dbl_installed:  return "Installed", "installed"
            if self._dbl_installed:         return "Not Found", "notfound"
            return "Unknown", "unknown"

        def _risk_tag(risk):
            return {"SAFE": "risk_safe", "CAUTION": "risk_caution", "RISKY": "risk_risky"}.get(risk, "unknown")

        def _populate_tree(*_):
            q    = _dbl_search.get().lower()
            cat  = _dbl_cat.get()
            only = _installed_only.get()
            for row in tv.get_children():
                tv.delete(row)
            for pkg, category, risk in ALL_PKGS:
                if cat != "All" and cat != category:
                    continue
                if q and q not in pkg.lower() and q not in category.lower():
                    continue
                status, stag = _status_tag(pkg)
                if only and status not in ("Installed", "Disabled"):
                    continue
                tag = stag
                tv.insert("", "end", iid=pkg, values=(pkg, category, status, risk), tags=(tag,))

        _populate_tree()

        cat_cb.bind("<<ComboboxSelected>>", _populate_tree)
        _dbl_search.trace_add("write", _populate_tree)
        _installed_only.trace_add("write", _populate_tree)

        # ── Selection helpers (placed in sb frame) ────────────────────────────────
        def _sel_all():
            tv.selection_set(tv.get_children())

        def _desel_all():
            tv.selection_set([])

        def _sel_installed():
            tv.selection_set([iid for iid in tv.get_children()
                              if tv.set(iid, "Status") in ("Installed", "Disabled")])

        def _sel_safe():
            tv.selection_set([iid for iid in tv.get_children()
                              if tv.set(iid, "Risk") == "SAFE"])

        for lbl, cmd in [
            ("Select All",       _sel_all),
            ("Deselect All",     _desel_all),
            ("Select Installed", _sel_installed),
            ("Select Safe Only", _sel_safe),
        ]:
            self._btn(sb, lbl, cmd, "TButton").pack(side="left", padx=3, pady=2)

        # ── Scan Device button in filter bar ──────────────────────────────────────
        def _scan_device():
            def _do():
                win.after(0, lambda: _log_append("Scanning device for installed packages...\n"))
                out_all, _, _ = self._shell("pm list packages 2>/dev/null")
                out_dis, _, _ = self._shell("pm list packages -d 2>/dev/null")
                self._dbl_installed = {
                    ln.replace("package:", "").strip()
                    for ln in out_all.splitlines() if ln.startswith("package:")
                }
                self._dbl_disabled = {
                    ln.replace("package:", "").strip()
                    for ln in out_dis.splitlines() if ln.startswith("package:")
                }
                win.after(0, _populate_tree)
                win.after(0, lambda: _log_append(
                    f"Scan complete: {len(self._dbl_installed)} installed, "
                    f"{len(self._dbl_disabled)} disabled.\n"
                ))
                self._stop_prog()
            self._start_prog()
            _t.Thread(target=_do, daemon=True).start()

        self._btn(fb, "🔄 Scan Device", _scan_device, "B.TButton").pack(side="left", padx=(10, 2))

        # ── Auto-Detect Brand button ──────────────────────────────────────────────
        def _auto_detect_brand():
            def _do():
                out, _, _ = self._shell("getprop ro.product.manufacturer 2>/dev/null")
                brand = out.strip().lower()
                mapping = {
                    "samsung": "Samsung Bloat", "google": "Google Bloat",
                    "xiaomi": "Xiaomi/MIUI Bloat", "redmi": "Xiaomi/MIUI Bloat",
                    "poco": "Poco/Redmi Extra", "oneplus": "OnePlus/OxygenOS",
                    "realme": "Realme/ColorOS", "oppo": "Oppo Bloat",
                    "vivo": "iQOO/Vivo Extra", "iqoo": "iQOO/Vivo Extra",
                    "huawei": "Huawei/EMUI", "honor": "Huawei/EMUI",
                    "tecno": "Tecno/HIOS Bloat", "infinix": "Tecno/HIOS Bloat",
                    "motorola": "Motorola/Lenovo Bloat", "lenovo": "Motorola/Lenovo Bloat",
                    "asus": "Asus/ROG Bloat", "sony": "Sony Xperia Bloat",
                    "nokia": "Nokia/HMD Bloat", "zte": "ZTE/Nubia Bloat",
                    "nubia": "ZTE/Nubia Bloat", "meizu": "Meizu/Flyme Bloat",
                }
                matched = next((v for k, v in mapping.items() if k in brand), None)
                def _ui():
                    if matched and matched in cats:
                        _dbl_cat.set(matched)
                        _populate_tree()
                        _log_append(f"Brand detected: {out.strip()} -> {matched}\n")
                    else:
                        _log_append(f"Brand '{out.strip()}' not matched — showing All\n")
                win.after(0, _ui)
            _t.Thread(target=_do, daemon=True).start()
        self._btn(fb, "🔍 Auto-Detect Brand", _auto_detect_brand, "B.TButton").pack(side="left", padx=6)

        # ── Quick Profiles row ────────────────────────────────────────────────────
        prof_frame = tk.Frame(win, bg="#0a0a18", pady=3)
        prof_frame.pack(fill="x", padx=8)
        tk.Label(prof_frame, text="Quick Profiles:", bg="#0a0a18", fg=SUBTEXT, font=FONT_SM).pack(side="left", padx=6)

        def _apply_profile(brand_cat):
            _dbl_cat.set(brand_cat)
            _populate_tree()
            win.after(100, lambda: [
                tv.selection_add(iid)
                for iid in tv.get_children()
                if tv.set(iid, "Risk") == "SAFE"
            ])

        profiles = [
            ("Samsung Minimal", "Samsung Bloat"),
            ("MIUI Clean",      "Xiaomi/MIUI Bloat"),
            ("Tecno Clean",     "Tecno/HIOS Bloat"),
            ("Google Minimal",  "Google Bloat"),
            ("No Adware",       "Adware/Preinstalled Apps"),
            ("No Facebook",     "Facebook/Meta Full"),
        ]
        for label, cat in profiles:
            self._btn(prof_frame, label, lambda c=cat: _apply_profile(c), "TButton").pack(side="left", padx=2)

        # ── Check Status button ───────────────────────────────────────────────────
        def _check_status():
            sels = tv.selection()
            if not sels:
                messagebox.showwarning("⚠", "Select packages first!", parent=win)
                return
            def _do():
                win.after(0, lambda: _log_append(f"Checking status of {len(sels)} package(s)...\n"))
                out_all, _, _ = self._shell("pm list packages 2>/dev/null")
                out_dis, _, _ = self._shell("pm list packages -d 2>/dev/null")
                installed = {ln.replace("package:", "").strip()
                             for ln in out_all.splitlines() if ln.startswith("package:")}
                disabled  = {ln.replace("package:", "").strip()
                             for ln in out_dis.splitlines() if ln.startswith("package:")}
                self._dbl_installed = installed
                self._dbl_disabled  = disabled
                for pkg in sels:
                    if pkg in disabled:
                        status, tag = "Disabled",  "disabled"
                    elif pkg in installed:
                        status, tag = "Installed", "installed"
                    else:
                        status, tag = "Not Found", "notfound"
                    win.after(0, lambda p=pkg, s=status, tg=tag: (
                        tv.set(p, "Status", s),
                        tv.item(p, tags=(tg,))
                    ))
                    win.after(0, lambda p=pkg, s=status: _log_append(f"  {p}: {s}\n"))
                self._stop_prog()
            self._start_prog()
            _t.Thread(target=_do, daemon=True).start()

        # ── Log panel ─────────────────────────────────────────────────────────────
        log_frame = tk.Frame(win, bg=BG3, height=130)
        log_frame.pack(fill="x", padx=6, pady=(4, 0))
        log_frame.pack_propagate(False)
        tk.Label(log_frame, text="Log", bg=BG3, fg=SUBTEXT, font=FONT_SM).pack(anchor="w", padx=4)
        log_box = _st.ScrolledText(log_frame, bg="#07070f", fg=TEXT, font=("Consolas", 8),
                                   state="disabled", height=7, wrap="word")
        log_box.pack(fill="both", expand=True, padx=4, pady=(0, 4))

        def _log_append(msg):
            log_box.configure(state="normal")
            log_box.insert("end", msg)
            log_box.configure(state="disabled")
            log_box.see("end")

        # ── Action bar ────────────────────────────────────────────────────────────
        ab2 = tk.Frame(win, bg=BG3, pady=5)
        ab2.pack(fill="x", padx=6, pady=(2, 6))

        def _get_selected_pkgs():
            sels = tv.selection()
            if not sels:
                messagebox.showwarning("⚠", "Select packages first!", parent=win)
                return None
            return list(sels)

        def _make_restore_script(pkgs, action):
            """Generate a shell restore script on Desktop and return its path."""
            ts = _dt.datetime.now().strftime("%Y%m%d_%H%M%S")
            desktop = os.path.join(os.path.expanduser("~"), "Desktop")
            if not os.path.isdir(desktop):
                desktop = os.path.expanduser("~")
            path = os.path.join(desktop, f"debloat_restore_{ts}.sh")
            lines = ["#!/bin/sh", f"# Restore script generated by MegaADB Debloater on {ts}", ""]
            for p in pkgs:
                if action == "Disable":
                    lines.append(f"adb shell pm enable {p}")
                else:
                    lines.append(f"adb shell pm install-existing {p}")
            lines.append("")
            try:
                with open(path, "w") as f:
                    f.write("\n".join(lines))
                return path
            except Exception:
                return None

        def _debloat_action(action):
            pkgs = _get_selected_pkgs()
            if not pkgs:
                return

            # Warn if any RISKY package is in selection
            risky = [p for p in pkgs if tv.set(p, "Risk") == "RISKY"]
            if risky:
                if not messagebox.askyesno(
                    "⚠ RISKY Packages!",
                    f"{len(risky)} RISKY package(s) selected:\n\n" +
                    "\n".join(risky[:5]) + ("\n..." if len(risky) > 5 else "") +
                    "\n\nThese may break system functionality. Continue anyway?",
                    parent=win
                ):
                    return

            if not messagebox.askyesno(
                f"Confirm {action}",
                f"{action} {len(pkgs)} package(s)?\n\n" +
                "\n".join(pkgs[:10]) + ("\n..." if len(pkgs) > 10 else ""),
                parent=win
            ):
                return

            # Backup / restore script offer
            restore_path = None
            if messagebox.askyesno(
                "💾 Create Restore Script?",
                "Generate a shell script to undo this action? (Recommended)\n"
                "It will be saved to your Desktop.",
                parent=win
            ):
                restore_path = _make_restore_script(pkgs, action)
                if restore_path:
                    _log_append(f"Restore script: {restore_path}\n")
                else:
                    _log_append("Warning: could not write restore script.\n")

            # Offer ADB backup
            do_backup = messagebox.askyesno("💾 Backup first?",
                f"Create ADB backup of {len(pkgs)} package(s) before {action}?\n(Recommended — allows restore later)",
                parent=win)
            backup_dir = None
            if do_backup:
                backup_dir = filedialog.askdirectory(title="Save backups to folder", parent=win)

            def _do():
                self._start_prog()
                ok_count = err_count = 0
                for p in pkgs:
                    if backup_dir:
                        self._adb(["backup", "-apk", "-f",
                                   os.path.join(backup_dir, f"{p}.ab"), p], timeout=60)
                    if action == "Disable":
                        out, _, _ = self._shell(f"pm disable-user --user 0 {p} 2>&1")
                    elif action == "Uninstall (user)":
                        out, _, _ = self._shell(f"pm uninstall --user 0 {p} 2>&1")
                    elif action == "Uninstall (system)":
                        out, _, _ = self._shell(f"pm uninstall {p} 2>&1")
                    else:  # Enable
                        out, _, _ = self._shell(f"pm enable {p} 2>&1")
                    success = ("Success" in out or "disabled" in out.lower() or
                               "enabled" in out.lower() or "Deleted" in out)
                    icon = "OK" if success else "FAIL"
                    ok_count   += 1 if success else 0
                    err_count  += 0 if success else 1
                    line = f"[{icon}] {p}: {out.strip()}\n"
                    win.after(0, lambda l=line: _log_append(l))
                    # Update row status live
                    if success and action == "Disable":
                        win.after(0, lambda p=p: (tv.set(p, "Status", "Disabled"),
                                                   tv.item(p, tags=("disabled",))))
                    elif success and action in ("Uninstall (user)", "Uninstall (system)"):
                        win.after(0, lambda p=p: (tv.set(p, "Status", "Not Found"),
                                                   tv.item(p, tags=("notfound",))))
                    elif success and action == "Enable":
                        win.after(0, lambda p=p: (tv.set(p, "Status", "Installed"),
                                                   tv.item(p, tags=("installed",))))
                summary = f"Done: {ok_count} succeeded, {err_count} failed.\n"
                win.after(0, lambda: _log_append(summary))
                self._stop_prog()

            _t.Thread(target=_do, daemon=True).start()

        def _export_disabled():
            path = filedialog.asksaveasfilename(
                parent=win, defaultextension=".txt",
                initialfile="disabled_packages.txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                title="Export Disabled Packages"
            )
            if not path:
                return
            disabled_rows = [iid for iid in tv.get_children()
                             if tv.set(iid, "Status") == "Disabled"]
            if not disabled_rows:
                messagebox.showinfo("Info", "No disabled packages in current view.", parent=win)
                return
            try:
                with open(path, "w") as f:
                    for iid in disabled_rows:
                        f.write(iid + "\n")
                _log_append(f"Exported {len(disabled_rows)} disabled packages to {path}\n")
            except Exception as exc:
                messagebox.showerror("Error", str(exc), parent=win)

        def _import_packages():
            path = filedialog.askopenfilename(
                parent=win,
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                title="Import Package List (one per line)"
            )
            if not path:
                return
            try:
                with open(path) as f:
                    raw = [ln.strip() for ln in f if ln.strip() and not ln.startswith("#")]
            except Exception as exc:
                messagebox.showerror("Error", str(exc), parent=win)
                return
            added = 0
            for pkg in raw:
                if tv.exists(pkg):
                    continue
                status, stag = _status_tag(pkg)
                tv.insert("", "end", iid=pkg,
                          values=(pkg, "Custom", status, "CAUTION"), tags=(stag,))
                added += 1
            _log_append(f"Imported {added} new packages from {os.path.basename(path)}\n")

        # Place action buttons
        btn_defs = [
            ("🔒 Disable (Safe)",     lambda: _debloat_action("Disable"),             "O.TButton"),
            ("🗑 Uninstall (User)",   lambda: _debloat_action("Uninstall (user)"),    "R.TButton"),
            ("💥 Uninstall (System)", lambda: _debloat_action("Uninstall (system)"),  "R.TButton"),
            ("🔓 Re-enable",          lambda: _debloat_action("Enable"),               "G.TButton"),
            ("📊 Check Status",       _check_status,                                   "B.TButton"),
            ("📤 Export Disabled",    _export_disabled,                                "TButton"),
            ("📥 Import List",        _import_packages,                                "TButton"),
        ]
        for lbl, cmd, sty in btn_defs:
            self._btn(ab2, lbl, cmd, sty).pack(side="left", padx=2)

        # Initial background scan (non-blocking, silently populate status)
        _t.Thread(target=_scan_device, daemon=True).start()
