"""Files Pro tab — advanced file manager with dual-pane, preview, bookmarks, hash, chmod.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import json
import os
import sys
import threading
import time
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, PANEL, ENTRY_BG, ACCENT,
    BLUE, GREEN, PURPLE, RED, TEXT, YELLOW,
    FONT, FONT_B,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class FilesProTabMixin(TabMixinBase):
    """Adds the '📁 Files Pro' tab to MegaADB."""

    def _tab_files_pro(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📁 Files Pro")

        # Top bar — bookmarks + filter + view mode
        tb = tk.Frame(frame, bg=BG3, pady=4); tb.pack(fill="x", padx=4, pady=(4,0))
        self._btn(tb, "⬅ Back", lambda: self._fp_back(), "TButton").pack(side="left", padx=2)
        self._btn(tb, "➡ Forward", lambda: self._fp_forward(), "TButton").pack(side="left", padx=2)
        self._btn(tb, "⬆ Up", lambda: self._fp_up(), "TButton").pack(side="left", padx=2)
        self._btn(tb, "🏠", lambda: self._fp_nav("/sdcard"), "B.TButton").pack(side="left", padx=2)
        self._btn(tb, "🔄", lambda: self._fp_refresh(), "G.TButton").pack(side="left", padx=2)
        self._btn(tb, "⭐ Bookmarks", lambda: self._fp_show_bookmarks(), "P.TButton").pack(side="left", padx=2)
        self._btn(tb, "➕ Bookmark this", lambda: self._fp_add_bookmark(), "Y.TButton").pack(side="left", padx=2)

        self.fp_path = tk.StringVar(value="/sdcard")
        pe = tk.Entry(tb, textvariable=self.fp_path, bg=ENTRY_BG, fg=TEXT,
                      font=FONT, width=40)
        pe.pack(side="left", padx=4, fill="x", expand=True, ipady=3)
        pe.bind("<Return>", lambda e: self._fp_nav(self.fp_path.get()))

        self._btn(tb, "Go →", lambda: self._fp_nav(self.fp_path.get()), "G.TButton").pack(side="left", padx=2)

        # 2nd row: view options + filter
        tb2 = tk.Frame(frame, bg=BG3, pady=4); tb2.pack(fill="x", padx=4)
        self.fp_show_hidden = tk.BooleanVar(value=False)
        self.fp_dual_pane = tk.BooleanVar(value=False)
        self.fp_thumbnails = tk.BooleanVar(value=False)
        self.fp_filter_ext = tk.StringVar()
        self.fp_sort_by = tk.StringVar(value="name")
        tk.Checkbutton(tb2, text="👁 Hidden", variable=self.fp_show_hidden,
                       bg=BG3, fg=YELLOW, selectcolor=BG3, activebackground=BG3,
                       font=FONT, command=lambda: self._fp_refresh()).pack(side="left", padx=4)
        tk.Checkbutton(tb2, text="🪟 Dual-pane", variable=self.fp_dual_pane,
                       bg=BG3, fg=BLUE, selectcolor=BG3, activebackground=BG3,
                       font=FONT, command=lambda: self._fp_toggle_dual()).pack(side="left", padx=4)
        tk.Checkbutton(tb2, text="🖼 Thumbnails", variable=self.fp_thumbnails,
                       bg=BG3, fg=PURPLE, selectcolor=BG3, activebackground=BG3,
                       font=FONT, command=lambda: self._fp_refresh()).pack(side="left", padx=4)
        tk.Label(tb2, text="Filter ext:", bg=BG3, fg=TEXT, font=FONT).pack(side="left", padx=(8,2))
        fe = tk.Entry(tb2, textvariable=self.fp_filter_ext, bg=ENTRY_BG, fg=TEXT,
                       font=FONT, width=10)
        fe.pack(side="left", padx=2)
        fe.bind("<KeyRelease>", lambda e: self._fp_refresh())
        tk.Label(tb2, text="Sort:", bg=BG3, fg=TEXT, font=FONT).pack(side="left", padx=(8,2))
        ttk.Combobox(tb2, textvariable=self.fp_sort_by, values=["name","size","date","type"],
                     state="readonly", width=8).pack(side="left")
        # Storage info
        self.fp_storage_var = tk.StringVar(value="(scanning...)")
        tk.Label(tb2, textvariable=self.fp_storage_var, bg=BG3, fg=GREEN,
                 font=("Consolas", 8, "bold")).pack(side="right", padx=8)

        # Body: 3-column layout — sidebar | phone pane | (PC pane | preview)
        body = tk.Frame(frame, bg=BG); body.pack(fill="both", expand=True, padx=4, pady=4)

        # Sidebar bookmarks
        self.fp_sb = tk.Frame(body, bg=BG3, width=160)
        self.fp_sb.pack(side="left", fill="y", padx=(0,4))
        self.fp_sb.pack_propagate(False)
        tk.Label(self.fp_sb, text="⭐ Bookmarks", bg=BG3, fg=GREEN,
                 font=FONT_B).pack(pady=8)
        self.fp_bookmarks_frame = tk.Frame(self.fp_sb, bg=BG3)
        self.fp_bookmarks_frame.pack(fill="both", expand=True)

        # Phone pane
        self.fp_phone_frame = tk.Frame(body, bg=BG)
        self.fp_phone_frame.pack(side="left", fill="both", expand=True, padx=(0,2))
        tk.Label(self.fp_phone_frame, text="📱 Phone",
                 bg=BG, fg=GREEN, font=FONT_B).pack(anchor="w")
        ptf, self.fp_phone_tree = self._make_tree(self.fp_phone_frame,
            ("Name","Type","Size","Date","Perms"),
            (260, 80, 80, 130, 100))
        ptf.pack(fill="both", expand=True)
        self.fp_phone_tree.bind("<Double-1>", lambda e: self._fp_phone_dbl())
        self.fp_phone_tree.bind("<Button-3>", lambda e: self._fp_phone_ctx(e))
        self.fp_phone_tree.bind("<<TreeviewSelect>>", lambda e: self._fp_preview())

        # PC pane (hidden by default)
        self.fp_pc_frame = tk.Frame(body, bg=BG)
        self.fp_pc_path = tk.StringVar(value=os.path.expanduser("~"))
        ppt = tk.Frame(self.fp_pc_frame, bg=BG); ppt.pack(fill="x")
        tk.Label(ppt, text="💻 PC", bg=BG, fg=BLUE, font=FONT_B).pack(side="left")
        tk.Entry(ppt, textvariable=self.fp_pc_path, bg=ENTRY_BG, fg=TEXT,
                 font=FONT).pack(side="left", fill="x", expand=True, padx=4, ipady=2)
        tk.Button(ppt, text="Go", command=lambda: self._fp_pc_refresh(),
                  bg="#0d0d20", fg=BLUE, font=("Consolas",8), relief="flat").pack(side="left")
        ptcf, self.fp_pc_tree = self._make_tree(self.fp_pc_frame,
            ("Name","Type","Size","Date"),
            (240, 70, 80, 130))
        ptcf.pack(fill="both", expand=True)
        self.fp_pc_tree.bind("<Double-1>", lambda e: self._fp_pc_dbl())

        # Preview pane
        self.fp_preview_frame = tk.Frame(body, bg=PANEL, width=240,
                                          highlightbackground=BLUE,
                                          highlightthickness=1)
        self.fp_preview_frame.pack(side="left", fill="y", padx=(2,0))
        self.fp_preview_frame.pack_propagate(False)
        tk.Label(self.fp_preview_frame, text="👁 Preview",
                 bg=PANEL, fg=BLUE, font=FONT_B).pack(pady=4)
        self.fp_preview_info = tk.Label(self.fp_preview_frame, text="(select file)",
                                         bg=PANEL, fg=TEXT, font=("Consolas",8),
                                         anchor="nw", justify="left", wraplength=220)
        self.fp_preview_info.pack(fill="x", padx=4, pady=2)
        self.fp_preview_canvas = tk.Canvas(self.fp_preview_frame, bg="#000005",
                                            width=220, height=220,
                                            highlightthickness=0)
        self.fp_preview_canvas.pack(padx=4, pady=4)
        self.fp_preview_text = tk.Text(self.fp_preview_frame, bg="#000005", fg=TEXT,
                                        font=("Consolas",7), wrap="none", height=8,
                                        relief="flat")
        self.fp_preview_text.pack(fill="both", expand=True, padx=4, pady=4)

        # Action bar
        ab = tk.Frame(frame, bg="#070712", pady=4); ab.pack(fill="x", padx=4)
        for txt, cmd, sty in [
            ("⬇ Pull",        lambda: self._fp_pull(), "G.TButton"),
            ("⬆ Push",        lambda: self._fp_push(), "B.TButton"),
            ("✂ Cut",         lambda: self._fp_cut(), "Y.TButton"),
            ("📋 Copy",       lambda: self._fp_copy(), "B.TButton"),
            ("📌 Paste",      lambda: self._fp_paste(), "G.TButton"),
            ("🗑 Delete",     lambda: self._fp_delete(), "R.TButton"),
            ("📁 New folder", lambda: self._fp_new_folder(), "TButton"),
            ("✏ Rename",      lambda: self._fp_rename(), "TButton"),
            ("🏷 Bulk rename", lambda: self._fp_bulk_rename(), "P.TButton"),
            ("🗜 Zip",        lambda: self._fp_zip(), "P.TButton"),
            ("📦 Unzip",      lambda: self._fp_unzip(), "P.TButton"),
            ("#️⃣ Hash",      lambda: self._fp_hash(), "Y.TButton"),
            ("🔐 chmod",      lambda: self._fp_chmod(), "O.TButton"),
            ("🔍 Search",     lambda: self._fp_search(), "Y.TButton"),
            ("📊 Folder size",lambda: self._fp_folder_size(), "B.TButton"),
            ("📤 Share",      lambda: self._fp_share(), "G.TButton"),
        ]:
            self._btn(ab, txt, cmd, sty).pack(side="left", padx=1)

        # Transfer queue / status
        sb = tk.Frame(frame, bg="#020208"); sb.pack(fill="x", padx=4, pady=(2,4))
        self.fp_status = tk.StringVar(value="Ready")
        tk.Label(sb, textvariable=self.fp_status, bg="#020208", fg=GREEN,
                 font=("Consolas",8)).pack(side="left", padx=8)
        self.fp_xfer_speed = tk.StringVar(value="")
        tk.Label(sb, textvariable=self.fp_xfer_speed, bg="#020208", fg=BLUE,
                 font=("Consolas",8)).pack(side="right", padx=8)

        # Internal state
        self._fp_history = ["/sdcard"]
        self._fp_history_idx = 0
        self._fp_clipboard = {"op": None, "paths": []}  # cut/copy
        self._fp_bookmarks = self._fp_load_bookmarks()
        self._fp_thumb_cache = {}
        self._fp_render_bookmarks()
        self._fp_refresh()
        self._fp_storage_info()

    # ─── bookmarks ───
    def _fp_bookmarks_path(self):
        return os.path.join(_project_root(), ".fp_bookmarks.json")

    def _fp_load_bookmarks(self):
        p = self._fp_bookmarks_path()
        if os.path.exists(p):
            try:
                with open(p, encoding="utf-8") as f: return json.load(f)
            except Exception: pass
        return [
            {"name":"📱 /sdcard", "path":"/sdcard"},
            {"name":"📷 DCIM", "path":"/sdcard/DCIM"},
            {"name":"📥 Download", "path":"/sdcard/Download"},
            {"name":"💬 WhatsApp", "path":"/sdcard/Android/media/com.whatsapp/WhatsApp"},
            {"name":"🤖 Android", "path":"/sdcard/Android"},
            {"name":"💾 Root /", "path":"/"},
            {"name":"⚙ /system", "path":"/system"},
            {"name":"💿 /data", "path":"/data"},
        ]

    def _fp_save_bookmarks(self):
        try:
            with open(self._fp_bookmarks_path(),"w",encoding="utf-8") as f:
                json.dump(self._fp_bookmarks, f, indent=2)
        except Exception: pass

    def _fp_render_bookmarks(self):
        for w in self.fp_bookmarks_frame.winfo_children(): w.destroy()
        for b in self._fp_bookmarks:
            r = tk.Frame(self.fp_bookmarks_frame, bg=BG3)
            r.pack(fill="x", pady=1)
            tk.Button(r, text=b["name"], bg=BG3, fg=TEXT, font=("Consolas",8),
                      relief="flat", anchor="w",
                      command=lambda p=b["path"]: self._fp_nav(p),
                      activebackground=ACCENT, activeforeground=GREEN
                      ).pack(side="left", fill="x", expand=True, padx=2, ipady=2)
            tk.Button(r, text="✗", bg=BG3, fg=RED, font=("Consolas",8),
                      relief="flat",
                      command=lambda b=b: self._fp_del_bookmark(b)).pack(side="right")

    def _fp_add_bookmark(self):
        path = self.fp_path.get()
        name = simpledialog.askstring("Bookmark","Name:", parent=self.root,
                                       initialvalue=f"📌 {os.path.basename(path) or path}")
        if not name: return
        self._fp_bookmarks.append({"name":name,"path":path})
        self._fp_save_bookmarks()
        self._fp_render_bookmarks()

    def _fp_del_bookmark(self, b):
        self._fp_bookmarks = [x for x in self._fp_bookmarks if x != b]
        self._fp_save_bookmarks()
        self._fp_render_bookmarks()

    def _fp_show_bookmarks(self):
        text = "\n".join(f"{b['name']}  →  {b['path']}" for b in self._fp_bookmarks)
        self._show_popup("⭐ Bookmarks", text)

    # ─── navigation ───
    def _fp_nav(self, path):
        if not path: return
        self.fp_path.set(path)
        # Update history
        if self._fp_history_idx < len(self._fp_history) - 1:
            self._fp_history = self._fp_history[:self._fp_history_idx + 1]
        if not self._fp_history or self._fp_history[-1] != path:
            self._fp_history.append(path)
            self._fp_history_idx = len(self._fp_history) - 1
        self._fp_refresh()

    def _fp_back(self):
        if self._fp_history_idx > 0:
            self._fp_history_idx -= 1
            self.fp_path.set(self._fp_history[self._fp_history_idx])
            self._fp_refresh()

    def _fp_forward(self):
        if self._fp_history_idx < len(self._fp_history) - 1:
            self._fp_history_idx += 1
            self.fp_path.set(self._fp_history[self._fp_history_idx])
            self._fp_refresh()

    def _fp_up(self):
        p = self.fp_path.get().rstrip("/")
        up = "/".join(p.split("/")[:-1]) or "/"
        self._fp_nav(up)

    # ─── listing ───
    def _fp_refresh(self):
        path = self.fp_path.get()
        def _do():
            self.fp_status.set(f"Loading {path}...")
            out, err, _ = self._adb(["shell", "ls", "-lah", "--time-style=long-iso", path], timeout=30)
            if not out and err:
                out, _, _ = self._adb(["shell", "ls", "-la", path], timeout=30)
            try: self.fp_phone_tree.delete(*self.fp_phone_tree.get_children())
            except Exception: return
            entries = []
            for line in (out or "").splitlines():
                line = line.strip()
                if not line or line.startswith("total"): continue
                parts = line.split(None, 7) if line.startswith("d") or line.startswith("-") or line.startswith("l") else line.split()
                if len(parts) < 6: continue
                perms = parts[0]
                size = parts[4] if len(parts) > 4 else "?"
                date = " ".join(parts[5:7]) if len(parts) > 7 else parts[5]
                name = parts[-1]
                if name in (".",".."): continue
                if not self.fp_show_hidden.get() and name.startswith("."): continue
                # Extension filter
                ext = self.fp_filter_ext.get().strip().lower()
                if ext and not perms.startswith("d") and not name.lower().endswith(ext): continue
                kind = "DIR" if perms.startswith("d") else ("LINK" if perms.startswith("l") else "FILE")
                # parse size to int
                size_int = 0
                try: size_int = int(size)
                except Exception: pass
                entries.append((name, kind, size, date, perms[:10], size_int))
            # Sort
            sb = self.fp_sort_by.get()
            if sb == "size":   entries.sort(key=lambda e: -e[5])
            elif sb == "date": entries.sort(key=lambda e: e[3], reverse=True)
            elif sb == "type": entries.sort(key=lambda e: (e[1] != "DIR", e[0].lower()))
            else:              entries.sort(key=lambda e: (e[1] != "DIR", e[0].lower()))
            # Insert
            for name, kind, size, date, perms, _ in entries:
                icon = "📁" if kind == "DIR" else ("🔗" if kind == "LINK" else self._fp_file_icon(name))
                self.fp_phone_tree.insert("","end",
                    values=(f"{icon} {name}", kind, size, date, perms))
            self.fp_status.set(f"{len(entries)} items in {path}")
        threading.Thread(target=_do, daemon=True).start()

    def _fp_file_icon(self, name):
        n = name.lower()
        if n.endswith((".jpg",".jpeg",".png",".webp",".gif",".bmp")): return "🖼"
        if n.endswith((".mp4",".mkv",".avi",".mov",".webm")): return "🎬"
        if n.endswith((".mp3",".ogg",".wav",".m4a",".flac")): return "🎵"
        if n.endswith((".apk",)): return "📦"
        if n.endswith((".pdf",)): return "📕"
        if n.endswith((".zip",".tar",".gz",".7z",".rar")): return "🗜"
        if n.endswith((".txt",".log",".md",".csv")): return "📝"
        if n.endswith((".xml",".json",".yaml",".yml")): return "🧾"
        if n.endswith((".sh",".py",".js",".html")): return "💻"
        return "📄"

    def _fp_get_selected_paths(self):
        paths = []
        for iid in self.fp_phone_tree.selection():
            vals = self.fp_phone_tree.item(iid)["values"]
            name = vals[0].split(" ",1)[-1] if " " in vals[0] else vals[0]
            paths.append(self.fp_path.get().rstrip("/") + "/" + name)
        return paths

    def _fp_phone_dbl(self):
        sel = self.fp_phone_tree.selection()
        if not sel: return
        vals = self.fp_phone_tree.item(sel[0])["values"]
        name = vals[0].split(" ",1)[-1] if " " in vals[0] else vals[0]
        if vals[1] == "DIR":
            self._fp_nav(self.fp_path.get().rstrip("/") + "/" + name)
        else:
            self._fp_preview()

    def _fp_phone_ctx(self, event):
        m = tk.Menu(self.root, tearoff=0, bg=PANEL, fg=TEXT)
        for label, cmd in [
            ("⬇ Pull", self._fp_pull),
            ("✂ Cut", self._fp_cut),
            ("📋 Copy", self._fp_copy),
            ("🗑 Delete", self._fp_delete),
            ("✏ Rename", self._fp_rename),
            ("📋 Copy path", lambda: self.root.clipboard_append("\n".join(self._fp_get_selected_paths()))),
            ("👁 Preview", self._fp_preview),
            ("#️⃣ Hash", self._fp_hash),
            ("🔐 chmod", self._fp_chmod),
            ("📊 Folder size", self._fp_folder_size),
        ]:
            m.add_command(label=label, command=cmd)
        try: m.tk_popup(event.x_root, event.y_root)
        finally: m.grab_release()

    # ─── preview ───
    def _fp_preview(self):
        sel = self.fp_phone_tree.selection()
        if not sel: return
        vals = self.fp_phone_tree.item(sel[0])["values"]
        name = vals[0].split(" ",1)[-1] if " " in vals[0] else vals[0]
        kind = vals[1]
        size = vals[2]
        path = self.fp_path.get().rstrip("/") + "/" + name
        info = f"📄 {name}\nType: {kind}\nSize: {size}\nPath: {path}"
        self.fp_preview_info.configure(text=info[:500])
        self.fp_preview_canvas.delete("all")
        self.fp_preview_text.delete("1.0","end")
        if kind == "DIR":
            self.fp_preview_text.insert("1.0","[folder]")
            return
        n = name.lower()
        # Image preview
        if n.endswith((".jpg",".jpeg",".png",".webp",".gif",".bmp")):
            def _do():
                tmp = os.path.join(_project_root(),"_preview")
                self._adb(["pull", path, tmp], timeout=30)
                try:
                    from PIL import Image, ImageTk
                    img = Image.open(tmp)
                    img.thumbnail((220, 220))
                    photo = ImageTk.PhotoImage(img)
                    self.fp_preview_canvas.image = photo
                    self.fp_preview_canvas.create_image(110, 110, image=photo)
                except Exception as e:
                    self.fp_preview_text.insert("1.0", f"Image preview error: {e}")
            threading.Thread(target=_do, daemon=True).start()
        # Text preview
        elif n.endswith((".txt",".log",".md",".csv",".xml",".json",".yaml",".yml",".sh",".py",".html",".prop",".conf",".ini")):
            def _do():
                out, _, _ = self._adb(["shell","head","-c","8192",path], timeout=15)
                self.fp_preview_text.insert("1.0", out or "(empty)")
            threading.Thread(target=_do, daemon=True).start()
        # APK preview
        elif n.endswith(".apk"):
            def _do():
                out, _, _ = self._adb(["shell","aapt","dump","badging",path], timeout=20)
                self.fp_preview_text.insert("1.0", (out or "(install aapt)")[:2000])
            threading.Thread(target=_do, daemon=True).start()
        # Binary hex preview
        else:
            def _do():
                out, _, _ = self._adb(["shell","xxd","-l","256",path], timeout=10)
                self.fp_preview_text.insert("1.0", out or "(no preview)")
            threading.Thread(target=_do, daemon=True).start()

    # ─── operations ───
    def _fp_pull(self):
        paths = self._fp_get_selected_paths()
        if not paths: return
        dest = filedialog.askdirectory(title="Pull to")
        if not dest: return
        def _do():
            self.fp_status.set("Pulling...")
            t0 = time.time(); total = 0
            for p in paths:
                local = os.path.join(dest, os.path.basename(p))
                self._adb(["pull", p, local], timeout=600)
                if os.path.exists(local): total += os.path.getsize(local) if os.path.isfile(local) else 0
            dur = time.time() - t0
            speed = total / dur if dur else 0
            self.fp_xfer_speed.set(f"📥 {self._fmt_bytes(total)} @ {self._fmt_bytes(speed)}/s")
            self.fp_status.set(f"Pulled {len(paths)} items")
        threading.Thread(target=_do, daemon=True).start()

    def _fp_push(self):
        files = filedialog.askopenfilenames(title="Files to push")
        if not files: return
        def _do():
            self.fp_status.set("Pushing...")
            t0 = time.time(); total = 0
            for f in files:
                self._adb(["push", f, self.fp_path.get()], timeout=600)
                total += os.path.getsize(f)
            dur = time.time() - t0
            speed = total / dur if dur else 0
            self.fp_xfer_speed.set(f"📤 {self._fmt_bytes(total)} @ {self._fmt_bytes(speed)}/s")
            self.fp_status.set(f"Pushed {len(files)} files")
            self._fp_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fp_cut(self):
        paths = self._fp_get_selected_paths()
        if paths:
            self._fp_clipboard = {"op":"cut","paths":paths}
            self.fp_status.set(f"✂ Cut {len(paths)} items — navigate + paste")

    def _fp_copy(self):
        paths = self._fp_get_selected_paths()
        if paths:
            self._fp_clipboard = {"op":"copy","paths":paths}
            self.fp_status.set(f"📋 Copied {len(paths)} items")

    def _fp_paste(self):
        if not self._fp_clipboard["paths"]:
            messagebox.showinfo("📌","Nothing to paste"); return
        op = self._fp_clipboard["op"]
        dest = self.fp_path.get()
        def _do():
            for src in self._fp_clipboard["paths"]:
                if op == "cut":
                    self._adb(["shell","mv",src,dest], timeout=120)
                else:
                    self._adb(["shell","cp","-r",src,dest], timeout=600)
            self.fp_status.set(f"📌 {op} done")
            if op == "cut": self._fp_clipboard = {"op":None,"paths":[]}
            self._fp_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fp_delete(self):
        paths = self._fp_get_selected_paths()
        if not paths: return
        if not messagebox.askyesno("🗑",f"Delete {len(paths)} items?"): return
        def _do():
            for p in paths:
                self._adb(["shell","rm","-rf",p], timeout=60)
            self.fp_status.set(f"🗑 Deleted {len(paths)}")
            self._fp_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fp_new_folder(self):
        name = simpledialog.askstring("New folder","Name:", parent=self.root)
        if not name: return
        self._adb(["shell","mkdir","-p", self.fp_path.get().rstrip("/")+"/"+name], timeout=10)
        self._fp_refresh()

    def _fp_rename(self):
        paths = self._fp_get_selected_paths()
        if len(paths) != 1: return
        new = simpledialog.askstring("Rename","New name:", parent=self.root,
                                      initialvalue=os.path.basename(paths[0]))
        if not new: return
        newpath = os.path.dirname(paths[0]) + "/" + new
        self._adb(["shell","mv",paths[0],newpath], timeout=10)
        self._fp_refresh()

    def _fp_bulk_rename(self):
        paths = self._fp_get_selected_paths()
        if not paths: return
        pattern = simpledialog.askstring("Bulk rename",
            "Pattern (use {n}=number, {name}=original, {ext}=extension):\nE.g. 'photo_{n:03d}{ext}'",
            parent=self.root, initialvalue="renamed_{n:03d}{ext}")
        if not pattern: return
        def _do():
            for i, p in enumerate(paths, 1):
                name = os.path.basename(p)
                base, _, ext = name.rpartition(".")
                if ext: ext = "." + ext
                else: base = name
                new = pattern.format(n=i, name=base, ext=ext)
                newpath = os.path.dirname(p) + "/" + new
                self._adb(["shell","mv",p,newpath], timeout=15)
            self.fp_status.set(f"🏷 Renamed {len(paths)}")
            self._fp_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fp_zip(self):
        paths = self._fp_get_selected_paths()
        if not paths: return
        name = simpledialog.askstring("Zip","Archive name (without .zip):",
                                       parent=self.root, initialvalue="archive")
        if not name: return
        out_zip = self.fp_path.get().rstrip("/") + "/" + name + ".zip"
        def _do():
            cmd = f"cd {self.fp_path.get()} && zip -r {out_zip} " + " ".join(f"'{os.path.basename(p)}'" for p in paths)
            out, err, _ = self._adb(["shell", cmd], timeout=600)
            self.fp_status.set("🗜 Zip done")
            self._fp_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fp_unzip(self):
        paths = self._fp_get_selected_paths()
        if len(paths) != 1: return
        def _do():
            out, err, _ = self._shell(f"cd '{self.fp_path.get()}' && unzip -o '{paths[0]}'", timeout=600)
            self.fp_status.set("📦 Unzip done")
            self._fp_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fp_hash(self):
        paths = self._fp_get_selected_paths()
        if not paths: return
        def _do():
            results = []
            for p in paths:
                for algo in ("md5sum","sha1sum","sha256sum"):
                    out, _, _ = self._adb(["shell",algo,p], timeout=120)
                    results.append(f"{algo}: {out.strip()}")
                results.append("")
            self._show_popup("#️⃣ Hashes", "\n".join(results))
        threading.Thread(target=_do, daemon=True).start()

    def _fp_chmod(self):
        paths = self._fp_get_selected_paths()
        if not paths: return
        mode = simpledialog.askstring("chmod","Mode (octal, e.g. 755):",
                                       parent=self.root, initialvalue="755")
        if not mode: return
        def _do():
            for p in paths:
                self._adb(["shell","chmod",mode,p], timeout=10)
            self.fp_status.set(f"🔐 chmod {mode}")
            self._fp_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fp_search(self):
        q = simpledialog.askstring("Search","Glob pattern (e.g. *.jpg):",
                                    parent=self.root, initialvalue="*.jpg")
        if not q: return
        def _do():
            self.fp_status.set(f"🔍 Searching {q}...")
            out, _, _ = self._adb(["shell","find",self.fp_path.get(),"-iname",q,"-print"], timeout=120)
            results = (out or "").strip().splitlines()
            self._show_popup(f"🔍 {len(results)} matches for {q}", "\n".join(results[:500]))
            self.fp_status.set(f"🔍 {len(results)} found")
        threading.Thread(target=_do, daemon=True).start()

    def _fp_folder_size(self):
        paths = self._fp_get_selected_paths()
        if not paths: return
        def _do():
            results = []
            for p in paths:
                out, _, _ = self._adb(["shell","du","-sh",p], timeout=120)
                results.append(out.strip())
            self._show_popup("📊 Sizes", "\n".join(results))
        threading.Thread(target=_do, daemon=True).start()

    def _fp_share(self):
        paths = self._fp_get_selected_paths()
        if len(paths) != 1: return
        self._adb(["shell","am","start","-a","android.intent.action.SEND",
                   "-t","*/*","--eu","android.intent.extra.STREAM",
                   f"file://{paths[0]}"], timeout=10)
        self.fp_status.set("📤 Share intent sent on phone")

    def _fp_storage_info(self):
        def _do():
            out, _, _ = self._adb(["shell","df","-h","/sdcard"], timeout=15)
            lines = (out or "").strip().splitlines()
            if len(lines) >= 2:
                parts = lines[1].split()
                if len(parts) >= 5:
                    total, used, avail, pct = parts[1], parts[2], parts[3], parts[4]
                    self.fp_storage_var.set(f"💾 {used}/{total} ({pct} used, {avail} free)")
        threading.Thread(target=_do, daemon=True).start()

    # ─── dual pane ───
    def _fp_toggle_dual(self):
        if self.fp_dual_pane.get():
            self.fp_pc_frame.pack(side="left", fill="both", expand=True, padx=(2,2),
                                   before=self.fp_preview_frame)
            self._fp_pc_refresh()
        else:
            self.fp_pc_frame.pack_forget()

    def _fp_pc_refresh(self):
        path = self.fp_pc_path.get()
        if not os.path.isdir(path): return
        try: self.fp_pc_tree.delete(*self.fp_pc_tree.get_children())
        except Exception: return
        try:
            for name in sorted(os.listdir(path)):
                full = os.path.join(path, name)
                kind = "DIR" if os.path.isdir(full) else "FILE"
                size = self._fmt_bytes(os.path.getsize(full)) if os.path.isfile(full) else "-"
                date = datetime.fromtimestamp(os.path.getmtime(full)).strftime("%Y-%m-%d %H:%M")
                icon = "📁" if kind == "DIR" else self._fp_file_icon(name)
                self.fp_pc_tree.insert("","end", values=(f"{icon} {name}", kind, size, date))
        except Exception as e:
            self.fp_status.set(f"PC: {e}")

    def _fp_pc_dbl(self):
        sel = self.fp_pc_tree.selection()
        if not sel: return
        vals = self.fp_pc_tree.item(sel[0])["values"]
        name = vals[0].split(" ",1)[-1] if " " in vals[0] else vals[0]
        if vals[1] == "DIR":
            self.fp_pc_path.set(os.path.join(self.fp_pc_path.get(), name))
            self._fp_pc_refresh()
