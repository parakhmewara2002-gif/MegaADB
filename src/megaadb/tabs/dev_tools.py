"""Dev Tools tab — ADB builder + Intent launcher + ContentProvider + SQLite + SharedPrefs.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import json
import os
import sqlite3
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, ENTRY_BG, PANEL, BLUE, GREEN, RED, SUBTEXT, TEXT,
    FONT, FONT_B, FONT_BIG, FONT_SM,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class DevToolsTabMixin(TabMixinBase):
    """Adds the '🧰 Dev Tools' tab to MegaADB."""

    def _tab_dev_tools(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🧰 Dev Tools")

        tk.Label(frame, text="🧰 Developer Tools — Build / Inspect / Modify",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))

        sub_nb = ttk.Notebook(frame)
        sub_nb.pack(fill="both", expand=True, padx=8, pady=6)

        # ── 1) Visual ADB command builder
        f1 = ttk.Frame(sub_nb, style="Dark.TFrame"); sub_nb.add(f1, text="🔧 ADB Builder")
        tk.Label(f1, text="Build ADB commands visually — preview live, run with one click",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=6)

        builder = tk.Frame(f1, bg=PANEL, padx=10, pady=8)
        builder.pack(fill="x", padx=10, pady=4)

        self.dt_adb_action = tk.StringVar(value="shell")
        self.dt_adb_target = tk.StringVar(value="")
        self.dt_adb_args   = tk.StringVar(value="getprop ro.build.version.release")

        row1 = tk.Frame(builder, bg=PANEL); row1.pack(fill="x", pady=2)
        tk.Label(row1, text="Action:", bg=PANEL, fg=TEXT, font=FONT, width=10, anchor="w").pack(side="left")
        ttk.Combobox(row1, textvariable=self.dt_adb_action, width=14, state="readonly",
            values=["shell","push","pull","install","uninstall","reboot","logcat",
                    "forward","reverse","wait-for-device","root","unroot","tcpip"]).pack(side="left", padx=4)
        tk.Label(row1, text="Device serial (optional):", bg=PANEL, fg=TEXT,
                 font=FONT).pack(side="left", padx=(12,4))
        tk.Entry(row1, textvariable=self.dt_adb_target, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=22).pack(side="left")

        row2 = tk.Frame(builder, bg=PANEL); row2.pack(fill="x", pady=4)
        tk.Label(row2, text="Args:", bg=PANEL, fg=TEXT, font=FONT, width=10,
                 anchor="w").pack(side="left")
        tk.Entry(row2, textvariable=self.dt_adb_args, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=80).pack(side="left", fill="x", expand=True, padx=4)

        self.dt_adb_preview_var = tk.StringVar(value="")
        tk.Label(builder, text="Preview:",
                 bg=PANEL, fg=BLUE, font=FONT_B).pack(anchor="w", pady=(8,2))
        tk.Label(builder, textvariable=self.dt_adb_preview_var,
                 bg=ENTRY_BG, fg=GREEN, font=("Consolas",9),
                 anchor="w", justify="left", padx=8, pady=4,
                 wraplength=900).pack(fill="x")
        for v in (self.dt_adb_action, self.dt_adb_target, self.dt_adb_args):
            v.trace_add("write", lambda *_: self._dt_adb_preview())
        self._dt_adb_preview()

        bbtn = tk.Frame(builder, bg=PANEL); bbtn.pack(fill="x", pady=8)
        self._btn(bbtn, "▶ Run", lambda: self._dt_adb_run(), "G.TButton").pack(side="left", padx=2)
        self._btn(bbtn, "📋 Copy", lambda: self._dt_adb_copy(), "B.TButton").pack(side="left", padx=2)
        self._btn(bbtn, "💾 Save as Snippet", lambda: self._dt_adb_save(), "P.TButton").pack(side="left", padx=2)
        self._btn(bbtn, "📂 Load Snippets", lambda: self._dt_adb_load(), "Y.TButton").pack(side="left", padx=2)

        lf1, self.dt_adb_log = self._log_widget(f1); lf1.pack(fill="both", expand=True, padx=10, pady=6)

        # ── 2) Intent launcher
        f2 = ttk.Frame(sub_nb, style="Dark.TFrame"); sub_nb.add(f2, text="📣 Intent Launcher")
        tk.Label(f2, text="Launch any Android intent — common templates included",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=6)

        itool = tk.Frame(f2, bg=PANEL, padx=10, pady=8); itool.pack(fill="x", padx=10, pady=4)
        self.dt_int_action = tk.StringVar(value="android.intent.action.VIEW")
        self.dt_int_data   = tk.StringVar(value="https://google.com")
        self.dt_int_mime   = tk.StringVar(value="")
        self.dt_int_comp   = tk.StringVar(value="")
        self.dt_int_extra  = tk.StringVar(value="")

        templates = {
            "Open URL":          ("android.intent.action.VIEW", "https://google.com", "", "", ""),
            "Open Settings":     ("android.settings.SETTINGS", "", "", "", ""),
            "Open WiFi":         ("android.settings.WIFI_SETTINGS", "", "", "", ""),
            "Open Dev Options":  ("android.settings.APPLICATION_DEVELOPMENT_SETTINGS", "", "", "", ""),
            "Camera":            ("android.media.action.STILL_IMAGE_CAMERA", "", "", "", ""),
            "Dialer":            ("android.intent.action.DIAL", "tel:1234567890", "", "", ""),
            "Send SMS":          ("android.intent.action.SENDTO", "smsto:1234567890", "", "", "sms_body:s:Hello"),
            "Share text":        ("android.intent.action.SEND", "", "text/plain", "", "android.intent.extra.TEXT:s:HelloWorld"),
            "Launch App":        ("android.intent.action.MAIN", "", "", "com.android.calculator2/.Calculator", ""),
        }
        trow = tk.Frame(itool, bg=PANEL); trow.pack(fill="x", pady=2)
        tk.Label(trow, text="Template:", bg=PANEL, fg=BLUE, font=FONT_B).pack(side="left", padx=4)
        tvar = tk.StringVar()
        tcb = ttk.Combobox(trow, textvariable=tvar, values=list(templates.keys()), state="readonly", width=22)
        tcb.pack(side="left", padx=4)
        def _apply_template(*_):
            t = tvar.get()
            if t in templates:
                a,d,m,c,e = templates[t]
                self.dt_int_action.set(a); self.dt_int_data.set(d)
                self.dt_int_mime.set(m); self.dt_int_comp.set(c); self.dt_int_extra.set(e)
        tvar.trace_add("write", _apply_template)

        for label, var in (("Action", self.dt_int_action), ("Data URI", self.dt_int_data),
                            ("MIME type", self.dt_int_mime), ("Component", self.dt_int_comp),
                            ("Extras (key:type:value, comma-sep)", self.dt_int_extra)):
            r = tk.Frame(itool, bg=PANEL); r.pack(fill="x", pady=2)
            tk.Label(r, text=f"{label}:", bg=PANEL, fg=TEXT, font=FONT,
                     width=30, anchor="w").pack(side="left")
            tk.Entry(r, textvariable=var, bg=ENTRY_BG, fg=TEXT, font=FONT,
                     width=70).pack(side="left", fill="x", expand=True)

        ibtn = tk.Frame(itool, bg=PANEL); ibtn.pack(fill="x", pady=6)
        self._btn(ibtn, "📣 Launch (am start)",
                  lambda: self._dt_int_run("start"), "G.TButton").pack(side="left", padx=2)
        self._btn(ibtn, "📡 Broadcast (am broadcast)",
                  lambda: self._dt_int_run("broadcast"), "B.TButton").pack(side="left", padx=2)
        self._btn(ibtn, "⚙ Service (am startservice)",
                  lambda: self._dt_int_run("startservice"), "P.TButton").pack(side="left", padx=2)

        lf2, self.dt_int_log = self._log_widget(f2); lf2.pack(fill="both", expand=True, padx=10, pady=6)

        # ── 3) ContentProvider browser
        f3 = ttk.Frame(sub_nb, style="Dark.TFrame"); sub_nb.add(f3, text="🗃 ContentProvider")
        tk.Label(f3, text="Query any content:// URI — common URIs included",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=6)

        cp = tk.Frame(f3, bg=PANEL, padx=10, pady=8); cp.pack(fill="x", padx=10, pady=4)
        self.dt_cp_uri  = tk.StringVar(value="content://settings/system")
        self.dt_cp_proj = tk.StringVar(value="")
        self.dt_cp_where= tk.StringVar(value="")

        common_uris = [
            "content://settings/system", "content://settings/secure", "content://settings/global",
            "content://contacts/phones", "content://call_log/calls",
            "content://sms/inbox", "content://sms/sent",
            "content://media/external/images/media", "content://media/external/audio/media",
            "content://browser/bookmarks",
            "content://com.android.calendar/events",
        ]
        row = tk.Frame(cp, bg=PANEL); row.pack(fill="x", pady=2)
        tk.Label(row, text="URI:", bg=PANEL, fg=TEXT, font=FONT, width=10,
                 anchor="w").pack(side="left")
        ttk.Combobox(row, textvariable=self.dt_cp_uri, values=common_uris, width=70).pack(side="left", fill="x", expand=True)
        for label, var in (("Projection (col1:col2)", self.dt_cp_proj),
                            ("Where (key=val)",        self.dt_cp_where)):
            r = tk.Frame(cp, bg=PANEL); r.pack(fill="x", pady=2)
            tk.Label(r, text=f"{label}:", bg=PANEL, fg=TEXT, font=FONT, width=22,
                     anchor="w").pack(side="left")
            tk.Entry(r, textvariable=var, bg=ENTRY_BG, fg=TEXT, font=FONT,
                     width=70).pack(side="left", fill="x", expand=True)

        cpb = tk.Frame(cp, bg=PANEL); cpb.pack(fill="x", pady=4)
        self._btn(cpb, "🔍 Query",
                  lambda: self._dt_cp_query(), "G.TButton").pack(side="left", padx=2)
        self._btn(cpb, "➕ Insert",
                  lambda: self._dt_cp_insert(), "B.TButton").pack(side="left", padx=2)
        self._btn(cpb, "🗑 Delete",
                  lambda: self._dt_cp_delete(), "R.TButton").pack(side="left", padx=2)

        lf3, self.dt_cp_log = self._log_widget(f3); lf3.pack(fill="both", expand=True, padx=10, pady=6)

        # ── 4) SQLite viewer
        f4 = ttk.Frame(sub_nb, style="Dark.TFrame"); sub_nb.add(f4, text="🗄 SQLite Viewer")
        tk.Label(f4, text="Pull app DB → run queries — needs root for /data paths",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=6)

        sq = tk.Frame(f4, bg=PANEL, padx=10, pady=8); sq.pack(fill="x", padx=10, pady=4)
        self.dt_sq_db    = tk.StringVar(value="")
        self.dt_sq_query = tk.StringVar(value="SELECT name FROM sqlite_master WHERE type='table';")

        srow = tk.Frame(sq, bg=PANEL); srow.pack(fill="x", pady=2)
        tk.Label(srow, text="Local DB:", bg=PANEL, fg=TEXT, font=FONT, width=12).pack(side="left")
        tk.Entry(srow, textvariable=self.dt_sq_db, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=50).pack(side="left", padx=4, fill="x", expand=True)
        self._btn(srow, "Browse",
                  lambda: self._dt_sq_browse(), "B.TButton").pack(side="left", padx=2)
        self._btn(srow, "Pull from device",
                  lambda: self._dt_sq_pull(), "P.TButton").pack(side="left", padx=2)

        qrow = tk.Frame(sq, bg=PANEL); qrow.pack(fill="x", pady=4)
        tk.Label(qrow, text="SQL:", bg=PANEL, fg=TEXT, font=FONT, width=12,
                 anchor="nw").pack(side="left")
        tk.Entry(qrow, textvariable=self.dt_sq_query, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=80).pack(side="left", fill="x", expand=True, padx=4)
        self._btn(qrow, "▶ Run",
                  lambda: self._dt_sq_run(), "G.TButton").pack(side="left", padx=2)

        lf4, self.dt_sq_log = self._log_widget(f4); lf4.pack(fill="both", expand=True, padx=10, pady=6)

        # ── 5) SharedPreferences editor
        f5 = ttk.Frame(sub_nb, style="Dark.TFrame"); sub_nb.add(f5, text="⚙ SharedPrefs")
        tk.Label(f5, text="Edit SharedPreferences XML — pull, edit, push back. Needs root.",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=6)

        sp = tk.Frame(f5, bg=PANEL, padx=10, pady=8); sp.pack(fill="x", padx=10, pady=4)
        self.dt_sp_pkg = tk.StringVar(value="com.android.calculator2")
        self.dt_sp_file= tk.StringVar(value="")

        row = tk.Frame(sp, bg=PANEL); row.pack(fill="x", pady=2)
        tk.Label(row, text="Package:", bg=PANEL, fg=TEXT, font=FONT, width=12).pack(side="left")
        tk.Entry(row, textvariable=self.dt_sp_pkg, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=40).pack(side="left", padx=4)
        self._btn(row, "📂 List prefs files",
                  lambda: self._dt_sp_list(), "B.TButton").pack(side="left", padx=2)

        sb = tk.Frame(sp, bg=PANEL); sb.pack(fill="x", pady=4)
        tk.Label(sb, text="File:", bg=PANEL, fg=TEXT, font=FONT, width=12).pack(side="left")
        tk.Entry(sb, textvariable=self.dt_sp_file, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=40).pack(side="left", padx=4)
        self._btn(sb, "📥 Pull & Edit",
                  lambda: self._dt_sp_pull(), "G.TButton").pack(side="left", padx=2)

        lf5, self.dt_sp_log = self._log_widget(f5); lf5.pack(fill="both", expand=True, padx=10, pady=6)

    def _dt_adb_preview(self):
        action = self.dt_adb_action.get()
        target = self.dt_adb_target.get().strip()
        args = self.dt_adb_args.get()
        parts = ["adb"]
        if target: parts += ["-s", target]
        parts += [action]
        if args: parts += [args]
        self.dt_adb_preview_var.set(" ".join(parts))

    def _dt_adb_run(self):
        action = self.dt_adb_action.get()
        target = self.dt_adb_target.get().strip()
        args = self.dt_adb_args.get().strip()
        cmd = []
        if target: cmd += ["-s", target]
        cmd += [action]
        if args: cmd += args.split()
        def _do():
            self._start_prog()
            out, err, rc = self._adb(cmd, timeout=60)
            self._log(self.dt_adb_log, f"▶ {self.dt_adb_preview_var.get()}\n", BLUE)
            self._log(self.dt_adb_log, (out or err or "(no output)") + "\n")
            self._log(self.dt_adb_log, f"  rc={rc}\n", GREEN if rc == 0 else RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _dt_adb_copy(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.dt_adb_preview_var.get())
        messagebox.showinfo("📋","Copied.")

    def _dt_snippets_path(self):
        return os.path.join(_project_root(), ".adb_snippets.json")

    def _dt_adb_save(self):
        name = simpledialog.askstring("Save snippet","Snippet name:", parent=self.root)
        if not name: return
        p = self._dt_snippets_path()
        try:
            data = {}
            if os.path.exists(p):
                with open(p, encoding="utf-8") as f: data = json.load(f)
            data[name] = self.dt_adb_preview_var.get()
            with open(p, "w", encoding="utf-8") as f: json.dump(data, f, indent=2)
            self._log(self.dt_adb_log, f"💾 Saved snippet '{name}'\n", GREEN)
        except Exception as e:
            messagebox.showerror("❌", str(e))

    def _dt_adb_load(self):
        p = self._dt_snippets_path()
        if not os.path.exists(p):
            messagebox.showinfo("📂","No snippets saved yet.")
            return
        try:
            with open(p, encoding="utf-8") as f: data = json.load(f)
        except Exception as e:
            messagebox.showerror("❌", str(e)); return
        d = tk.Toplevel(self.root); d.title("Snippets"); d.geometry("500x400"); d.configure(bg=BG)
        lb = tk.Listbox(d, bg=ENTRY_BG, fg=TEXT, font=("Consolas",9))
        lb.pack(fill="both", expand=True, padx=8, pady=8)
        for name, cmd in data.items():
            lb.insert("end", f"{name}  —  {cmd}")
        def _pick(_=None):
            sel = lb.curselection()
            if not sel: return
            name = list(data.keys())[sel[0]]
            cmd = data[name]
            parts = cmd.split()
            if parts and parts[0] == "adb": parts = parts[1:]
            if len(parts) >= 2 and parts[0] == "-s":
                self.dt_adb_target.set(parts[1]); parts = parts[2:]
            if parts:
                self.dt_adb_action.set(parts[0]); self.dt_adb_args.set(" ".join(parts[1:]))
            d.destroy()
        lb.bind("<Double-1>", _pick)

    def _dt_int_run(self, kind):
        args = ["shell","am",kind,"-a",self.dt_int_action.get()]
        if self.dt_int_data.get():  args += ["-d", self.dt_int_data.get()]
        if self.dt_int_mime.get():  args += ["-t", self.dt_int_mime.get()]
        if self.dt_int_comp.get():  args += ["-n", self.dt_int_comp.get()]
        for e in (x.strip() for x in self.dt_int_extra.get().split(",") if x.strip()):
            try:
                key, typ, val = e.split(":", 2)
                flag = {"s":"--es","i":"--ei","z":"--ez","l":"--el","f":"--ef"}.get(typ, "--es")
                args += [flag, key, val]
            except Exception: pass
        def _do():
            self._start_prog()
            self._log(self.dt_int_log, f"▶ am {kind} ...\n", BLUE)
            out, err, _ = self._adb(args, timeout=15)
            self._log(self.dt_int_log, (out + err) + "\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _dt_cp_query(self):
        args = ["shell","content","query","--uri",self.dt_cp_uri.get()]
        if self.dt_cp_proj.get(): args += ["--projection", self.dt_cp_proj.get()]
        if self.dt_cp_where.get(): args += ["--where", self.dt_cp_where.get()]
        def _do():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.READ_SMS"], timeout=8)
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.READ_CONTACTS"], timeout=8)
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.READ_CALL_LOG"], timeout=8)
            self._start_prog()
            out, err, _ = self._adb(args, timeout=30)
            self._log(self.dt_cp_log, (out or err or "(empty)") + "\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _dt_cp_insert(self):
        bind = simpledialog.askstring("Insert","--bind key:type:value (e.g. name:s:foo):", parent=self.root)
        if not bind: return
        args = ["shell","content","insert","--uri",self.dt_cp_uri.get(),"--bind",bind]
        def _do():
            out, err, _ = self._adb(args, timeout=15)
            self._log(self.dt_cp_log, (out+err)+"\n")
        threading.Thread(target=_do, daemon=True).start()

    def _dt_cp_delete(self):
        if not messagebox.askyesno("⚠","Delete matching rows?"): return
        args = ["shell","content","delete","--uri",self.dt_cp_uri.get()]
        if self.dt_cp_where.get(): args += ["--where", self.dt_cp_where.get()]
        def _do():
            out, err, _ = self._adb(args, timeout=15)
            self._log(self.dt_cp_log, (out+err)+"\n")
        threading.Thread(target=_do, daemon=True).start()

    def _dt_sq_browse(self):
        f = filedialog.askopenfilename(filetypes=[("SQLite","*.db *.sqlite *.sqlite3"),("All","*.*")])
        if f: self.dt_sq_db.set(f)

    def _dt_sq_pull(self):
        path = simpledialog.askstring("Pull DB","Remote path (e.g. /data/data/<pkg>/databases/foo.db):", parent=self.root)
        if not path: return
        local = filedialog.asksaveasfilename(defaultextension=".db", initialfile=os.path.basename(path))
        if not local: return
        def _do():
            self._start_prog()
            tmp = "/sdcard/_sq_dump.db"
            self._adb(["shell","su","-c", f"cp {path} {tmp} && chmod 666 {tmp}"], timeout=20)
            self._adb(["pull", tmp, local], timeout=120)
            self._adb(["shell","rm", tmp], timeout=5)
            self.dt_sq_db.set(local)
            self._log(self.dt_sq_log, f"📥 Pulled to {local}\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _dt_sq_run(self):
        db = self.dt_sq_db.get()
        if not db or not os.path.exists(db):
            messagebox.showwarning("⚠","Select/pull a DB first."); return
        try:
            conn = sqlite3.connect(db)
            cur = conn.cursor()
            cur.execute(self.dt_sq_query.get())
            try:
                rows = cur.fetchall()
                cols = [d[0] for d in cur.description] if cur.description else []
                self._log(self.dt_sq_log, "Cols: " + " | ".join(cols) + "\n", BLUE)
                for r in rows[:200]:
                    self._log(self.dt_sq_log, " | ".join(str(c) for c in r) + "\n")
                if len(rows) > 200:
                    self._log(self.dt_sq_log, f"[... {len(rows)-200} more rows]\n", SUBTEXT)
            except Exception:
                conn.commit()
                self._log(self.dt_sq_log, f"✅ Affected: {cur.rowcount}\n", GREEN)
            conn.close()
        except Exception as e:
            self._log(self.dt_sq_log, f"❌ {e}\n", RED)

    def _dt_sp_list(self):
        pkg = self.dt_sp_pkg.get().strip()
        if not pkg: return
        def _do():
            out, _, _ = self._adb(["shell","su","-c", f"ls /data/data/{pkg}/shared_prefs/"], timeout=10)
            self._log(self.dt_sp_log, f"📂 /data/data/{pkg}/shared_prefs/:\n{out}\n", BLUE)
        threading.Thread(target=_do, daemon=True).start()

    def _dt_sp_pull(self):
        pkg = self.dt_sp_pkg.get().strip()
        fname = self.dt_sp_file.get().strip()
        if not pkg or not fname:
            messagebox.showwarning("⚠","Set package + file"); return
        remote = f"/data/data/{pkg}/shared_prefs/{fname}"
        tmp = "/sdcard/_pref.xml"
        local = filedialog.asksaveasfilename(defaultextension=".xml", initialfile=fname)
        if not local: return
        def _do():
            self._start_prog()
            self._adb(["shell","su","-c", f"cp {remote} {tmp} && chmod 666 {tmp}"], timeout=10)
            self._adb(["pull", tmp, local], timeout=30)
            self._adb(["shell","rm", tmp], timeout=5)
            self._log(self.dt_sp_log, f"📥 Pulled {local}\n", GREEN)
            try:
                if sys.platform == "win32": os.startfile(local)
                elif sys.platform == "darwin": subprocess.Popen(["open", local])
                else: subprocess.Popen(["xdg-open", local])
            except Exception: pass
            self._log(self.dt_sp_log, "✏ Edit then use 'Push' (re-pull won't auto-push)\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()
