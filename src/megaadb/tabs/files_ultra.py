"""Files ULTRA tab — mega file manager upgrade.

Multi-tabs, grid+thumbnails, inline text editor, image viewer with zoom/rotate,
smart folders (recent/large/duplicates/photos/videos/archives), folder sync,
EXIF view/strip, QR share via local HTTP server, AI rename, workspace save.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog, scrolledtext
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW,
    BG, BG3, PANEL, ENTRY_BG,
    BLUE, GREEN, ORANGE, PURPLE, RED, SUBTEXT, TEXT, YELLOW,
    FONT, FONT_B,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class FilesUltraTabMixin(TabMixinBase):
    """Adds the '📂 Files ULTRA' tab to MegaADB."""

    def _tab_files_ultra(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📂 Files ULTRA")

        # ─── Top: folder tab bar (browser-style) ───
        tabbar = tk.Frame(frame, bg="#020208", height=30)
        tabbar.pack(fill="x")
        tabbar.pack_propagate(False)
        self.fu_tabs_frame = tk.Frame(tabbar, bg="#020208")
        self.fu_tabs_frame.pack(side="left", fill="x", expand=True)
        tk.Button(tabbar, text="➕", bg="#0d0d20", fg=GREEN,
                  font=("Consolas",10,"bold"), relief="flat", padx=8,
                  command=lambda: self._fu_new_tab()).pack(side="right", padx=2)

        # ─── Toolbar ───
        tb = tk.Frame(frame, bg=BG3, pady=4); tb.pack(fill="x", padx=4, pady=2)
        self._btn(tb, "⬅", lambda: self._fu_back(), "TButton").pack(side="left", padx=1)
        self._btn(tb, "➡", lambda: self._fu_forward(), "TButton").pack(side="left", padx=1)
        self._btn(tb, "⬆ Up", lambda: self._fu_up(), "TButton").pack(side="left", padx=1)
        self._btn(tb, "🔄", lambda: self._fu_refresh(), "G.TButton").pack(side="left", padx=1)
        self._btn(tb, "🏠", lambda: self._fu_nav("/sdcard"), "B.TButton").pack(side="left", padx=1)

        self.fu_path_var = tk.StringVar(value="/sdcard")
        pe = tk.Entry(tb, textvariable=self.fu_path_var, bg=ENTRY_BG, fg=TEXT,
                      font=FONT)
        pe.pack(side="left", padx=4, fill="x", expand=True, ipady=3)
        pe.bind("<Return>", lambda e: self._fu_nav(self.fu_path_var.get()))
        self._btn(tb, "Go", lambda: self._fu_nav(self.fu_path_var.get()), "G.TButton").pack(side="left", padx=1)

        # View toggle
        self.fu_view = tk.StringVar(value="list")
        for label, val in (("📋 List", "list"), ("⊞ Grid", "grid")):
            tk.Radiobutton(tb, text=label, variable=self.fu_view, value=val,
                           bg=BG3, fg=TEXT, selectcolor=BG3,
                           activebackground=BG3, font=FONT,
                           command=lambda: self._fu_refresh()).pack(side="left", padx=2)

        # ─── 2nd toolbar: smart folders + search ───
        tb2 = tk.Frame(frame, bg=BG3, pady=4); tb2.pack(fill="x", padx=4)
        tk.Label(tb2, text="🌟 Smart:", bg=BG3, fg=YELLOW, font=FONT_B).pack(side="left", padx=4)
        for label, kind in (("📅 Recent", "recent"), ("📏 Large", "large"),
                              ("👯 Duplicates", "duplicates"), ("🖼 All photos", "photos"),
                              ("🎬 All videos", "videos"), ("🗜 All archives", "archives")):
            self._btn(tb2, label, lambda k=kind: self._fu_smart(k), "P.TButton").pack(side="left", padx=2)

        # ─── Body: sidebar + main + preview ───
        body = tk.Frame(frame, bg=BG); body.pack(fill="both", expand=True, padx=4, pady=2)

        # Sidebar workspace
        wb = tk.Frame(body, bg=BG3, width=140); wb.pack(side="left", fill="y", padx=(0,2))
        wb.pack_propagate(False)
        tk.Label(wb, text="💼 Workspace", bg=BG3, fg=GREEN, font=FONT_B).pack(pady=6)
        self._btn(wb, "💾 Save tabs", lambda: self._fu_save_workspace(), "B.TButton").pack(fill="x", padx=4, pady=2)
        self._btn(wb, "📂 Load tabs", lambda: self._fu_load_workspace(), "G.TButton").pack(fill="x", padx=4, pady=2)
        tk.Label(wb, text="—", bg=BG3, fg=SUBTEXT).pack(pady=4)
        tk.Label(wb, text="🔄 Sync", bg=BG3, fg=BLUE, font=FONT_B).pack(pady=4)
        self._btn(wb, "📥 Mirror to PC", lambda: self._fu_sync_to_pc(), "G.TButton").pack(fill="x", padx=4, pady=2)
        self._btn(wb, "📤 Mirror to phone", lambda: self._fu_sync_to_phone(), "P.TButton").pack(fill="x", padx=4, pady=2)
        self._btn(wb, "↔ Two-way sync", lambda: self._fu_sync_two_way(), "Y.TButton").pack(fill="x", padx=4, pady=2)
        tk.Label(wb, text="—", bg=BG3, fg=SUBTEXT).pack(pady=4)
        tk.Label(wb, text="🎯 Tools", bg=BG3, fg=ORANGE, font=FONT_B).pack(pady=4)
        self._btn(wb, "📷 EXIF view", lambda: self._fu_exif_view(), "B.TButton").pack(fill="x", padx=4, pady=2)
        self._btn(wb, "🧹 EXIF strip", lambda: self._fu_exif_strip(), "R.TButton").pack(fill="x", padx=4, pady=2)
        self._btn(wb, "📷 QR share", lambda: self._fu_qr_share(), "P.TButton").pack(fill="x", padx=4, pady=2)
        self._btn(wb, "🤖 AI rename", lambda: self._fu_ai_rename(), "G.TButton").pack(fill="x", padx=4, pady=2)

        # Main view (list or grid)
        self.fu_main_frame = tk.Frame(body, bg=BG)
        self.fu_main_frame.pack(side="left", fill="both", expand=True, padx=(0,2))

        # List view widgets
        ltf, self.fu_list_tree = self._make_tree(self.fu_main_frame,
            ("Name","Size","Date","Type"),
            (320, 90, 130, 60))
        # Note: don't pack ltf yet; controlled by _fu_render

        # Grid view widget (Canvas with images)
        self.fu_grid_canvas = tk.Canvas(self.fu_main_frame, bg=BG, highlightthickness=0)
        self.fu_grid_scroll = ttk.Scrollbar(self.fu_main_frame, orient="vertical",
                                              command=self.fu_grid_canvas.yview)
        self.fu_grid_canvas.configure(yscrollcommand=self.fu_grid_scroll.set)
        self.fu_grid_inner = tk.Frame(self.fu_grid_canvas, bg=BG)
        self.fu_grid_canvas.create_window((0,0), window=self.fu_grid_inner, anchor="nw")
        self.fu_grid_inner.bind("<Configure>",
            lambda e: self.fu_grid_canvas.configure(scrollregion=self.fu_grid_canvas.bbox("all")))

        self.fu_list_tree.bind("<Double-1>", lambda e: self._fu_dbl())
        self.fu_list_tree.bind("<Button-3>", lambda e: self._fu_ctx(e))

        # Preview pane (smaller)
        pv = tk.Frame(body, bg=PANEL, width=200,
                       highlightbackground=BLUE, highlightthickness=1)
        pv.pack(side="left", fill="y")
        pv.pack_propagate(False)
        tk.Label(pv, text="👁 Preview", bg=PANEL, fg=BLUE, font=FONT_B).pack(pady=4)
        self.fu_pv_info = tk.Label(pv, text="(select file)",
                                     bg=PANEL, fg=TEXT, font=("Consolas",7),
                                     wraplength=180, anchor="nw", justify="left")
        self.fu_pv_info.pack(fill="x", padx=4)
        self.fu_pv_canvas = tk.Canvas(pv, bg="#000005", width=180, height=180,
                                        highlightthickness=0)
        self.fu_pv_canvas.pack(padx=4, pady=4)
        # Quick action buttons on preview
        pvb = tk.Frame(pv, bg=PANEL); pvb.pack(fill="x", pady=2)
        self._btn(pvb, "🖼 Open viewer", lambda: self._fu_open_viewer(), "B.TButton").pack(fill="x", padx=4, pady=1)
        self._btn(pvb, "✏ Edit text", lambda: self._fu_open_editor(), "G.TButton").pack(fill="x", padx=4, pady=1)
        self._btn(pvb, "📷 QR link", lambda: self._fu_qr_share(), "P.TButton").pack(fill="x", padx=4, pady=1)

        # Action bar
        ab = tk.Frame(frame, bg="#070712", pady=4); ab.pack(fill="x", padx=4)
        for txt, cmd, sty in [
            ("⬇ Pull", lambda: self._fu_pull(), "G.TButton"),
            ("⬆ Push", lambda: self._fu_push(), "B.TButton"),
            ("🗑 Delete", lambda: self._fu_delete(), "R.TButton"),
            ("📁 New", lambda: self._fu_new_folder(), "TButton"),
            ("✏ Rename", lambda: self._fu_rename(), "TButton"),
            ("🗜 Zip", lambda: self._fu_zip(), "P.TButton"),
            ("📦 Unzip", lambda: self._fu_unzip(), "P.TButton"),
            ("#️⃣ Hash", lambda: self._fu_hash(), "Y.TButton"),
            ("🔐 chmod", lambda: self._fu_chmod(), "O.TButton"),
            ("🔍 Search", lambda: self._fu_search(), "Y.TButton"),
            ("🆚 Diff 2 files", lambda: self._fu_diff(), "B.TButton"),
        ]:
            self._btn(ab, txt, cmd, sty).pack(side="left", padx=1)

        # Status
        st = tk.Frame(frame, bg="#020208"); st.pack(fill="x", padx=4, pady=2)
        self.fu_status = tk.StringVar(value="Ready")
        tk.Label(st, textvariable=self.fu_status, bg="#020208", fg=GREEN,
                 font=("Consolas",8)).pack(side="left", padx=8)
        self.fu_count = tk.StringVar(value="")
        tk.Label(st, textvariable=self.fu_count, bg="#020208", fg=BLUE,
                 font=("Consolas",8)).pack(side="right", padx=8)

        # Internal state
        self._fu_tabs = []   # list of dicts {path, history, hist_idx}
        self._fu_active_idx = 0
        self._fu_entries = []
        self._fu_thumb_cache = {}
        self._fu_pv_image_ref = None  # keep reference
        self._fu_new_tab("/sdcard")

    # ─── Tab management ───
    def _fu_new_tab(self, path="/sdcard"):
        self._fu_tabs.append({"path":path, "history":[path], "hist_idx":0})
        self._fu_active_idx = len(self._fu_tabs) - 1
        self._fu_render_tabs()
        self.fu_path_var.set(path)
        self._fu_refresh()

    def _fu_close_tab(self, idx):
        if len(self._fu_tabs) <= 1: return  # keep at least one
        self._fu_tabs.pop(idx)
        if self._fu_active_idx >= len(self._fu_tabs):
            self._fu_active_idx = len(self._fu_tabs) - 1
        self._fu_render_tabs()
        self.fu_path_var.set(self._fu_tabs[self._fu_active_idx]["path"])
        self._fu_refresh()

    def _fu_switch_tab(self, idx):
        self._fu_active_idx = idx
        self.fu_path_var.set(self._fu_tabs[idx]["path"])
        self._fu_render_tabs()
        self._fu_refresh()

    def _fu_render_tabs(self):
        for w in self.fu_tabs_frame.winfo_children(): w.destroy()
        for i, t in enumerate(self._fu_tabs):
            is_active = i == self._fu_active_idx
            bg = "#0a0a30" if is_active else "#020208"
            fg = GREEN if is_active else SUBTEXT
            tabf = tk.Frame(self.fu_tabs_frame, bg=bg)
            tabf.pack(side="left", padx=1)
            label = os.path.basename(t["path"].rstrip("/")) or "/"
            tk.Button(tabf, text=f"📁 {label[:18]}", bg=bg, fg=fg,
                      font=("Consolas",8,"bold" if is_active else "normal"),
                      relief="flat", padx=8, pady=4,
                      command=lambda x=i: self._fu_switch_tab(x)).pack(side="left")
            tk.Button(tabf, text="✗", bg=bg, fg=RED, font=("Consolas",7),
                      relief="flat", padx=4, pady=4,
                      command=lambda x=i: self._fu_close_tab(x)).pack(side="left")

    def _fu_current(self):
        return self._fu_tabs[self._fu_active_idx]

    # ─── Navigation ───
    def _fu_nav(self, path):
        if not path: return
        t = self._fu_current()
        t["path"] = path
        if t["hist_idx"] < len(t["history"]) - 1:
            t["history"] = t["history"][:t["hist_idx"] + 1]
        if not t["history"] or t["history"][-1] != path:
            t["history"].append(path)
            t["hist_idx"] = len(t["history"]) - 1
        self.fu_path_var.set(path)
        self._fu_render_tabs()
        self._fu_refresh()

    def _fu_back(self):
        t = self._fu_current()
        if t["hist_idx"] > 0:
            t["hist_idx"] -= 1
            t["path"] = t["history"][t["hist_idx"]]
            self.fu_path_var.set(t["path"])
            self._fu_refresh()

    def _fu_forward(self):
        t = self._fu_current()
        if t["hist_idx"] < len(t["history"]) - 1:
            t["hist_idx"] += 1
            t["path"] = t["history"][t["hist_idx"]]
            self.fu_path_var.set(t["path"])
            self._fu_refresh()

    def _fu_up(self):
        p = self._fu_current()["path"].rstrip("/")
        self._fu_nav("/".join(p.split("/")[:-1]) or "/")

    # ─── Refresh / render ───
    def _fu_refresh(self):
        path = self._fu_current()["path"]
        def _do():
            self.fu_status.set(f"Loading {path}...")
            out, _, _ = self._adb(["shell","ls","-lah","--time-style=long-iso",path], timeout=30)
            if not out: out, _, _ = self._adb(["shell","ls","-la",path], timeout=30)
            entries = []
            for line in (out or "").splitlines():
                line = line.strip()
                if not line or line.startswith("total"): continue
                parts = line.split(None, 7) if (line.startswith("d") or line.startswith("-") or line.startswith("l")) else line.split()
                if len(parts) < 6: continue
                perms = parts[0]; size = parts[4] if len(parts)>4 else "?"
                date = " ".join(parts[5:7]) if len(parts)>7 else parts[5]
                name = parts[-1]
                if name in (".",".."): continue
                kind = "DIR" if perms.startswith("d") else ("LINK" if perms.startswith("l") else "FILE")
                entries.append({"name":name,"kind":kind,"size":size,"date":date,"perms":perms[:10]})
            self._fu_entries = entries
            self.fu_count.set(f"{len(entries)} items")
            self.fu_status.set(f"Loaded {path}")
            # Update tab label
            self._fu_render_tabs()
            self._fu_render()
        threading.Thread(target=_do, daemon=True).start()

    def _fu_render(self):
        mode = self.fu_view.get()
        # Clear both
        try:
            self.fu_list_tree.master.pack_forget()
            self.fu_grid_canvas.pack_forget()
            self.fu_grid_scroll.pack_forget()
        except Exception: pass
        for w in self.fu_grid_inner.winfo_children(): w.destroy()
        if mode == "list":
            self.fu_list_tree.master.pack(fill="both", expand=True)
            try: self.fu_list_tree.delete(*self.fu_list_tree.get_children())
            except Exception: return
            for e in self._fu_entries:
                icon = "📁" if e["kind"]=="DIR" else self._fp_file_icon(e["name"])
                self.fu_list_tree.insert("","end",
                    values=(f"{icon} {e['name']}", e["size"], e["date"], e["kind"]))
        else:
            # Grid mode with thumbnails for images
            self.fu_grid_canvas.pack(side="left", fill="both", expand=True)
            self.fu_grid_scroll.pack(side="right", fill="y")
            cols = 5
            for i, e in enumerate(self._fu_entries):
                r, c = i // cols, i % cols
                cell = tk.Frame(self.fu_grid_inner, bg=PANEL,
                                 highlightbackground=BG3, highlightthickness=1,
                                 padx=4, pady=4)
                cell.grid(row=r, column=c, padx=3, pady=3, sticky="nsew")
                cv = tk.Canvas(cell, width=80, height=80, bg="#000005", highlightthickness=0)
                cv.pack()
                if e["kind"] == "DIR":
                    cv.create_text(40, 40, text="📁", font=("Consolas",36), fill=YELLOW)
                else:
                    n = e["name"].lower()
                    if n.endswith((".jpg",".jpeg",".png",".webp",".gif",".bmp")):
                        self._fu_load_thumb_async(e, cv)
                    else:
                        cv.create_text(40, 40, text=self._fp_file_icon(e["name"]),
                                        font=("Consolas",32))
                tk.Label(cell, text=e["name"][:12],
                          bg=PANEL, fg=TEXT, font=("Consolas",7)).pack()
                # Click handlers
                for w in (cell, cv):
                    w.bind("<Double-1>", lambda ev, x=e: self._fu_grid_dbl(x))
                    w.bind("<Button-1>", lambda ev, x=e: self._fu_grid_click(x))
                    w.bind("<Button-3>", lambda ev, x=e: self._fu_grid_ctx(ev, x))

    def _fu_load_thumb_async(self, entry, canvas):
        path = self._fu_current()["path"].rstrip("/") + "/" + entry["name"]
        cached = self._fu_thumb_cache.get(path)
        if cached:
            canvas.create_image(40, 40, image=cached)
            canvas.image = cached
            return
        def _do():
            try:
                tmp = os.path.join(_project_root(),
                                    "_fu_thumbs", os.path.basename(path))
                os.makedirs(os.path.dirname(tmp), exist_ok=True)
                if not os.path.exists(tmp):
                    self._adb(["pull", path, tmp], timeout=60)
                from PIL import Image, ImageTk
                img = Image.open(tmp); img.thumbnail((80,80))
                photo = ImageTk.PhotoImage(img)
                self._fu_thumb_cache[path] = photo
                def _ui():
                    try:
                        canvas.create_image(40, 40, image=photo)
                        canvas.image = photo
                    except Exception: pass
                self.root.after(0, _ui)
            except Exception: pass
        threading.Thread(target=_do, daemon=True).start()

    def _fu_grid_click(self, entry):
        # Update preview
        self._fu_preview_entry(entry)
        # Track selection (single)
        self._fu_grid_selected = entry

    def _fu_grid_dbl(self, entry):
        if entry["kind"] == "DIR":
            self._fu_nav(self._fu_current()["path"].rstrip("/") + "/" + entry["name"])
        else:
            self._fu_open_viewer_for(entry)

    def _fu_grid_ctx(self, event, entry):
        self._fu_grid_selected = entry
        self._fu_ctx(event)

    # ─── Preview ───
    def _fu_preview_entry(self, entry):
        path = self._fu_current()["path"].rstrip("/") + "/" + entry["name"]
        info = f"📄 {entry['name']}\n{entry['kind']} • {entry['size']}\n{path}"
        self.fu_pv_info.configure(text=info[:300])
        self.fu_pv_canvas.delete("all")
        n = entry["name"].lower()
        if n.endswith((".jpg",".jpeg",".png",".webp",".gif",".bmp")):
            def _do():
                tmp = os.path.join(_project_root(),
                                    "_fu_thumbs", entry["name"])
                os.makedirs(os.path.dirname(tmp), exist_ok=True)
                if not os.path.exists(tmp):
                    self._adb(["pull", path, tmp], timeout=30)
                try:
                    from PIL import Image, ImageTk
                    img = Image.open(tmp); img.thumbnail((180,180))
                    photo = ImageTk.PhotoImage(img)
                    self._fu_pv_image_ref = photo
                    def _ui():
                        try:
                            self.fu_pv_canvas.create_image(90, 90, image=photo)
                        except Exception: pass
                    self.root.after(0, _ui)
                except Exception: pass
            threading.Thread(target=_do, daemon=True).start()

    def _fu_dbl(self):
        sel = self.fu_list_tree.selection()
        if not sel: return
        idx = self.fu_list_tree.index(sel[0])
        if idx < len(self._fu_entries):
            e = self._fu_entries[idx]
            if e["kind"] == "DIR":
                self._fu_nav(self._fu_current()["path"].rstrip("/") + "/" + e["name"])
            else:
                self._fu_preview_entry(e)

    def _fu_ctx(self, event):
        m = tk.Menu(self.root, tearoff=0, bg=PANEL, fg=TEXT)
        for label, cmd in [
            ("👁 Open viewer", self._fu_open_viewer),
            ("✏ Edit text", self._fu_open_editor),
            ("⬇ Pull", self._fu_pull),
            ("🗑 Delete", self._fu_delete),
            ("✏ Rename", self._fu_rename),
            ("#️⃣ Hash", self._fu_hash),
            ("📷 EXIF view", self._fu_exif_view),
            ("📷 QR share", self._fu_qr_share),
            ("➕ Open in new tab", self._fu_open_in_new_tab),
        ]:
            m.add_command(label=label, command=cmd)
        try: m.tk_popup(event.x_root, event.y_root)
        finally: m.grab_release()

    def _fu_get_selected(self):
        # From list view
        if self.fu_view.get() == "list":
            paths = []
            for iid in self.fu_list_tree.selection():
                idx = self.fu_list_tree.index(iid)
                if idx < len(self._fu_entries):
                    paths.append(self._fu_current()["path"].rstrip("/") + "/" + self._fu_entries[idx]["name"])
            return paths
        else:
            # Grid: last clicked
            if hasattr(self, "_fu_grid_selected"):
                return [self._fu_current()["path"].rstrip("/") + "/" + self._fu_grid_selected["name"]]
            return []

    def _fu_open_in_new_tab(self):
        paths = self._fu_get_selected()
        for p in paths:
            self._fu_new_tab(p)

    # ─── Image viewer (popup with zoom) ───
    def _fu_open_viewer(self):
        paths = self._fu_get_selected()
        if not paths: return
        path = paths[0]
        n = os.path.basename(path).lower()
        if not n.endswith((".jpg",".jpeg",".png",".webp",".gif",".bmp")): return
        self._fu_open_viewer_for({"name":os.path.basename(path)})

    def _fu_open_viewer_for(self, entry):
        path = self._fu_current()["path"].rstrip("/") + "/" + entry["name"]
        tmp = os.path.join(_project_root(),
                            "_fu_thumbs", entry["name"])
        os.makedirs(os.path.dirname(tmp), exist_ok=True)
        if not os.path.exists(tmp):
            self._adb(["pull", path, tmp], timeout=60)
        try:
            from PIL import Image, ImageTk
            img = Image.open(tmp)
            d = tk.Toplevel(self.root)
            d.title(f"🖼 {entry['name']} ({img.size[0]}x{img.size[1]})")
            d.configure(bg=BG)
            zoom = [1.0]; rotation = [0]
            cv = tk.Canvas(d, bg="#000005", highlightthickness=0)
            cv.pack(fill="both", expand=True)
            def render():
                w_max, h_max = 1000, 700
                disp = img.copy()
                if rotation[0]:
                    disp = disp.rotate(-rotation[0], expand=True)
                w, h = disp.size
                disp.thumbnail((int(w_max*zoom[0]), int(h_max*zoom[0])))
                photo = ImageTk.PhotoImage(disp)
                cv.delete("all")
                cv.image = photo
                cv.create_image(disp.size[0]//2, disp.size[1]//2, image=photo)
                cv.configure(width=disp.size[0], height=disp.size[1])
            render()
            tb = tk.Frame(d, bg=BG3); tb.pack(fill="x")
            tk.Button(tb, text="🔍 Zoom +", command=lambda:(zoom.__setitem__(0,zoom[0]*1.25), render()),
                      bg=BG3, fg=GREEN, font=FONT_B, relief="flat", padx=6).pack(side="left", padx=2, pady=4)
            tk.Button(tb, text="🔍 Zoom -", command=lambda:(zoom.__setitem__(0,zoom[0]*0.8), render()),
                      bg=BG3, fg=GREEN, font=FONT_B, relief="flat", padx=6).pack(side="left", padx=2, pady=4)
            tk.Button(tb, text="↶ Rotate L", command=lambda:(rotation.__setitem__(0,(rotation[0]-90)%360), render()),
                      bg=BG3, fg=BLUE, font=FONT_B, relief="flat", padx=6).pack(side="left", padx=2, pady=4)
            tk.Button(tb, text="↷ Rotate R", command=lambda:(rotation.__setitem__(0,(rotation[0]+90)%360), render()),
                      bg=BG3, fg=BLUE, font=FONT_B, relief="flat", padx=6).pack(side="left", padx=2, pady=4)
            tk.Button(tb, text="📷 EXIF", command=lambda: self._fu_show_exif(tmp),
                      bg=BG3, fg=YELLOW, font=FONT_B, relief="flat", padx=6).pack(side="left", padx=2, pady=4)
            tk.Button(tb, text="💾 Save as", command=lambda: self._fu_save_as(tmp),
                      bg=BG3, fg=PURPLE, font=FONT_B, relief="flat", padx=6).pack(side="left", padx=2, pady=4)
        except Exception as e:
            messagebox.showerror("❌", str(e))

    def _fu_show_exif(self, local_path):
        try:
            from PIL import Image
            from PIL.ExifTags import TAGS
            img = Image.open(local_path)
            exif = img._getexif() or {}
            lines = []
            for tag, val in exif.items():
                name = TAGS.get(tag, tag)
                lines.append(f"{name}: {val}")
            self._show_popup("📷 EXIF data", "\n".join(lines) or "(no EXIF)")
        except Exception as e:
            messagebox.showinfo("📷", f"No EXIF or error: {e}")

    def _fu_save_as(self, local):
        dest = filedialog.asksaveasfilename(initialfile=os.path.basename(local))
        if dest:
            shutil.copy(local, dest)
            messagebox.showinfo("💾", f"Saved to {dest}")

    # ─── Inline text editor ───
    def _fu_open_editor(self):
        paths = self._fu_get_selected()
        if not paths: return
        path = paths[0]
        tmp = os.path.join(_project_root(),
                            "_fu_edit", os.path.basename(path))
        os.makedirs(os.path.dirname(tmp), exist_ok=True)
        self._adb(["pull", path, tmp], timeout=60)
        try:
            with open(tmp, encoding="utf-8", errors="replace") as f: content = f.read()
        except Exception as e:
            messagebox.showerror("❌", str(e)); return
        d = tk.Toplevel(self.root); d.title(f"✏ {os.path.basename(path)}")
        d.geometry("900x600"); d.configure(bg=BG)
        text = scrolledtext.ScrolledText(d, bg="#020208", fg=TEXT, font=("Consolas",10),
                                          insertbackground=GREEN, relief="flat")
        text.pack(fill="both", expand=True, padx=8, pady=8)
        text.insert("1.0", content)
        bb = tk.Frame(d, bg=BG); bb.pack(fill="x", pady=4)
        def _save():
            try:
                new = text.get("1.0","end-1c")
                with open(tmp, "w", encoding="utf-8") as f: f.write(new)
                self._adb(["push", tmp, path], timeout=60)
                self._show_toast(f"💾 Saved → {path}")
            except Exception as e:
                messagebox.showerror("❌", str(e))
        tk.Button(bb, text="💾 Save & push", command=_save,
                  bg="#0d0d20", fg=GREEN, font=FONT_B, relief="flat", padx=12, pady=4).pack(side="left", padx=8)
        tk.Button(bb, text="✗ Close (no save)", command=d.destroy,
                  bg="#0d0d20", fg=RED, font=FONT_B, relief="flat", padx=12, pady=4).pack(side="left", padx=8)

    def _show_toast(self, msg):
        # Simple status update fallback
        try: self.fu_status.set(msg)
        except Exception: pass
        try: messagebox.showinfo("ℹ", msg)
        except Exception: pass

    # ─── Smart folders ───
    def _fu_smart(self, kind):
        path = self._fu_current()["path"]
        def _do():
            self.fu_status.set(f"🌟 {kind} scan...")
            results = []
            if kind == "recent":
                out, _, _ = self._adb(["shell","find",path,"-type","f","-mtime","-7","-printf","%T+ %p\\n"], timeout=120)
                results = sorted((out or "").splitlines(), reverse=True)[:200]
            elif kind == "large":
                out, _, _ = self._adb(["shell","find",path,"-type","f","-size","+50M","-printf","%s %p\\n"], timeout=120)
                results = sorted((out or "").splitlines(), key=lambda l: -int(l.split(maxsplit=1)[0] or 0))[:200]
            elif kind == "duplicates":
                out, _, _ = self._shell(f"find {path} -type f -size +500k -exec md5sum {{}} \\; | sort", timeout=600)
                # group by hash
                from collections import defaultdict
                groups = defaultdict(list)
                for line in (out or "").splitlines():
                    parts = line.strip().split(None, 1)
                    if len(parts) == 2:
                        groups[parts[0]].append(parts[1])
                results = []
                for h, files in groups.items():
                    if len(files) > 1:
                        results.append(f"=== {h} ({len(files)} copies) ===")
                        results.extend(f"  {f}" for f in files)
            elif kind == "photos":
                out, _, _ = self._adb(["shell","find",path,"-iname","*.jpg","-o","-iname","*.png","-o","-iname","*.webp"], timeout=60)
                results = (out or "").splitlines()
            elif kind == "videos":
                out, _, _ = self._adb(["shell","find",path,"-iname","*.mp4","-o","-iname","*.mkv","-o","-iname","*.mov","-o","-iname","*.webm"], timeout=60)
                results = (out or "").splitlines()
            elif kind == "archives":
                out, _, _ = self._adb(["shell","find",path,"-iname","*.zip","-o","-iname","*.tar*","-o","-iname","*.7z","-o","-iname","*.rar"], timeout=60)
                results = (out or "").splitlines()
            self._show_popup(f"🌟 Smart: {kind} ({len(results)})", "\n".join(results))
            self.fu_status.set(f"🌟 {len(results)} matches")
        threading.Thread(target=_do, daemon=True).start()

    # ─── Folder sync ───
    def _fu_sync_to_pc(self):
        pc = filedialog.askdirectory(title="PC destination")
        if not pc: return
        phone = self._fu_current()["path"]
        if not messagebox.askyesno("📥 Mirror to PC",
            f"Copy ALL files from\n  📱 {phone}\nto\n  💻 {pc}\n\n(existing PC files overwritten)"): return
        def _do():
            self._start_prog()
            self.fu_status.set("Mirror → PC...")
            self._adb(["pull", phone, pc], timeout=3600)
            self._stop_prog()
            self.fu_status.set("✅ Mirror done")
        threading.Thread(target=_do, daemon=True).start()

    def _fu_sync_to_phone(self):
        pc = filedialog.askdirectory(title="PC source")
        if not pc: return
        phone = self._fu_current()["path"]
        if not messagebox.askyesno("📤 Mirror to phone",
            f"Copy ALL files from\n  💻 {pc}\nto\n  📱 {phone}"): return
        def _do():
            self._start_prog()
            self.fu_status.set("Mirror → phone...")
            self._adb(["push", pc, phone], timeout=3600)
            self._stop_prog()
            self.fu_status.set("✅ Mirror done")
            self._fu_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fu_sync_two_way(self):
        pc = filedialog.askdirectory(title="PC folder")
        if not pc: return
        phone = self._fu_current()["path"]
        if not messagebox.askyesno("↔ Two-way",
            f"Sync newer files between:\n  📱 {phone}\n  💻 {pc}\n\n(Requires rclone for proper sync)"):
            return
        def _do():
            self._start_prog()
            if shutil.which("rclone"):
                # Use rclone bisync (most reliable)
                subprocess.Popen(["rclone","bisync",f"adb:{phone}",pc],
                                  creationflags=NO_WINDOW)
                self.fu_status.set("↔ rclone bisync started")
            else:
                # Fallback: simple newer-wins
                self.fu_status.set("⚠ rclone not installed — using basic sync")
                self._adb(["pull","-a", phone, pc], timeout=3600)
                self._adb(["push","--sync", pc, phone], timeout=3600)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ─── EXIF tools ───
    def _fu_exif_view(self):
        paths = self._fu_get_selected()
        if not paths: return
        for p in paths[:1]:
            tmp = os.path.join(_project_root(),
                                "_fu_thumbs", os.path.basename(p))
            os.makedirs(os.path.dirname(tmp), exist_ok=True)
            if not os.path.exists(tmp):
                self._adb(["pull", p, tmp], timeout=60)
            self._fu_show_exif(tmp)

    def _fu_exif_strip(self):
        paths = self._fu_get_selected()
        if not paths: return
        if not messagebox.askyesno("🧹","Remove EXIF metadata from selected images?"): return
        def _do():
            from PIL import Image
            for p in paths:
                tmp = os.path.join(_project_root(),
                                    "_fu_thumbs", os.path.basename(p))
                self._adb(["pull", p, tmp], timeout=60)
                try:
                    img = Image.open(tmp)
                    data = list(img.getdata())
                    clean = Image.new(img.mode, img.size)
                    clean.putdata(data)
                    clean.save(tmp)
                    self._adb(["push", tmp, p], timeout=60)
                    self.fu_status.set(f"🧹 Stripped EXIF: {os.path.basename(p)}")
                except Exception as e:
                    self.fu_status.set(f"❌ {e}")
        threading.Thread(target=_do, daemon=True).start()

    # ─── QR share ───
    def _fu_qr_share(self):
        paths = self._fu_get_selected()
        if not paths: return
        try:
            import qrcode
            from PIL import ImageTk
        except ImportError:
            messagebox.showerror("❌","pip install qrcode[pil]"); return
        path = paths[0]
        # Pull to share folder + serve via HTTP
        share_dir = os.path.join(_project_root(),"qr_share")
        os.makedirs(share_dir, exist_ok=True)
        local = os.path.join(share_dir, os.path.basename(path))
        def _do():
            self._adb(["pull", path, local], timeout=120)
            # Spin a tiny HTTP server
            try:
                import http.server
                import socketserver
                import socket
                os.chdir(share_dir)
                port = 8765
                # Reuse existing if started
                if not getattr(self, "_fu_qr_srv", None):
                    handler = http.server.SimpleHTTPRequestHandler
                    self._fu_qr_srv = socketserver.TCPServer(("0.0.0.0", port), handler)
                    threading.Thread(target=self._fu_qr_srv.serve_forever, daemon=True).start()
                ip = socket.gethostbyname(socket.gethostname())
                url = f"http://{ip}:{port}/{os.path.basename(path)}"
                qr = qrcode.QRCode(box_size=8, border=2)
                qr.add_data(url); qr.make()
                img = qr.make_image(fill_color="white", back_color="black")
                d = tk.Toplevel(self.root); d.title("📷 QR Share"); d.configure(bg=BG)
                photo = ImageTk.PhotoImage(img)
                tk.Label(d, image=photo, bg=BG).pack(padx=10, pady=10)
                d.photo = photo
                tk.Label(d, text=f"Scan to download:\n{url}",
                          bg=BG, fg=GREEN, font=FONT_B, justify="center").pack(pady=8)
                tk.Button(d, text="📋 Copy URL", command=lambda: (self.root.clipboard_clear(), self.root.clipboard_append(url)),
                          bg="#0d0d20", fg=BLUE, font=FONT_B, relief="flat").pack(pady=4)
            except Exception as e:
                self.root.after(0, lambda err=e: messagebox.showerror("❌", str(err)))
        threading.Thread(target=_do, daemon=True).start()

    # ─── AI rename ───
    def _fu_ai_rename(self):
        paths = self._fu_get_selected()
        if not paths: return
        def _do():
            for p in paths[:5]:  # limit
                # Pull a thumb
                tmp = os.path.join(_project_root(),
                                    "_fu_thumbs", os.path.basename(p))
                os.makedirs(os.path.dirname(tmp), exist_ok=True)
                if not os.path.exists(tmp):
                    self._adb(["pull", p, tmp], timeout=60)
                # Ask AI for suggestion
                ext = os.path.splitext(p)[1]
                prompt = f"Suggest a short descriptive filename (no extension, no spaces, kebab-case) for a file named '{os.path.basename(p)}'. Return ONLY the new name."
                if hasattr(self, "_ai_call"):
                    suggestion = self._ai_call("You name files concisely.", prompt, 50).strip().split("\n")[0]
                    suggestion = "".join(c for c in suggestion if c.isalnum() or c in "-_")[:40]
                    if suggestion:
                        newp = os.path.dirname(p) + "/" + suggestion + ext
                        self._adb(["shell","mv",p,newp], timeout=10)
                        self.fu_status.set(f"🤖 {os.path.basename(p)} → {suggestion}{ext}")
            self._fu_refresh()
        threading.Thread(target=_do, daemon=True).start()

    # ─── Workspace ───
    def _fu_save_workspace(self):
        try:
            p = os.path.join(_project_root(), ".fu_workspace.json")
            data = {"tabs": [t["path"] for t in self._fu_tabs], "active": self._fu_active_idx}
            with open(p,"w",encoding="utf-8") as f: json.dump(data, f)
            self.fu_status.set(f"💾 Saved {len(self._fu_tabs)} tabs")
        except Exception as e:
            self.fu_status.set(f"❌ {e}")

    def _fu_load_workspace(self):
        p = os.path.join(_project_root(), ".fu_workspace.json")
        if not os.path.exists(p):
            messagebox.showinfo("📂","No saved workspace"); return
        try:
            with open(p, encoding="utf-8") as f: data = json.load(f)
            self._fu_tabs = [{"path":pth,"history":[pth],"hist_idx":0} for pth in data["tabs"]]
            self._fu_active_idx = min(data["active"], len(self._fu_tabs)-1)
            self.fu_path_var.set(self._fu_tabs[self._fu_active_idx]["path"])
            self._fu_render_tabs(); self._fu_refresh()
            self.fu_status.set(f"📂 Loaded {len(self._fu_tabs)} tabs")
        except Exception as e:
            self.fu_status.set(f"❌ {e}")

    # ─── Action wrappers (reuse Files Pro logic) ───
    def _fu_pull(self):
        paths = self._fu_get_selected()
        if not paths: return
        dest = filedialog.askdirectory(title="Pull to")
        if not dest: return
        def _do():
            for p in paths:
                self._adb(["pull", p, os.path.join(dest, os.path.basename(p))], timeout=600)
            self.fu_status.set(f"⬇ Pulled {len(paths)}")
        threading.Thread(target=_do, daemon=True).start()

    def _fu_push(self):
        files = filedialog.askopenfilenames(title="Push files")
        if not files: return
        def _do():
            for f in files:
                self._adb(["push", f, self._fu_current()["path"]], timeout=600)
            self.fu_status.set(f"⬆ Pushed {len(files)}")
            self._fu_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fu_delete(self):
        paths = self._fu_get_selected()
        if not paths: return
        if not messagebox.askyesno("🗑", f"Delete {len(paths)} items?"): return
        def _do():
            for p in paths: self._adb(["shell","rm","-rf",p], timeout=60)
            self._fu_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fu_new_folder(self):
        name = simpledialog.askstring("New","Folder name:", parent=self.root)
        if not name: return
        self._adb(["shell","mkdir","-p", self._fu_current()["path"].rstrip("/")+"/"+name], timeout=10)
        self._fu_refresh()

    def _fu_rename(self):
        paths = self._fu_get_selected()
        if len(paths) != 1: return
        new = simpledialog.askstring("Rename","New name:", parent=self.root,
                                      initialvalue=os.path.basename(paths[0]))
        if not new: return
        newpath = os.path.dirname(paths[0]) + "/" + new
        self._adb(["shell","mv",paths[0],newpath], timeout=10)
        self._fu_refresh()

    def _fu_zip(self):
        paths = self._fu_get_selected()
        if not paths: return
        name = simpledialog.askstring("Zip","Archive name (no .zip):", parent=self.root, initialvalue="archive")
        if not name: return
        def _do():
            out_zip = self._fu_current()["path"].rstrip("/") + "/" + name + ".zip"
            cmd = f"cd {self._fu_current()['path']} && zip -r {out_zip} " + " ".join(f"'{os.path.basename(p)}'" for p in paths)
            self._adb(["shell", cmd], timeout=600)
            self._fu_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fu_unzip(self):
        paths = self._fu_get_selected()
        if len(paths) != 1: return
        def _do():
            self._shell(f"cd '{self._fu_current()['path']}' && unzip -o '{paths[0]}'", timeout=600)
            self._fu_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fu_hash(self):
        paths = self._fu_get_selected()
        if not paths: return
        def _do():
            results = []
            for p in paths:
                for algo in ("md5sum","sha256sum"):
                    out, _, _ = self._adb(["shell",algo,p], timeout=120)
                    results.append(f"{algo}: {out.strip()}")
                results.append("")
            self._show_popup("#️⃣ Hashes", "\n".join(results))
        threading.Thread(target=_do, daemon=True).start()

    def _fu_chmod(self):
        paths = self._fu_get_selected()
        if not paths: return
        mode = simpledialog.askstring("chmod","Octal mode:", parent=self.root, initialvalue="755")
        if not mode: return
        def _do():
            for p in paths: self._adb(["shell","chmod",mode,p], timeout=10)
            self._fu_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _fu_search(self):
        q = simpledialog.askstring("Search","Glob (e.g. *.jpg):", parent=self.root, initialvalue="*.jpg")
        if not q: return
        def _do():
            out, _, _ = self._adb(["shell","find",self._fu_current()["path"],"-iname",q], timeout=120)
            results = (out or "").splitlines()
            self._show_popup(f"🔍 {len(results)} for {q}", "\n".join(results[:500]))
        threading.Thread(target=_do, daemon=True).start()

    def _fu_diff(self):
        paths = self._fu_get_selected()
        if len(paths) != 2:
            messagebox.showinfo("🆚","Select exactly 2 files"); return
        def _do():
            # Pull both
            t1 = os.path.join(_project_root(), "_diff_a")
            t2 = os.path.join(_project_root(), "_diff_b")
            self._adb(["pull", paths[0], t1], timeout=120)
            self._adb(["pull", paths[1], t2], timeout=120)
            try:
                import difflib
                with open(t1, encoding="utf-8", errors="replace") as f: a = f.readlines()
                with open(t2, encoding="utf-8", errors="replace") as f: b = f.readlines()
                diff = "\n".join(difflib.unified_diff(a, b,
                    fromfile=os.path.basename(paths[0]),
                    tofile=os.path.basename(paths[1]), lineterm=""))
                self._show_popup("🆚 Diff", diff or "(identical)")
            except Exception as e:
                self._show_popup("🆚 Diff", f"Binary diff:\n{e}")
        threading.Thread(target=_do, daemon=True).start()
