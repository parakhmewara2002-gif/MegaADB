"""Root Modules tab — Magisk/LSPosed/KernelSU module manager.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import threading
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, PANEL, BLUE, GREEN, PURPLE, RED, SUBTEXT, YELLOW,
    FONT, FONT_B, FONT_BIG, FONT_SM,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class RootModulesTabMixin(TabMixinBase):
    """Adds the '🪄 Modules' tab to MegaADB."""

    def _tab_root_modules(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🪄 Modules")

        tk.Label(frame, text="🪄 Magisk / LSPosed Modules Manager",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame, text="Requires rooted device (Magisk/KernelSU). Some ops need reboot.",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0,8))

        st = tk.Frame(frame, bg=PANEL,
                      highlightbackground=PURPLE, highlightthickness=1,
                      padx=10, pady=8)
        st.pack(fill="x", padx=10, pady=4)
        self.rm_status = tk.Label(st, text="⏳ Checking root...",
                                   bg=PANEL, fg=YELLOW,
                                   font=("Consolas", 10, "bold"))
        self.rm_status.pack(side="left")
        self._btn(st, "🔄 Refresh",
                  lambda: self._rm_refresh(), "B.TButton").pack(side="right", padx=4)

        mod = tk.Frame(frame, bg=PANEL, padx=10, pady=8)
        mod.pack(fill="x", padx=10, pady=6)
        tk.Label(mod, text="📦 Magisk Modules",
                 bg=PANEL, fg=BLUE, font=FONT_B).pack(anchor="w")

        listf, self.rm_tree = self._make_tree(
            mod, ["ID","Name","Version","Status"],
            widths=[180, 200, 80, 80], height=8)
        listf.pack(fill="x", pady=4)
        self.rm_tree.bind("<Double-1>", lambda e: self._rm_module_info())

        mb = tk.Frame(mod, bg=PANEL)
        mb.pack(fill="x", pady=4)
        self._btn(mb, "📋 Module Info",
                  lambda: self._rm_module_info(), "B.TButton").pack(side="left", padx=2)
        self._btn(mb, "🚫 Disable",
                  lambda: self._rm_disable(), "Y.TButton").pack(side="left", padx=2)
        self._btn(mb, "✅ Enable",
                  lambda: self._rm_enable(), "G.TButton").pack(side="left", padx=2)
        self._btn(mb, "🗑 Remove",
                  lambda: self._rm_remove(), "R.TButton").pack(side="left", padx=2)
        self._btn(mb, "📦 Install ZIP",
                  lambda: self._rm_install_zip(), "P.TButton").pack(side="left", padx=2)
        self._btn(mb, "🔄 Reboot",
                  lambda: self._rm_reboot(), "O.TButton").pack(side="left", padx=2)

        mset = tk.Frame(frame, bg=BG3, pady=4)
        mset.pack(fill="x", padx=10, pady=4)
        tk.Label(mset, text="⚙ Magisk Settings:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(mset, "Zygisk ON",
                  lambda: self._rm_zygisk(True), "G.TButton").pack(side="left", padx=2)
        self._btn(mset, "Zygisk OFF",
                  lambda: self._rm_zygisk(False), "R.TButton").pack(side="left", padx=2)
        self._btn(mset, "DenyList View",
                  lambda: self._rm_denylist_view(), "B.TButton").pack(side="left", padx=2)
        self._btn(mset, "DenyList Add",
                  lambda: self._rm_denylist_add(), "P.TButton").pack(side="left", padx=2)
        self._btn(mset, "Hide Magisk App",
                  lambda: self._rm_hide_magisk(), "Y.TButton").pack(side="left", padx=2)

        lsp = tk.Frame(frame, bg=BG3, pady=4)
        lsp.pack(fill="x", padx=10, pady=4)
        tk.Label(lsp, text="🌀 LSPosed:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(lsp, "📋 LSPosed Status",
                  lambda: self._rm_lsposed_status(), "G.TButton").pack(side="left", padx=2)
        self._btn(lsp, "📦 LSPosed Modules",
                  lambda: self._rm_lsposed_modules(), "B.TButton").pack(side="left", padx=2)
        self._btn(lsp, "📜 LSPosed Logs",
                  lambda: self._rm_lsposed_logs(), "P.TButton").pack(side="left", padx=2)

        lf, self.rm_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

        self._rm_refresh()

    def _rm_refresh(self):
        def _do():
            out, _, _ = self._adb(["shell","su","-c","id"], timeout=8)
            has_root = "uid=0" in out
            mg_v, _, _ = self._adb(["shell","su","-c","magisk -v"], timeout=8)
            ks_v, _, _ = self._adb(["shell","su","-c","ksud -V"], timeout=8) if not mg_v.strip() else ("","","")
            tool = "Magisk " + mg_v.strip().split(":")[0] if mg_v.strip() else \
                   ("KernelSU " + ks_v.strip() if ks_v.strip() else "None")
            def _ui():
                if has_root:
                    self.rm_status.configure(
                        text=f"✅ Root: {tool}", fg=GREEN)
                else:
                    self.rm_status.configure(
                        text="✗ No root detected (or su denied)", fg=RED)
            self.root.after(0, _ui)
            out, _, _ = self._adb(["shell","su","-c","ls /data/adb/modules 2>/dev/null"], timeout=10)
            mods = [m for m in out.split() if m]
            try:
                self.rm_tree.delete(*self.rm_tree.get_children())
            except Exception:
                pass
            for mid in mods:
                pr, _, _ = self._adb(["shell","su","-c", f"cat /data/adb/modules/{mid}/module.prop"], timeout=8)
                name, ver = mid, "?"
                for line in pr.splitlines():
                    if line.startswith("name="):    name = line.split("=",1)[1]
                    if line.startswith("version="): ver  = line.split("=",1)[1]
                disabled, _, _ = self._adb(["shell","su","-c", f"ls /data/adb/modules/{mid}/disable 2>/dev/null"], timeout=5)
                status = "DISABLED" if disabled.strip() else "ENABLED"
                try:
                    self.rm_tree.insert("", "end", values=(mid, name, ver, status))
                except Exception:
                    pass
        threading.Thread(target=_do, daemon=True).start()

    def _rm_get_selected_id(self):
        sel = self.rm_tree.selection()
        if not sel:
            messagebox.showwarning("📦","Select a module first."); return None
        return self.rm_tree.item(sel[0])["values"][0]

    def _rm_module_info(self):
        mid = self._rm_get_selected_id()
        if not mid: return
        def _do():
            pr, _, _ = self._adb(["shell","su","-c", f"cat /data/adb/modules/{mid}/module.prop"], timeout=8)
            self._show_popup(f"📦 {mid} module.prop", pr or "(empty)")
        threading.Thread(target=_do, daemon=True).start()

    def _rm_disable(self):
        mid = self._rm_get_selected_id()
        if not mid: return
        def _do():
            self._adb(["shell","su","-c", f"touch /data/adb/modules/{mid}/disable"], timeout=8)
            self._log(self.rm_log, f"🚫 Disabled {mid} — reboot to apply.\n", YELLOW)
            self._rm_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _rm_enable(self):
        mid = self._rm_get_selected_id()
        if not mid: return
        def _do():
            self._adb(["shell","su","-c", f"rm /data/adb/modules/{mid}/disable"], timeout=8)
            self._log(self.rm_log, f"✅ Enabled {mid} — reboot to apply.\n", GREEN)
            self._rm_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _rm_remove(self):
        mid = self._rm_get_selected_id()
        if not mid: return
        if not messagebox.askyesno("⚠", f"Remove module {mid}?"): return
        def _do():
            self._adb(["shell","su","-c", f"touch /data/adb/modules/{mid}/remove"], timeout=8)
            self._log(self.rm_log, f"🗑 {mid} marked for removal — reboot to delete.\n", RED)
            self._rm_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _rm_install_zip(self):
        f = filedialog.askopenfilename(title="Module ZIP", filetypes=[("ZIP","*.zip")])
        if not f: return
        def _do():
            self._start_prog()
            remote = "/sdcard/_module.zip"
            self._log(self.rm_log, f"📦 Pushing {os.path.basename(f)}...\n", BLUE)
            self._adb(["push", f, remote], timeout=300)
            out, err, _ = self._adb(["shell","su","-c", f"magisk --install-module {remote}"], timeout=120)
            self._log(self.rm_log, (out+err)+"\n")
            self._adb(["shell","rm", remote], timeout=5)
            self._log(self.rm_log, "✅ Install complete — reboot to activate.\n", GREEN)
            self._rm_refresh()
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _rm_reboot(self):
        if not messagebox.askyesno("🔄", "Reboot device now?"): return
        self._adb(["reboot"])
        self._log(self.rm_log, "🔄 Rebooting...\n", YELLOW)

    def _rm_zygisk(self, enable):
        v = "1" if enable else "0"
        def _do():
            out, _, _ = self._adb(["shell","su","-c", f"magisk --sqlite \"REPLACE INTO settings (key,value) VALUES('zygisk',{v});\""], timeout=10)
            self._log(self.rm_log, f"⚙ Zygisk={'ON' if enable else 'OFF'} (reboot needed)\n", GREEN if enable else RED)
        threading.Thread(target=_do, daemon=True).start()

    def _rm_denylist_view(self):
        def _do():
            out, _, _ = self._adb(["shell","su","-c","magisk --denylist ls"], timeout=10)
            self._show_popup("🚫 DenyList", out or "(empty)")
        threading.Thread(target=_do, daemon=True).start()

    def _rm_denylist_add(self):
        pkg = simpledialog.askstring("DenyList","Package to add (e.g. com.bank.app):", parent=self.root)
        if not pkg: return
        def _do():
            out, err, _ = self._adb(["shell","su","-c", f"magisk --denylist add {pkg}"], timeout=10)
            self._log(self.rm_log, (out+err)+"\n", GREEN)
        threading.Thread(target=_do, daemon=True).start()

    def _rm_hide_magisk(self):
        name = simpledialog.askstring("Hide Magisk","New app name (e.g. Calculator):", parent=self.root)
        if not name: return
        if not messagebox.askyesno("⚠", "Repackage Magisk app with new name?\n(triggers reinstall)"): return
        def _do():
            out, _, _ = self._adb(["shell","su","-c", f"magisk --setup-sbin && am start -a com.topjohnwu.magisk.HIDE -e name '{name}'"], timeout=30)
            self._log(self.rm_log, "🙈 Hide request sent. Check Magisk app.\n", BLUE)
        threading.Thread(target=_do, daemon=True).start()

    def _rm_lsposed_status(self):
        def _do():
            out, _, _ = self._adb(["shell","su","-c","ls /data/adb/lspd 2>/dev/null && cat /data/adb/lspd/manager.apk 2>/dev/null | head -c 20"], timeout=10)
            installed = bool(out.strip())
            self._log(self.rm_log, f"🌀 LSPosed: {'INSTALLED' if installed else 'NOT FOUND'}\n",
                      GREEN if installed else RED)
        threading.Thread(target=_do, daemon=True).start()

    def _rm_lsposed_modules(self):
        def _do():
            out, _, _ = self._adb(["shell","su","-c","ls /data/adb/lspd/config/modules.list 2>/dev/null && cat /data/adb/lspd/config/modules.list"], timeout=10)
            self._show_popup("🌀 LSPosed modules", out or "(no list — open LSPosed Manager app)")
        threading.Thread(target=_do, daemon=True).start()

    def _rm_lsposed_logs(self):
        def _do():
            out, _, _ = self._adb(["shell","su","-c","cat /data/adb/lspd/log/all.log 2>/dev/null | tail -200"], timeout=15)
            self._show_popup("🌀 LSPosed logs (tail)", out or "(no logs)")
        threading.Thread(target=_do, daemon=True).start()
