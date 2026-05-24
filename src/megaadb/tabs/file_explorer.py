"""File Explorer tab (original v7.0 'Files' tab) — sidebar shortcuts + tree + action bar.

Owns _navigate + _go_up + _refresh_files + all _file_* helpers + _pull_selected
+ _push_file + _delete_selected + _create_folder + _rename_item + _copy_path
+ _search_files + _disk_usage + _zip_selected + _view_file + _file_properties
+ _open_in_pc.

Other tabs (whatsapp, display, device_info) call self._navigate /
self._take_screenshot via MRO. _take_screenshot lives in device_info mixin.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
Phase 2C: file-browser helpers consolidated from main into this mixin.
"""

from __future__ import annotations

import os
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, PANEL, ACCENT,
    BLUE, GREEN, SUBTEXT, TEXT,
    FONT, FONT_B,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class FileExplorerTabMixin(TabMixinBase):
    """Adds the '📁 Files' tab to MegaADB."""

    def _tab_file_explorer(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📁 Files")

        # Path bar
        pb = tk.Frame(frame, bg=BG3, pady=5)
        pb.pack(fill="x", padx=4, pady=(4,0))
        self._btn(pb, "⬆ Up", self._go_up).pack(side="left", padx=3)
        self._btn(pb, "🏠", lambda: self._navigate("/sdcard")).pack(side="left", padx=2)
        self._btn(pb, "🔄", self._refresh_files).pack(side="left", padx=2)
        self._btn(pb, "📸 Screenshot", self._take_screenshot, "P.TButton").pack(side="left", padx=2)
        self._btn(pb, "📂 Open in PC", self._open_in_pc).pack(side="left", padx=2)

        pe, self.path_var = self._entry(pb, self.path_var, width=55)
        pe.pack(side="left", padx=8, ipady=4, fill="x", expand=True)
        pe.bind("<Return>", lambda e: self._navigate(self.path_var.get()))
        self._btn(pb, "Go →", lambda: self._navigate(self.path_var.get())).pack(side="left", padx=4)

        # Body
        body = tk.Frame(frame, bg=BG)
        body.pack(fill="both", expand=True, padx=4, pady=4)

        # Sidebar shortcuts
        sb = tk.Frame(body, bg=BG3, width=155)
        sb.pack(side="left", fill="y", padx=(0,4))
        sb.pack_propagate(False)
        tk.Label(sb, text="📌 Quick Access", bg=BG3, fg=GREEN, font=FONT_B).pack(pady=8)
        shorts = [
            ("📱 /sdcard", "/sdcard"), ("💬 WhatsApp", "/sdcard/Android/media/com.whatsapp/WhatsApp"),
            ("💼 WA Biz", "/sdcard/Android/media/com.whatsapp.w4b/WhatsApp Business"),
            ("📷 DCIM", "/sdcard/DCIM"), ("🖼 Pictures", "/sdcard/Pictures"),
            ("🎵 Music", "/sdcard/Music"), ("📥 Downloads", "/sdcard/Download"),
            ("🎬 Movies", "/sdcard/Movies"), ("🤖 Android", "/sdcard/Android"),
            ("📦 APKs", "/sdcard/Download"), ("🗂 Documents", "/sdcard/Documents"),
            ("💾 Root /", "/"), ("⚙ System", "/system"), ("💿 Data", "/data"),
        ]
        for name, path in shorts:
            tk.Button(sb, text=name, bg=BG3, fg=TEXT, font=("Consolas",8), relief="flat",
                     anchor="w", command=lambda p=path: self._navigate(p),
                     activebackground=ACCENT, activeforeground=GREEN
                     ).pack(fill="x", padx=4, pady=1, ipady=3)

        # File tree
        tf, self.file_tree = self._make_tree(body,
            ("Name","Type","Size","Date","Permissions"),
            (320, 90, 90, 130, 120))
        tf.pack(side="left", fill="both", expand=True)
        self.file_tree.bind("<Double-1>", self._file_dbl_click)
        self.file_tree.bind("<Button-3>", self._file_ctx)

        # Action bar
        ab = tk.Frame(frame, bg="#070712", pady=5)
        ab.pack(fill="x", padx=4)
        for txt, cmd, sty in [
            ("⬇ Pull", self._pull_selected, "G.TButton"),
            ("⬆ Push", self._push_file, "B.TButton"),
            ("🗑 Delete", self._delete_selected, "R.TButton"),
            ("📁 New Folder", self._create_folder, "TButton"),
            ("✏ Rename", self._rename_item, "TButton"),
            ("📋 Copy Path", self._copy_path, "TButton"),
            ("🔍 Search", self._search_files, "Y.TButton"),
            ("📊 Disk Usage", self._disk_usage, "O.TButton"),
            ("🗜 Zip", self._zip_selected, "P.TButton"),
            ("📝 View File", self._view_file, "TButton"),
        ]:
            self._btn(ab, txt, cmd, sty).pack(side="left", padx=2)

        self.file_info_var = tk.StringVar(value="Ready")
        tk.Label(ab, textvariable=self.file_info_var, bg="#070712", fg=SUBTEXT, font=("Consolas",8)).pack(side="right", padx=10)

    # ── File browser helpers (also called by whatsapp.browse_wa via MRO) ──

    def _navigate(self, path):
        self.current_path = path
        self.path_var.set(path)
        self._refresh_files()

    def _go_up(self):
        p = self.current_path.rsplit("/", 1)[0] or "/"
        if p != self.current_path:
            self._navigate(p)

    def _refresh_files(self):
        dev = self._dev()
        if not dev:
            self.root.after(0, lambda: self.file_info_var.set("⚠ No device connected — plug in phone and press 🔄"))
            return
        threading.Thread(target=self._load_files_thread, daemon=True).start()

    def _load_files_thread(self):
        out, _, _ = self._adb(["shell", f"ls -la '{self.current_path}' 2>/dev/null"])
        self.root.after(0, lambda: self._populate_files(out))

    def _populate_files(self, output):
        for i in self.file_tree.get_children(): self.file_tree.delete(i)
        if not output:
            self.file_info_var.set("Empty or permission denied")
            return
        count = 0
        for line in output.split('\n'):
            line = line.strip()
            if not line or line.startswith('total'): continue
            parts = line.split(None, 7)
            if len(parts) < 8: continue
            perms, _, _, _, size = parts[0], parts[1], parts[2], parts[3], parts[4]
            date_str = f"{parts[5]} {parts[6]}"
            name = parts[7] if len(parts)>7 else parts[-1]
            if name in ('.', '..'): continue
            if '->' in name: name = name.split('->')[0].strip()
            if perms.startswith('d'): ftype = "📁 Folder"
            elif perms.startswith('l'): ftype = "🔗 Link"
            else:
                ext = os.path.splitext(name)[1].lower()
                ftype = {"jpg":"🖼 Image","jpeg":"🖼 Image","png":"🖼 Image","gif":"🖼 Image","webp":"🖼 Image",
                         "mp4":"🎥 Video","mkv":"🎥 Video","avi":"🎥 Video","mov":"🎥 Video","3gp":"🎥 Video",
                         "mp3":"🎵 Audio","wav":"🎵 Audio","aac":"🎵 Audio","ogg":"🎵 Audio","flac":"🎵 Audio",
                         "db":"🗃 Database","sqlite":"🗃 Database","apk":"📦 APK","pdf":"📄 PDF",
                         "zip":"🗜 Archive","rar":"🗜 Archive","tar":"🗜 Archive","gz":"🗜 Archive",
                         "txt":"📝 Text","log":"📝 Log","xml":"📝 XML","json":"📝 JSON",
                         "vcf":"👤 Contact"}.get(ext.lstrip('.'), "📄 File")
            try:
                si = int(size)
                if si>1<<30: ss=f"{si/1<<30:.1f}GB"
                elif si>1<<20: ss=f"{si/1<<20:.1f}MB"
                elif si>1<<10: ss=f"{si/1<<10:.1f}KB"
                else: ss=f"{si}B"
            except (ValueError, TypeError, AttributeError): ss=size
            self.file_tree.insert("","end", values=(name, ftype, ss, date_str, perms))
            count += 1
        self.file_info_var.set(f"{count} items  |  {self.current_path}")

    def _file_dbl_click(self, e):
        sel = self.file_tree.selection()
        if not sel: return
        v = self.file_tree.item(sel[0])["values"]
        if "Folder" in str(v[1]) or "Link" in str(v[1]):
            self._navigate(f"{self.current_path.rstrip('/')}/{v[0]}")

    def _file_ctx(self, e):
        m = tk.Menu(self.root, tearoff=0, bg=PANEL, fg=TEXT, activebackground=BLUE, font=FONT)
        m.add_command(label="⬇ Pull to PC", command=self._pull_selected)
        m.add_command(label="📋 Copy Path", command=self._copy_path)
        m.add_command(label="📝 View Content", command=self._view_file)
        m.add_separator()
        m.add_command(label="✏ Rename", command=self._rename_item)
        m.add_command(label="🗑 Delete", command=self._delete_selected)
        m.add_command(label="📊 Properties", command=self._file_properties)
        m.add_command(label="🗜 Zip", command=self._zip_selected)
        m.post(e.x_root, e.y_root)

    def _pull_selected(self):
        sel = self.file_tree.selection()
        if not sel: return messagebox.showwarning("⚠","Select a file/folder first!")
        dest = filedialog.askdirectory(title="Save to PC:")
        if not dest: return
        threading.Thread(target=self._pull_thread, args=(sel, dest), daemon=True).start()

    def _pull_thread(self, sel, dest):
        self._start_prog()
        for iid in sel:
            name = self.file_tree.item(iid)["values"][0]
            src = f"{self.current_path.rstrip('/')}/{name}"
            self._setstatus(f"Pulling {name}…")
            self._adb(["pull", src, dest], timeout=300)
        self._stop_prog()
        self._setstatus(f"✅ {len(sel)} item(s) pulled!")
        self.root.after(0, lambda: messagebox.showinfo("✅","Files pulled to PC!"))

    def _push_file(self):
        files = filedialog.askopenfilenames(title="Choose files to push to phone")
        if not files: return
        threading.Thread(target=self._push_thread, args=(files,), daemon=True).start()

    def _push_thread(self, files):
        self._start_prog()
        for f in files:
            self._setstatus(f"Pushing {os.path.basename(f)}…")
            self._adb(["push", f, f"{self.current_path.rstrip('/')}/{os.path.basename(f)}"], timeout=300)
        self._stop_prog()
        self._setstatus(f"✅ {len(files)} file(s) pushed!")
        self.root.after(0, self._refresh_files)

    def _delete_selected(self):
        sel = self.file_tree.selection()
        if not sel: return
        if not messagebox.askyesno("⚠ Confirm",f"Delete {len(sel)} item(s)? This cannot be undone!"): return
        for iid in sel:
            name = self.file_tree.item(iid)["values"][0]
            self._shell(f"rm -rf '{self._sq(self.current_path.rstrip('/'))}/{self._sq(name)}'")
        self._refresh_files()

    def _create_folder(self):
        name = simpledialog.askstring("New Folder","Folder name:", parent=self.root)
        if name:
            self._shell(f"mkdir -p '{self._sq(self.current_path.rstrip('/'))}/{self._sq(name)}'")
            self._refresh_files()

    def _rename_item(self):
        sel = self.file_tree.selection()
        if not sel: return
        old = self.file_tree.item(sel[0])["values"][0]
        new = simpledialog.askstring("Rename",f"Rename '{old}' to:", initialvalue=old, parent=self.root)
        if new and new != old:
            base = self._sq(self.current_path.rstrip('/'))
            self._shell(f"mv '{base}/{self._sq(old)}' '{base}/{self._sq(new)}'")
            self._refresh_files()

    def _copy_path(self):
        sel = self.file_tree.selection()
        if sel:
            name = self.file_tree.item(sel[0])["values"][0]
            path = f"{self.current_path.rstrip('/')}/{name}"
            self.root.clipboard_clear(); self.root.clipboard_append(path)
            self._setstatus(f"📋 Copied: {path}")

    def _search_files(self):
        query = simpledialog.askstring("🔍 Search","Search filename (e.g. *.db):", parent=self.root)
        if not query: return
        threading.Thread(target=self._search_thread, args=(query,), daemon=True).start()

    def _search_thread(self, query):
        self._setstatus(f"🔍 Searching for {query}…")
        out, _, _ = self._shell(f"find /sdcard -name '{query}' 2>/dev/null | head -50")
        self.root.after(0, lambda: self._show_popup("Search Results", out or "Nothing found"))

    def _disk_usage(self):
        out, _, _ = self._shell("df -h")
        self._show_popup("💾 Disk Usage", out)

    def _zip_selected(self):
        sel = self.file_tree.selection()
        if not sel: return
        name = self.file_tree.item(sel[0])["values"][0]
        src = f"{self.current_path.rstrip('/')}/{name}"
        dst = f"{src}.zip"
        self._shell(f"cd '{self._sq(self.current_path)}' && zip -r '{self._sq(dst)}' '{self._sq(name)}' 2>/dev/null")
        self._refresh_files()
        self._setstatus(f"✅ Zipped: {dst}")

    def _view_file(self):
        sel = self.file_tree.selection()
        if not sel: return
        name = self.file_tree.item(sel[0])["values"][0]
        path = f"{self.current_path.rstrip('/')}/{name}"
        out, _, _ = self._shell(f"cat '{path}' 2>/dev/null | head -200")
        self._show_popup(f"📝 {name}", out or "(binary or empty)")

    def _file_properties(self):
        sel = self.file_tree.selection()
        if not sel: return
        name = self.file_tree.item(sel[0])["values"][0]
        path = f"{self.current_path.rstrip('/')}/{name}"
        out, _, _ = self._shell(f"ls -la '{path}' && stat '{path}' 2>/dev/null")
        self._show_popup(f"📊 {name}", out)

    def _open_in_pc(self):
        sel = self.file_tree.selection()
        if sel:
            name = self.file_tree.item(sel[0])["values"][0]
            path = f"{self.current_path.rstrip('/')}/{name}"
            dest = os.path.join(os.path.expanduser("~"), "Desktop", "ADB_Temp")
            os.makedirs(dest, exist_ok=True)
            def _pull_open(d=dest, p=path):
                self._adb(["pull", p, d], timeout=120)
                if sys.platform == "win32":
                    os.startfile(d)
                else:
                    subprocess.run(["xdg-open", d], check=False)
            threading.Thread(target=_pull_open, daemon=True).start()
