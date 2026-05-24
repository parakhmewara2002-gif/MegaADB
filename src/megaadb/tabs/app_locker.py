"""App Locker tab — enable/disable apps + brand-specific bloatware remover.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import threading
import tkinter as tk
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, GREEN, SUCCESS, TEXT,
    FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class AppLockerTabMixin(TabMixinBase):
    """Adds the '🔐 App Locker' tab to MegaADB."""

    BLOATWARE_DB = {
        "Samsung":[("com.samsung.android.bixby.agent","Bixby","Safe"),
                   ("com.samsung.android.game.gamehome","Game Launcher","Safe"),
                   ("com.samsung.android.rubin.app","Samsung Rubin","Safe")],
        "Xiaomi": [("com.miui.analytics","MIUI Analytics","Safe"),
                   ("com.xiaomi.mipicks","GetApps","Safe"),
                   ("com.miui.msa.global","Ad Service","Safe")],
        "OnePlus":[("net.oneplus.odm","OPDeviceManager","Caution"),
                   ("com.oneplus.brickmode","Brick Mode","Safe")],
        "Google": [("com.google.android.videos","Google Movies","Safe"),
                   ("com.google.android.music","Google Music","Safe")],
        "OPPO":   [("com.coloros.alarmclock","OPPO Alarm","Safe")],
    }

    def _tab_app_locker(self):
        frame=ttk.Frame(self.nb,style="Dark.TFrame"); self.nb.add(frame,text="🔐 App Locker")
        tk.Label(frame,text="🔐 App Locker & Bloatware Remover",bg=BG,fg=GREEN,font=FONT_BIG).pack(pady=(8,4))
        nb2=ttk.Notebook(frame); nb2.pack(fill="both",expand=True,padx=6,pady=4)
        f1=ttk.Frame(nb2); nb2.add(f1,text="🔛 Enable/Disable")
        c1=tk.Frame(f1,bg=BG3,pady=4); c1.pack(fill="x",padx=6)
        for txt,cmd,sty in [("📋 Load Apps",self._locker_load,"B.TButton"),
                             ("🔒 Disable",self._locker_disable,"R.TButton"),
                             ("🔓 Enable",self._locker_enable,"G.TButton")]:
            self._btn(c1,txt,cmd,sty).pack(side="left",padx=4)
        tf,self.locker_tree=self._make_tree(f1,["Package","Status","Type"],[280,100,100],height=12)
        tf.pack(fill="both",expand=True,padx=6)
        f2=ttk.Frame(nb2); nb2.add(f2,text="🗑 Bloatware")
        br=tk.Frame(f2,bg=BG3,pady=4); br.pack(fill="x",padx=6)
        tk.Label(br,text="Brand:",bg=BG3,fg=TEXT,font=FONT_B).pack(side="left",padx=6)
        self.bloat_brand_var=tk.StringVar(value="Samsung")
        ttk.Combobox(br,textvariable=self.bloat_brand_var,
                     values=["Samsung","Xiaomi","OnePlus","OPPO","Google"],
                     state="readonly",width=12).pack(side="left",padx=4)
        for txt,cmd,sty in [("📋 Load List",self._bloat_load,"B.TButton"),
                             ("🗑 Remove",self._bloat_remove,"R.TButton"),
                             ("🔄 Restore",self._bloat_restore,"G.TButton")]:
            self._btn(br,txt,cmd,sty).pack(side="left",padx=4)
        tf2,self.bloat_tree=self._make_tree(f2,["Package","Description","Risk"],[220,200,80],height=10)
        tf2.pack(fill="both",expand=True,padx=6)
        lf,self.locker_log=self._log_widget(frame); lf.pack(fill="x",padx=6,pady=4)

    def _locker_load(self):
        def _do():
            self._start_prog()
            out,_,_=self._adb(["shell","pm list packages -e 2>/dev/null"],timeout=20)
            enabled={l.replace("package:","").strip() for l in out.splitlines() if l.strip()}
            out2,_,_=self._adb(["shell","pm list packages -d 2>/dev/null"],timeout=20)
            disabled={l.replace("package:","").strip() for l in out2.splitlines() if l.strip()}
            out3,_,_=self._adb(["shell","pm list packages -s 2>/dev/null"],timeout=20)
            system={l.replace("package:","").strip() for l in out3.splitlines() if l.strip()}
            rows=[]
            for pkg in sorted(enabled|disabled):
                status="✅ Enabled" if pkg in enabled else "🔴 Disabled"
                ptype="System" if pkg in system else "User"
                rows.append((pkg,status,ptype))
            def _update():
                self.locker_tree.delete(*self.locker_tree.get_children())
                for row in rows:
                    self.locker_tree.insert("","end",values=row)
            self.root.after(0,_update)
            self._log(self.locker_log,f"✅ {len(enabled)} enabled + {len(disabled)} disabled\n",SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do,daemon=True).start()

    def _locker_disable(self):
        if self.safe_mode.get(): messagebox.showwarning("🛡","Safe Mode ON"); return
        sel=self.locker_tree.selection()
        if not sel: return
        pkgs=[self.locker_tree.item(s)["values"][0] for s in sel]
        if not messagebox.askyesno("🔒",f"Disable {len(pkgs)} apps?"): return
        def _do():
            for pkg in pkgs:
                out,_,_=self._adb(["shell",f"pm disable-user --user 0 {pkg}"],timeout=15)
                self._log(self.locker_log,f"🔒 {pkg}: {out.strip()}\n")
            self.root.after(0, self._locker_load)
        threading.Thread(target=_do,daemon=True).start()

    def _locker_enable(self):
        sel=self.locker_tree.selection()
        if not sel: return
        pkgs=[self.locker_tree.item(s)["values"][0] for s in sel]
        def _do():
            for pkg in pkgs:
                out,_,_=self._adb(["shell",f"pm enable {pkg}"],timeout=15)
                self._log(self.locker_log,f"🔓 {pkg}: {out.strip()}\n")
            self.root.after(0, self._locker_load)
        threading.Thread(target=_do,daemon=True).start()

    def _bloat_load(self):
        brand=self.bloat_brand_var.get()
        self.bloat_tree.delete(*self.bloat_tree.get_children())
        for pkg,desc,risk in self.BLOATWARE_DB.get(brand,[]):
            self.bloat_tree.insert("","end",values=(pkg,desc,risk))
        self._log(self.locker_log,f"📋 {brand}: {len(self.BLOATWARE_DB.get(brand,[]))} apps listed\n")

    def _bloat_remove(self):
        if self.safe_mode.get(): messagebox.showwarning("🛡","Safe Mode ON"); return
        sel=self.bloat_tree.selection()
        if not sel: return
        pkgs=[self.bloat_tree.item(s)["values"][0] for s in sel]
        if not messagebox.askyesno("🗑",f"Remove {len(pkgs)} apps?\n⚠️ Reversible (user disable)"): return
        def _do():
            for pkg in pkgs:
                out,_,_=self._adb(["shell",f"pm uninstall --user 0 {pkg}"],timeout=20)
                self._log(self.locker_log,f"🗑 {pkg}: {out.strip()}\n")
        threading.Thread(target=_do,daemon=True).start()

    def _bloat_restore(self):
        sel=self.bloat_tree.selection()
        if not sel: return
        pkgs=[self.bloat_tree.item(s)["values"][0] for s in sel]
        def _do():
            for pkg in pkgs:
                out,_,_=self._adb(["shell",f"pm install-existing {pkg}"],timeout=20)
                self._log(self.locker_log,f"🔄 {pkg}: {out.strip()}\n")
        threading.Thread(target=_do,daemon=True).start()
