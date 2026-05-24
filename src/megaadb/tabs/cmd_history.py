"""Command History & Favorites tab.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import json
import os
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, PANEL, GREEN, TEXT,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class CmdHistoryTabMixin(TabMixinBase):
    """Adds the '📋 History' tab to MegaADB."""

    def _tab_cmd_history(self):
        frame=ttk.Frame(self.nb,style="Dark.TFrame"); self.nb.add(frame,text="📋 History")
        tk.Label(frame,text="📋 Command History & Favorites",bg=BG,fg=GREEN,font=FONT_BIG).pack(pady=(8,4))
        nb2=ttk.Notebook(frame); nb2.pack(fill="both",expand=True,padx=6,pady=4)
        fh=ttk.Frame(nb2); nb2.add(fh,text="📜 History")
        ch=tk.Frame(fh,bg=BG3,pady=4); ch.pack(fill="x",padx=6)
        for txt,cmd,sty in [("🔄 Refresh",self._hist_refresh,"B.TButton"),
                             ("▶ Run Selected",self._hist_run,"G.TButton"),
                             ("⭐ Favorite",self._hist_fav,"Y.TButton"),
                             ("🗑 Clear",self._hist_clear,"R.TButton")]:
            self._btn(ch,txt,cmd,sty).pack(side="left",padx=4)
        tf,self.hist_tree=self._make_tree(fh,["#","Command","Time","Result"],[40,350,120,100],height=14)
        tf.pack(fill="both",expand=True,padx=6,pady=4)
        ff=ttk.Frame(nb2); nb2.add(ff,text="⭐ Favorites")
        fc=tk.Frame(ff,bg=BG3,pady=4); fc.pack(fill="x",padx=6)
        self.fav_name_var=tk.StringVar(); self.fav_cmd_var=tk.StringVar()
        for lbl,var,w in [("Name:",self.fav_name_var,14),("Command:",self.fav_cmd_var,32)]:
            tk.Label(fc,text=lbl,bg=BG3,fg=TEXT,font=FONT).pack(side="left",padx=4)
            tk.Entry(fc,textvariable=var,bg=PANEL,fg=TEXT,font=FONT,width=w,relief="flat").pack(side="left",padx=2)
        for txt,cmd,sty in [("➕ Add",self._fav_add,"G.TButton"),
                             ("▶ Run",self._fav_run,"B.TButton"),
                             ("🗑 Del",self._fav_del,"R.TButton")]:
            self._btn(fc,txt,cmd,sty).pack(side="left",padx=4)
        tf2,self.fav_tree=self._make_tree(ff,["Name","Command","Category"],[150,300,100],height=10)
        tf2.pack(fill="both",expand=True,padx=6,pady=4)
        lf,self.hist_log=self._log_widget(frame); lf.pack(fill="x",padx=6,pady=4)
        self._load_builtin_favorites()

    def _load_builtin_favorites(self):
        builtin=[("Battery Level","shell dumpsys battery | grep level","Battery"),
                 ("Device Model","shell getprop ro.product.model","Info"),
                 ("Android Version","shell getprop ro.build.version.release","Info"),
                 ("WiFi IP","shell getprop dhcp.wlan0.ipaddress","Network"),
                 ("RAM Info","shell cat /proc/meminfo | grep Mem","System"),
                 ("Storage Info","shell df -h /data","Storage"),
                 ("Running Procs","shell ps -A | head -20","System"),
                 ("CPU Freq","shell cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq","CPU"),
                 ("Temperature","shell dumpsys battery | grep temperature","Thermal"),
                 ("Clear RAM","shell am kill-all","Action"),
                 ("Screenshot","shell screencap -p /sdcard/ss.png","Action"),
                 ("Screen Off","shell input keyevent 26","Display"),
                 ("Wakeup","shell input keyevent 224","Display"),
                 ("Enable WiFi","shell svc wifi enable","Network"),
                 ("Disable WiFi","shell svc wifi disable","Network")]
        self.cmd_favorites=[{"name":n,"cmd":c,"cat":cat} for n,c,cat in builtin]
        self._fav_refresh()

    def _hist_refresh(self):
        self.hist_tree.delete(*self.hist_tree.get_children())
        hf=os.path.join(_project_root(),".megaadb_cmd_history")
        if os.path.exists(hf):
            try:
                with open(hf, encoding="utf-8") as f: history=json.load(f)
                for i,item in enumerate(reversed(history[-200:]),1):
                    self.hist_tree.insert("","end",values=(i,item.get("cmd",""),
                                          item.get("time",""),item.get("result","")[:40]))
            except Exception: pass

    def _hist_run(self):
        sel=self.hist_tree.selection()
        if not sel: return
        cmd=str(self.hist_tree.item(sel[0])["values"][1])
        parts=cmd.split(" ",1)
        def _do():
            out,err,_=self._adb(parts,timeout=30)
            self._log(self.hist_log,(out or err or "done")+"\n")
        threading.Thread(target=_do,daemon=True).start()

    def _hist_fav(self):
        sel=self.hist_tree.selection()
        if not sel: return
        cmd=str(self.hist_tree.item(sel[0])["values"][1])
        name=simpledialog.askstring("⭐","Name for favorite:", parent=self.root)
        if name:
            self.cmd_favorites.append({"name":name,"cmd":cmd,"cat":"Custom"})
            self._fav_refresh()

    def _hist_clear(self):
        if not messagebox.askyesno("🗑","Clear all history?"): return
        hf=os.path.join(_project_root(),".megaadb_cmd_history")
        try: os.remove(hf)
        except Exception: pass
        self.hist_tree.delete(*self.hist_tree.get_children())

    def _fav_add(self):
        name=self.fav_name_var.get().strip(); cmd=self.fav_cmd_var.get().strip()
        if not name or not cmd: messagebox.showwarning("⚠️","Name aur Command fill karo!"); return
        self.cmd_favorites.append({"name":name,"cmd":cmd,"cat":"Custom"})
        self._fav_refresh(); self.fav_name_var.set(""); self.fav_cmd_var.set("")

    def _fav_run(self):
        sel=self.fav_tree.selection()
        if not sel: return
        cmd=str(self.fav_tree.item(sel[0])["values"][1]); parts=cmd.split(" ",1)
        def _do():
            out,err,_=self._adb(parts,timeout=30)
            self._log(self.hist_log,(out or err or "done")+"\n")
        threading.Thread(target=_do,daemon=True).start()

    def _fav_del(self):
        sel=self.fav_tree.selection()
        if not sel: return
        name=self.fav_tree.item(sel[0])["values"][0]
        self.cmd_favorites=[f for f in self.cmd_favorites if f["name"]!=name]
        self._fav_refresh()

    def _fav_refresh(self):
        if hasattr(self,"fav_tree"):
            self.fav_tree.delete(*self.fav_tree.get_children())
            for f in self.cmd_favorites:
                self.fav_tree.insert("","end",values=(f["name"],f["cmd"],f.get("cat","Custom")))
