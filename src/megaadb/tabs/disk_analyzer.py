"""Disk Usage Analyzer tab — WinDirStat-style folder tree + treemap + cleanup.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import threading
import time
import webbrowser
from collections import defaultdict
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, PANEL, ENTRY_BG, BLUE, GREEN, ORANGE, SUBTEXT, TEXT,
    FONT, FONT_B, FONT_BIG, FONT_SM,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class DiskAnalyzerTabMixin(TabMixinBase):
    """Adds the '💽 Disk Analyzer' tab to MegaADB."""

    def _tab_disk_analyzer(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="💽 Disk Analyzer")

        tk.Label(frame, text="💽 Disk Usage Analyzer — kitna kaha ja raha hai",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame, text="Phone storage scan — folders/files size, treemap, by-extension, cleanup",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0,6))

        # Top bar: path + scan
        tb = tk.Frame(frame, bg=BG3, pady=4); tb.pack(fill="x", padx=8, pady=4)
        tk.Label(tb, text="Scan path:", bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=4)
        self.da_path = tk.StringVar(value="/sdcard")
        tk.Entry(tb, textvariable=self.da_path, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=40).pack(side="left", padx=2, fill="x", expand=True, ipady=3)
        for label, p in (("📱 /sdcard","/sdcard"),("📥 Download","/sdcard/Download"),
                          ("📷 DCIM","/sdcard/DCIM"),("🤖 Android","/sdcard/Android"),
                          ("💾 /data","/data")):
            self._btn(tb, label, lambda x=p: self.da_path.set(x), "B.TButton").pack(side="left", padx=1)
        self._btn(tb, "🔍 SCAN", lambda: self._da_scan(), "G.TButton").pack(side="left", padx=4)
        self._btn(tb, "⏹ Cancel", lambda: setattr(self,"_da_cancel",True), "R.TButton").pack(side="left", padx=2)

        # Quick storage info
        st = tk.Frame(frame, bg=PANEL,
                      highlightbackground=GREEN, highlightthickness=1,
                      padx=10, pady=6)
        st.pack(fill="x", padx=8, pady=4)
        self.da_storage_var = tk.StringVar(value="(click SCAN)")
        tk.Label(st, textvariable=self.da_storage_var,
                 bg=PANEL, fg=GREEN, font=("Consolas", 10, "bold"),
                 anchor="w", justify="left").pack(fill="x")

        # Body: left = tree+ext panel, right = treemap canvas
        body = tk.Frame(frame, bg=BG); body.pack(fill="both", expand=True, padx=8, pady=4)

        # Left side: tabbed (Tree / Top files / Extensions / Cleanup)
        left = tk.Frame(body, bg=BG, width=600)
        left.pack(side="left", fill="both", expand=True, padx=(0,4))
        left.pack_propagate(False)

        sub = ttk.Notebook(left); sub.pack(fill="both", expand=True)

        # Tab 1: Folder tree with size bars
        ft = ttk.Frame(sub, style="Dark.TFrame"); sub.add(ft, text="📁 Folders")
        ftf, self.da_tree = self._make_tree(ft,
            ("Folder","Size","%","Bar","Files"),
            (240, 80, 50, 140, 60))
        ftf.pack(fill="both", expand=True)
        self.da_tree.bind("<Double-1>", lambda e: self._da_drill_in())

        # Tab 2: Top files
        tf = ttk.Frame(sub, style="Dark.TFrame"); sub.add(tf, text="📏 Top Files")
        tff, self.da_topfiles = self._make_tree(tf,
            ("File","Size","Date"),
            (380, 100, 130))
        tff.pack(fill="both", expand=True)

        # Tab 3: By extension
        ef = ttk.Frame(sub, style="Dark.TFrame"); sub.add(ef, text="🔤 By extension")
        eff, self.da_extree = self._make_tree(ef,
            ("Extension","Count","Total size","%","Bar"),
            (90, 70, 110, 50, 200))
        eff.pack(fill="both", expand=True)

        # Tab 4: Cleanup suggestions
        cf = ttk.Frame(sub, style="Dark.TFrame"); sub.add(cf, text="🧹 Cleanup")
        ccol = tk.Frame(cf, bg=BG, padx=10, pady=10)
        ccol.pack(fill="x")
        tk.Label(ccol, text="🧹 Suggested cleanup targets — review before deleting!",
                 bg=BG, fg=ORANGE, font=FONT_B).pack(anchor="w")
        self.da_cleanup_var = tk.StringVar(value="(scan first)")
        tk.Label(cf, textvariable=self.da_cleanup_var, bg=BG, fg=TEXT,
                 font=("Consolas", 9), anchor="w", justify="left",
                 wraplength=580).pack(fill="x", padx=10, pady=4)
        cbtn = tk.Frame(cf, bg=BG); cbtn.pack(fill="x", padx=10, pady=8)
        self._btn(cbtn, "🗑 Clear all app caches",
                  lambda: self._da_clear_caches(), "R.TButton").pack(side="left", padx=2)
        self._btn(cbtn, "🖼 Clear thumbnail cache",
                  lambda: self._da_clear_thumbs(), "Y.TButton").pack(side="left", padx=2)
        self._btn(cbtn, "📂 Clear /sdcard/Download .tmp",
                  lambda: self._da_clear_tmp(), "P.TButton").pack(side="left", padx=2)
        self._btn(cbtn, "🤖 Clear .nomedia in Android dirs",
                  lambda: self._da_show_old_downloads(), "B.TButton").pack(side="left", padx=2)

        # Right: treemap canvas
        right = tk.Frame(body, bg=BG)
        right.pack(side="left", fill="both", expand=True)
        tk.Label(right, text="🟦 Treemap (click to drill in)",
                 bg=BG, fg=BLUE, font=FONT_B).pack(anchor="w")
        self.da_canvas = tk.Canvas(right, bg="#000005",
                                    highlightthickness=1, highlightbackground=GREEN)
        self.da_canvas.pack(fill="both", expand=True, pady=4)
        self.da_canvas.bind("<Button-1>", self._da_canvas_click)
        self.da_canvas.bind("<Configure>", lambda e: self._da_draw_treemap())

        # Bottom action bar
        ab = tk.Frame(frame, bg="#070712", pady=4); ab.pack(fill="x", padx=8, pady=4)
        self._btn(ab, "💾 Export CSV report",
                  lambda: self._da_export_csv(), "G.TButton").pack(side="left", padx=2)
        self._btn(ab, "📄 Export HTML report",
                  lambda: self._da_export_html(), "B.TButton").pack(side="left", padx=2)
        self._btn(ab, "🗑 Delete selected folder",
                  lambda: self._da_delete_selected(), "R.TButton").pack(side="left", padx=2)
        self._btn(ab, "🔄 Re-scan from current",
                  lambda: self._da_scan(), "Y.TButton").pack(side="left", padx=2)
        self.da_status = tk.StringVar(value="Ready")
        tk.Label(ab, textvariable=self.da_status, bg="#070712", fg=GREEN,
                 font=("Consolas",8)).pack(side="right", padx=8)

        # Internal state
        self._da_scan_results = []      # [(path, size, file_count, is_dir)]
        self._da_current_root = "/sdcard"
        self._da_total_size = 0
        self._da_cancel = False
        self._da_treemap_rects = []     # for click hit testing

    # ─── Scan ───
    def _da_scan(self):
        path = self.da_path.get().strip()
        if not path: return
        self._da_cancel = False
        self._da_current_root = path
        def _do():
            self._start_prog()
            self.da_status.set(f"📡 Scanning {path}...")
            try:
                # Get total storage info
                df_out, _, _ = self._adb(["shell","df","-h",path], timeout=10)
                lines = (df_out or "").splitlines()
                if len(lines) >= 2:
                    p = lines[1].split()
                    if len(p) >= 5:
                        self.da_storage_var.set(
                            f"💾 {path} → {p[2]} used / {p[1]} total ({p[4]} used, {p[3]} free)")

                # Recursive du for folders (depth limited)
                self.da_status.set("📁 Folder sizes (du -k)...")
                out, _, _ = self._adb(["shell","du","-akx",path], timeout=600)
                rows = []
                for line in (out or "").splitlines():
                    if self._da_cancel: break
                    parts = line.strip().split(None, 1)
                    if len(parts) != 2: continue
                    try: kb = int(parts[0])
                    except: continue
                    rows.append((parts[1], kb * 1024))
                # Top-level immediate children of path only
                children = []
                root_norm = path.rstrip("/")
                root_size = 0
                for p, size in rows:
                    if p == root_norm:
                        root_size = size
                        continue
                    rel = p[len(root_norm)+1:] if p.startswith(root_norm+"/") else None
                    if rel and "/" not in rel:
                        children.append((p, size))
                # Count file count per child (separate adb pass)
                self.da_status.set("🔢 Counting files...")
                results = []
                for child_path, size in children:
                    if self._da_cancel: break
                    is_dir = True
                    # Try to detect file vs dir
                    type_out, _, _ = self._adb(["shell","[","-d", child_path, "]"," && echo D || echo F"], timeout=5)
                    is_dir = "D" in (type_out or "")
                    if is_dir:
                        cnt_out, _, _ = self._adb(["shell","find",child_path,"-type","f","|","wc","-l"], timeout=120)
                        try: fc = int(cnt_out.strip())
                        except: fc = 0
                    else:
                        fc = 1
                    results.append((child_path, size, fc, is_dir))
                results.sort(key=lambda x: -x[1])
                self._da_scan_results = results
                self._da_total_size = root_size or sum(s for _,s,_,_ in results)
                self.da_status.set(f"✅ {len(results)} items, {self._fmt_bytes(self._da_total_size)} total")
                # Top files
                self.da_status.set("🔍 Finding top 50 files...")
                out2, _, _ = self._adb(["shell","find",path,"-type","f","-printf","%s|%T+|%p\\n","|","sort","-rn","|","head","-50"], timeout=180)
                self.root.after(0, lambda: self._da_render_topfiles(out2))
                # By extension
                self.da_status.set("🔤 Extension breakdown...")
                out3, _, _ = self._adb(["shell","find",path,"-type","f","-printf","%s|%f\\n"], timeout=180)
                self.root.after(0, lambda: self._da_render_extensions(out3))
                # Render tree + treemap
                self.root.after(0, self._da_render_tree)
                self.root.after(0, self._da_draw_treemap)
                self.root.after(0, self._da_render_cleanup)
            except Exception as e:
                self.da_status.set(f"❌ {e}")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _da_render_tree(self):
        try: self.da_tree.delete(*self.da_tree.get_children())
        except Exception: return
        total = self._da_total_size or 1
        for path, size, fc, is_dir in self._da_scan_results:
            name = os.path.basename(path.rstrip("/")) or path
            icon = "📁" if is_dir else "📄"
            pct = size / total * 100
            bar = self._da_bar(pct)
            self.da_tree.insert("","end", values=(
                f"{icon} {name}",
                self._fmt_bytes(size),
                f"{pct:.1f}%",
                bar,
                fc if is_dir else "-"))

    def _da_bar(self, pct, width=18):
        filled = int(width * pct / 100)
        return "█" * filled + "░" * (width - filled)

    def _da_render_topfiles(self, raw):
        try: self.da_topfiles.delete(*self.da_topfiles.get_children())
        except Exception: return
        for line in (raw or "").splitlines()[:50]:
            parts = line.split("|", 2)
            if len(parts) != 3: continue
            try: sz = int(parts[0])
            except: continue
            self.da_topfiles.insert("","end", values=(parts[2], self._fmt_bytes(sz), parts[1][:19]))

    def _da_render_extensions(self, raw):
        agg = defaultdict(lambda: [0, 0])  # ext → [count, total_size]
        for line in (raw or "").splitlines():
            parts = line.split("|", 1)
            if len(parts) != 2: continue
            try: sz = int(parts[0])
            except: continue
            name = parts[1]
            if "." in name:
                ext = "." + name.rsplit(".", 1)[1].lower()
                if len(ext) > 8: ext = "(other)"
            else:
                ext = "(no ext)"
            agg[ext][0] += 1
            agg[ext][1] += sz
        # Render sorted by size
        try: self.da_extree.delete(*self.da_extree.get_children())
        except Exception: return
        total = sum(v[1] for v in agg.values()) or 1
        rows = sorted(agg.items(), key=lambda x: -x[1][1])[:30]
        for ext, (cnt, sz) in rows:
            pct = sz / total * 100
            self.da_extree.insert("","end", values=(
                ext, str(cnt), self._fmt_bytes(sz), f"{pct:.1f}%", self._da_bar(pct, 22)))

    def _da_render_cleanup(self):
        def _do():
            suggestions = []
            # 1. Caches inside /sdcard/Android/data/*/cache
            out, _, _ = self._adb(["shell","du","-sh","/sdcard/Android/data/*/cache","2>/dev/null","|","sort","-hr","|","head","-20"], timeout=120)
            if out and out.strip():
                suggestions.append("📦 App caches (deletable, safe):\n" + out)
            # 2. Thumbnails
            out, _, _ = self._adb(["shell","du","-sh","/sdcard/DCIM/.thumbnails","/sdcard/Pictures/.thumbnails","2>/dev/null"], timeout=15)
            if out and out.strip():
                suggestions.append("\n🖼 Thumbnail caches:\n" + out)
            # 3. WhatsApp backup
            out, _, _ = self._adb(["shell","du","-sh","/sdcard/WhatsApp/Databases","/sdcard/Android/media/com.whatsapp/WhatsApp/Databases","2>/dev/null"], timeout=15)
            if out and out.strip():
                suggestions.append("\n💬 WhatsApp DB backups:\n" + out)
            # 4. Downloads
            out, _, _ = self._adb(["shell","find","/sdcard/Download","-type","f","-mtime","+90","-printf","%s %p\\n","|","sort","-rn","|","head","-10"], timeout=60)
            if out and out.strip():
                suggestions.append("\n📥 Old downloads (>90 days):\n" + out)
            # 5. Empty folders
            out, _, _ = self._adb(["shell","find","/sdcard","-type","d","-empty","|","head","-20"], timeout=60)
            if out and out.strip():
                suggestions.append("\n📁 Empty folders:\n" + out)
            text = "\n".join(suggestions) if suggestions else "(scan didn't find obvious cleanup targets)"
            self.root.after(0, lambda: self.da_cleanup_var.set(text[:4000]))
        threading.Thread(target=_do, daemon=True).start()

    # ─── Treemap drawing ───
    def _da_draw_treemap(self):
        c = self.da_canvas
        try: c.delete("all")
        except Exception: return
        w = c.winfo_width() or 600
        h = c.winfo_height() or 400
        if w < 100 or h < 100: return
        if not self._da_scan_results: return
        self._da_treemap_rects = []
        # Squarified treemap (simplified slice-and-dice)
        items = [(p, s, fc, d) for p, s, fc, d in self._da_scan_results if s > 0]
        if not items: return
        total = sum(s for _, s, _, _ in items)
        self._da_squarify(items, 0, 0, w, h, total, c)

    def _da_squarify(self, items, x, y, w, h, total, c):
        if not items or total <= 0: return
        # Sort largest first
        items = sorted(items, key=lambda i: -i[1])
        # Split vertically or horizontally based on aspect
        idx = 0
        while idx < len(items):
            item = items[idx]
            size = item[1]
            if w >= h:
                # Slice vertical
                ww = max(1, int(w * size / total))
                self._da_draw_rect(item, x, y, ww, h, c)
                x += ww; w -= ww; total -= size
            else:
                hh = max(1, int(h * size / total))
                self._da_draw_rect(item, x, y, w, hh, c)
                y += hh; h -= hh; total -= size
            idx += 1
            if w <= 0 or h <= 0: break

    def _da_draw_rect(self, item, x, y, w, h, c):
        path, size, fc, is_dir = item
        if w < 2 or h < 2: return
        # Color: hash-based hue
        h_hash = hash(os.path.basename(path)) & 0xffffff
        r = 60 + (h_hash & 0xff) // 2
        g = 60 + ((h_hash >> 8) & 0xff) // 2
        b = 60 + ((h_hash >> 16) & 0xff) // 2
        color = f"#{r:02x}{g:02x}{b:02x}"
        c.create_rectangle(x, y, x+w, y+h, fill=color, outline="#000020", width=1)
        self._da_treemap_rects.append((x, y, x+w, y+h, item))
        # Label if cell large enough
        if w > 60 and h > 25:
            name = os.path.basename(path.rstrip("/"))[:int(w/8)]
            sz = self._fmt_bytes(size)
            c.create_text(x+4, y+4, anchor="nw", text=name,
                          fill="#ffffff", font=("Consolas", 8, "bold"))
            c.create_text(x+4, y+18, anchor="nw", text=sz,
                          fill="#cccccc", font=("Consolas", 7))

    def _da_canvas_click(self, event):
        for x1, y1, x2, y2, item in self._da_treemap_rects:
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                path, size, fc, is_dir = item
                if is_dir:
                    if messagebox.askyesno("📁 Drill in", f"Scan into:\n{path}\n({self._fmt_bytes(size)}, {fc} files)?"):
                        self.da_path.set(path)
                        self._da_scan()
                else:
                    self._show_popup("📄 File details",
                        f"{path}\nSize: {self._fmt_bytes(size)}")
                return

    def _da_drill_in(self):
        sel = self.da_tree.selection()
        if not sel: return
        idx = self.da_tree.index(sel[0])
        if idx >= len(self._da_scan_results): return
        path, _, _, is_dir = self._da_scan_results[idx]
        if is_dir:
            self.da_path.set(path)
            self._da_scan()

    def _da_delete_selected(self):
        sel = self.da_tree.selection()
        if not sel: return
        idx = self.da_tree.index(sel[0])
        if idx >= len(self._da_scan_results): return
        path, size, _, _ = self._da_scan_results[idx]
        if not messagebox.askyesno("🗑 Delete",
            f"Permanently delete:\n{path}\n({self._fmt_bytes(size)})?\n\nCANNOT BE UNDONE."): return
        def _do():
            self._adb(["shell","rm","-rf", path], timeout=300)
            self.da_status.set(f"🗑 Deleted {path}")
            self._da_scan()
        threading.Thread(target=_do, daemon=True).start()

    # ─── Cleanup actions ───
    def _da_clear_caches(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode","ON"); return
        if not messagebox.askyesno("🗑","Clear ALL app caches via pm trim-caches?"): return
        def _do():
            out, _, _ = self._adb(["shell","pm","trim-caches","99999999G"], timeout=120)
            self._adb(["shell","rm","-rf","/sdcard/Android/data/*/cache/*"], timeout=120)
            self.da_status.set("🗑 Caches cleared")
        threading.Thread(target=_do, daemon=True).start()

    def _da_clear_thumbs(self):
        def _do():
            self._adb(["shell","rm","-rf","/sdcard/DCIM/.thumbnails","/sdcard/Pictures/.thumbnails"], timeout=60)
            self.da_status.set("🖼 Thumbnails cleared")
        threading.Thread(target=_do, daemon=True).start()

    def _da_clear_tmp(self):
        def _do():
            out, _, _ = self._adb(["shell","find","/sdcard/Download","-name","*.tmp","-delete","-print"], timeout=60)
            self.da_status.set(f"📂 Cleared {len(out.splitlines())} .tmp files")
        threading.Thread(target=_do, daemon=True).start()

    def _da_show_old_downloads(self):
        def _do():
            out, _, _ = self._adb(["shell","find","/sdcard/Download","-type","f","-mtime","+90","-printf","%s|%p\\n"], timeout=60)
            results = []
            for line in (out or "").splitlines():
                parts = line.split("|", 1)
                if len(parts) == 2:
                    try: results.append((int(parts[0]), parts[1]))
                    except: pass
            results.sort(reverse=True)
            text = "\n".join(f"{self._fmt_bytes(s):>10}  {p}" for s, p in results[:50])
            self._show_popup(f"📥 Old downloads ({len(results)})", text or "(none)")
        threading.Thread(target=_do, daemon=True).start()

    # ─── Export ───
    def _da_export_csv(self):
        dest = filedialog.asksaveasfilename(defaultextension=".csv",
                                             initialfile=f"disk_report_{int(time.time())}.csv")
        if not dest: return
        try:
            with open(dest, "w", encoding="utf-8") as f:
                f.write("path,size_bytes,size_human,files,is_dir\n")
                for p, s, fc, d in self._da_scan_results:
                    f.write(f'"{p}",{s},"{self._fmt_bytes(s)}",{fc},{d}\n')
            messagebox.showinfo("💾", f"Saved {dest}")
        except Exception as e:
            messagebox.showerror("❌", str(e))

    def _da_export_html(self):
        dest = filedialog.asksaveasfilename(defaultextension=".html",
                                             initialfile=f"disk_report_{int(time.time())}.html")
        if not dest: return
        try:
            total = self._da_total_size
            rows = "\n".join(
                f"<tr><td>{p}</td><td>{self._fmt_bytes(s)}</td>"
                f"<td>{s/total*100:.1f}%</td>"
                f"<td><div style='background:#0c0;height:14px;width:{s/total*200:.0f}px'></div></td>"
                f"<td>{fc}</td></tr>"
                for p, s, fc, _ in self._da_scan_results)
            html = f"""<!DOCTYPE html><html><head><meta charset='utf-8'>
<title>Disk Report — {self._da_current_root}</title>
<style>body{{font-family:monospace;background:#0a0a1a;color:#e0e0e0;padding:20px;}}
table{{width:100%;border-collapse:collapse}}
td,th{{padding:6px;border-bottom:1px solid #222;text-align:left}}
th{{background:#1a1a3a;color:#00ff88}}</style></head>
<body>
<h1>📊 Disk Report — {self._da_current_root}</h1>
<p>Total: {self._fmt_bytes(total)} | {len(self._da_scan_results)} items | Generated {datetime.now()}</p>
<table><thead><tr><th>Path</th><th>Size</th><th>%</th><th>Bar</th><th>Files</th></tr></thead>
<tbody>{rows}</tbody></table></body></html>"""
            with open(dest, "w", encoding="utf-8") as f: f.write(html)
            try: webbrowser.open("file://" + os.path.abspath(dest))
            except Exception: pass
            messagebox.showinfo("📄", f"Saved {dest}")
        except Exception as e:
            messagebox.showerror("❌", str(e))
