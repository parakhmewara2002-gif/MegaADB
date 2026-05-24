"""K3 AI tab — Live Feature Builder + Auto Bug Fix + AI Chat + Backup & Restore.

Sub-tabbed AI workspace that can:
  • Generate new MegaADB features from natural-language prompts and insert
    them into the main script file (with auto-backup before each insert).
  • Monitor logcat live, detect crashes/ANR/OOM/errors, send to AI for
    diagnosis + auto-apply suggested fix commands.
  • Chat with AI about the device, with auto-attached device context.
  • Manage a rolling history of script backups (create / list / diff / restore).

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, ENTRY_BG, PANEL, ACCENT,
    FG, GREEN, RED, SUBTEXT, SUCCESS, YELLOW,
    FONT_B, FONT_SM,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


def _main_script_path() -> str:
    """Absolute path to the MegaADB_V7_ULTRA_PRO.py script being run."""
    main_mod = sys.modules.get("__main__")
    if main_mod and getattr(main_mod, "__file__", None):
        return os.path.abspath(main_mod.__file__)
    # Fallback: assume conventional location
    return os.path.join(_project_root(), "MegaADB_V7_ULTRA_PRO.py")


class K3AiTabMixin(TabMixinBase):
    """Adds the '🤖 K3 AI' tab to MegaADB."""

    def _tab_k3_ai(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🤖 K3 AI")

        # Canvas gradient header for K3 AI
        k3_hdr = tk.Canvas(frame, height=48, bg="#050510", highlightthickness=0)
        k3_hdr.pack(fill="x")
        def _draw_k3_hdr(event=None):
            k3_hdr.delete("all")
            w = k3_hdr.winfo_width() or 1200
            steps = 24
            for i in range(steps):
                t = i / steps
                r = int(5  + t * 30)
                g = int(5  + t * 5)
                b = int(16 + t * 40)
                k3_hdr.create_rectangle(int(w*i/steps), 0, int(w*(i+1)/steps)+1, 48,
                                        fill=f"#{r:02x}{g:02x}{b:02x}", outline="", tags="bg")
            # Bottom glow line — purple → violet
            k3_hdr.create_line(0, 47, w//2, 47, fill="#7c3aed", width=2)
            k3_hdr.create_line(w//2, 47, w, 47, fill="#a78bfa", width=2)
            # Logo text
            k3_hdr.create_text(20, 24, anchor="w",
                               text="🤖  K3 AI", fill="#a78bfa",
                               font=("Consolas", 14, "bold"))
            k3_hdr.create_text(w//2, 24, anchor="center",
                               text="Live Feature Builder  ·  Auto Bug Fix  ·  AI Chat  ·  Backup & Restore",
                               fill="#6d5dab", font=("Consolas", 8))
            k3_hdr.create_text(w-10, 24, anchor="e",
                               text="Powered by AI Provider ✦",
                               fill="#4a3a7a", font=("Consolas", 7))
        k3_hdr.bind("<Configure>", _draw_k3_hdr)
        self.root.after(60, _draw_k3_hdr)

        # Sub-notebook
        k3_nb = ttk.Notebook(frame)
        k3_nb.pack(fill="both", expand=True, padx=4, pady=4)

        # Tab 1: Feature Builder
        fb_tab = ttk.Frame(k3_nb, style="Dark.TFrame")
        k3_nb.add(fb_tab, text="⚡ Feature Builder")
        self._k3_build_feature_tab(fb_tab)

        # Tab 2: Auto Bug Fix
        bf_tab = ttk.Frame(k3_nb, style="Dark.TFrame")
        k3_nb.add(bf_tab, text="🔴 Auto Bug Fix")
        self._k3_build_bugfix_tab(bf_tab)

        # Tab 3: AI Chat
        ch_tab = ttk.Frame(k3_nb, style="Dark.TFrame")
        k3_nb.add(ch_tab, text="💬 AI Chat")
        self._k3_build_chat_tab(ch_tab)

        # Tab 4: Backup & Restore
        br_tab = ttk.Frame(k3_nb, style="Dark.TFrame")
        k3_nb.add(br_tab, text="🛡️ Backup & Restore")
        self._k3_build_backup_tab(br_tab)

    # ── K3 Tab 1: Feature Builder ─────────────────────────────
    def _k3_build_feature_tab(self, parent):
        # Top: instruction input
        top = tk.Frame(parent, bg=BG)
        top.pack(fill="x", padx=8, pady=(8,4))

        tk.Label(top, text="⚡ Feature Builder — type what you want to add:",
                 bg=BG, fg="#a78bfa", font=FONT_B).pack(anchor="w")
        tk.Label(top, text="Example: 'add phone testing tool'  •  'add wifi scanner tab'  •  'add dark mode toggle'",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(anchor="w")

        inp_frame = tk.Frame(top, bg=BG)
        inp_frame.pack(fill="x", pady=(4,0))
        self._k3_feat_entry = tk.Entry(inp_frame, bg=ENTRY_BG, fg=FG, font=FONT_SM,
                                        insertbackground=FG, relief="flat")
        self._k3_feat_entry.pack(side="left", fill="x", expand=True, ipady=5, padx=(0,6))
        tk.Button(inp_frame, text="⚡ Generate", bg="#7c3aed", fg="white",
                  font=FONT_B, relief="flat", padx=12, pady=4,
                  command=self._k3_generate_feature).pack(side="left")

        # Options row
        opt = tk.Frame(top, bg=BG)
        opt.pack(fill="x", pady=(4,0))
        self._k3_auto_insert = tk.BooleanVar(value=False)
        tk.Checkbutton(opt, text="Auto-insert into file (no preview)", variable=self._k3_auto_insert,
                       bg=BG, fg=FG, selectcolor=ENTRY_BG, activebackground=BG,
                       font=FONT_SM).pack(side="left")
        self._k3_style_match = tk.BooleanVar(value=True)
        tk.Checkbutton(opt, text="Match MegaADB code style", variable=self._k3_style_match,
                       bg=BG, fg=FG, selectcolor=ENTRY_BG, activebackground=BG,
                       font=FONT_SM).pack(side="left", padx=12)

        # Middle: generated code preview
        mid = tk.Frame(parent, bg=BG)
        mid.pack(fill="both", expand=True, padx=8, pady=4)

        tk.Label(mid, text="📋 Generated Code Preview:", bg=BG, fg=GREEN, font=FONT_B).pack(anchor="w")
        code_frame = tk.Frame(mid, bg=BG)
        code_frame.pack(fill="both", expand=True)
        sb = tk.Scrollbar(code_frame)
        sb.pack(side="right", fill="y")
        self._k3_code_box = tk.Text(code_frame, bg="#0d0d1a", fg="#e2e8f0", font=("Courier New", 10),
                                     yscrollcommand=sb.set, relief="flat", wrap="none",
                                     insertbackground=FG)
        self._k3_code_box.pack(fill="both", expand=True)
        sb.config(command=self._k3_code_box.yview)
        # Syntax coloring tags
        self._k3_code_box.tag_config("kw", foreground="#c084fc")
        self._k3_code_box.tag_config("str", foreground="#86efac")
        self._k3_code_box.tag_config("cmt", foreground="#6b7280")
        self._k3_code_box.tag_config("fn", foreground="#60a5fa")

        # Bottom: action buttons
        bot = tk.Frame(parent, bg=BG)
        bot.pack(fill="x", padx=8, pady=(0,6))
        tk.Button(bot, text="✅ Insert into File", bg=SUCCESS, fg="white",
                  font=FONT_B, relief="flat", padx=10, pady=4,
                  command=self._k3_insert_feature).pack(side="left", padx=(0,6))
        tk.Button(bot, text="📋 Copy Code", bg=ACCENT, fg="white",
                  font=FONT_SM, relief="flat", padx=8, pady=4,
                  command=lambda: (self.root.clipboard_clear(),
                                   self.root.clipboard_append(self._k3_code_box.get("1.0","end")))).pack(side="left", padx=(0,6))
        tk.Button(bot, text="🗑️ Clear", bg=PANEL, fg=FG,
                  font=FONT_SM, relief="flat", padx=8, pady=4,
                  command=lambda: self._k3_code_box.delete("1.0","end")).pack(side="left")
        self._k3_feat_status = tk.Label(bot, text="Ready", bg=BG, fg=SUBTEXT, font=FONT_SM)
        self._k3_feat_status.pack(side="right")

        # Store generated code
        self._k3_generated_code = ""
        self._k3_feat_entry.bind("<Return>", lambda e: self._k3_generate_feature())

    def _k3_generate_feature(self):
        request = self._k3_feat_entry.get().strip()
        if not request:
            messagebox.showinfo("K3 AI", "Please describe the feature you want to add.")
            return
        if not self.ai_api_key:
            messagebox.showwarning("API Key", "No AI API key set.\nGo to 🤖 AI Assistant tab → set API key first.")
            return

        self._k3_feat_status.config(text="⏳ Generating...", fg=YELLOW)
        self._k3_code_box.delete("1.0", "end")
        self._k3_code_box.insert("end", "⏳ AI is generating code...\n")

        # Build system prompt with style context
        style_ctx = ""
        if self._k3_style_match.get():
            style_ctx = (
                "You are a Python/Tkinter expert adding features to MegaADB — a large Android ADB tool.\n"
                "Code style rules:\n"
                "- Use these constants: BG='#050510', FG='#e2e8f0', ACCENT='#6366f1', SUCCESS='#22c55e', "
                "RED='#ef4444', YELLOW='#eab308', SUBTEXT='#94a3b8', ENTRY_BG='#0f0f23', PANEL='#0a0a1a', "
                "GREEN='#4ade80', BLUE='#3b82f6'\n"
                "- Fonts: FONT=('Segoe UI',10), FONT_B=('Segoe UI',10,'bold'), FONT_SM=('Segoe UI',9), FONT_BIG=('Segoe UI',13,'bold')\n"
                "- All methods are inside class MegaADB(self)\n"
                "- ADB calls: self._shell('command') returns (stdout, stderr, returncode)\n"
                "- Threading: threading.Thread(target=_do, daemon=True).start()\n"
                "- Progress: self._start_prog() / self._stop_prog()\n"
                "- Logging to repair log: self._rlog('msg', COLOR)\n"
                "- Logging to main log: self._log(widget, 'msg', COLOR)\n"
                "- Tab builder pattern: create ttk.Frame, self.nb.add(frame, text='Tab Name')\n"
                "- Card grid: self._repair_card_grid(parent, tools_list, accent='#color')\n"
                "  where tools_list = [(emoji+name, description, callback_method), ...]\n"
                "- Guide popup: self._repair_guide_popup(title, content_string)\n"
                "- Device check: if not self._dev(): messagebox.showwarning(...); return\n\n"
                "Generate ONLY the Python method(s) needed. No imports (already imported). "
                "No class definition. Just the def method(s). Include registration call if tab needed.\n\n"
            )
        else:
            style_ctx = "You are a Python/Tkinter expert. Generate clean, working Python code.\n\n"

        prompt = (
            f"{style_ctx}"
            f"User request: '{request}'\n\n"
            f"Generate the complete Python Tkinter code to implement this feature for MegaADB.\n"
            f"If it's a new tab, provide:\n"
            f"1. The tab builder method def _tab_xxx(self):\n"
            f"2. All helper methods\n"
            f"3. A comment showing where to add: self._add_lazy_tab('TabName', self._tab_xxx)\n\n"
            f"If it's a new button/feature inside existing tab, provide the method and explain where to call it.\n"
            f"Return ONLY code — no markdown fences, no explanation outside of code comments."
        )

        collected = []
        def on_chunk(text):
            collected.append(text)
            self.root.after(0, lambda t=text: self._k3_code_box.insert("end", t))
            self.root.after(0, lambda: self._k3_code_box.see("end"))

        def on_done(full):
            self._k3_generated_code = full
            self.root.after(0, lambda: self._k3_code_box.delete("1.0", "end"))
            self.root.after(0, lambda: self._k3_code_box.insert("end", full))
            self.root.after(0, lambda: self._k3_feat_status.config(text="✅ Code ready — review then Insert", fg=SUCCESS))
            if self._k3_auto_insert.get():
                self.root.after(100, self._k3_insert_feature)

        def on_error(e):
            self.root.after(0, lambda: self._k3_feat_status.config(text=f"❌ Error: {e}", fg=RED))
            self.root.after(0, lambda: self._k3_code_box.delete("1.0","end"))
            self.root.after(0, lambda: self._k3_code_box.insert("end", f"Error: {e}\n"))

        msgs = [{"role": "user", "content": prompt}]
        threading.Thread(target=self._ai_call,
                         kwargs=dict(messages=msgs, on_chunk=on_chunk, on_done=on_done, on_error=on_error),
                         daemon=True).start()

    def _k3_backup_dir(self):
        d = os.path.join(_project_root(), ".k3_backups")
        os.makedirs(d, exist_ok=True)
        return d

    def _k3_create_backup(self, reason="manual"):
        import shutil
        import datetime
        fpath = _main_script_path()
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        bname = f"MegaADB_backup_{ts}_{reason}.py"
        bpath = os.path.join(self._k3_backup_dir(), bname)
        shutil.copy2(fpath, bpath)
        # Keep only last 20 backups
        bdir = self._k3_backup_dir()
        backups = sorted(
            [f for f in os.listdir(bdir) if f.startswith("MegaADB_backup_")],
            reverse=True
        )
        for old in backups[20:]:
            try: os.remove(os.path.join(bdir, old))
            except Exception: pass
        return bpath

    def _k3_insert_feature(self):
        code = self._k3_generated_code or self._k3_code_box.get("1.0", "end").strip()
        if not code or len(code) < 20:
            messagebox.showinfo("K3 AI", "No code to insert. Generate first.")
            return
        import re
        code = re.sub(r"^```(?:python)?\n?", "", code, flags=re.MULTILINE)
        code = re.sub(r"\n?```$", "", code, flags=re.MULTILINE)
        code = code.strip()

        preview = code[:300] + ("..." if len(code) > 300 else "")
        if not messagebox.askyesno("✅ Insert Code",
                f"Insert this code into MegaADB_V7_ULTRA_PRO.py?\n\n"
                f"Preview:\n{preview}\n\n"
                f"Code will be inserted before PHASE 3 FEATURES section.\n"
                f"A timestamped backup will be created first."):
            return

        fpath = _main_script_path()
        try:
            feat_name = re.sub(r"[^\w]", "_", self._k3_feat_entry.get().strip())[:30]
            bpath = self._k3_create_backup(reason=feat_name or "feature_insert")

            with open(fpath, encoding="utf-8") as f:
                content = f.read()

            marker = "    # ═══════════════════════════════════════════════════════════\n    #  PHASE 3 FEATURES"
            if marker not in content:
                marker = "\n# END OF MEGAADB"
            if marker in content:
                indented = "\n".join(
                    ("    " + l if l.strip() and not l.startswith("    ") else l)
                    for l in code.splitlines()
                )
                label = self._k3_feat_entry.get().strip()
                insert_block = f"\n    # ── K3 AI Generated: {label} ──\n{indented}\n\n"
                content = content.replace(marker, insert_block + marker, 1)
                with open(fpath, "w", encoding="utf-8") as f:
                    f.write(content)
                self._k3_feat_status.config(text="✅ Inserted! Restart to load.", fg=SUCCESS)
                messagebox.showinfo("✅ Success",
                    f"Code inserted successfully!\n\n"
                    f"Backup saved:\n{bpath}\n\n"
                    f"To restore: K3 AI → 🛡️ Backup & Restore\n\n"
                    f"Restart MegaADB to load the new feature.")
            else:
                messagebox.showerror("Error", "Could not find insertion point in file.")
        except Exception as e:
            messagebox.showerror("Insert Error", str(e))

    # ── K3 Tab 4: Backup & Restore ───────────────────────────
    def _k3_build_backup_tab(self, parent):
        # Header
        hdr = tk.Frame(parent, bg="#0a0a1a")
        hdr.pack(fill="x", padx=8, pady=(8,4))
        tk.Label(hdr, text="🛡️ Backup & Restore — MegaADB_V7_ULTRA_PRO.py",
                 bg="#0a0a1a", fg="#a78bfa", font=FONT_B).pack(side="left", pady=4, padx=6)

        # Action buttons row
        btn_row = tk.Frame(parent, bg=BG)
        btn_row.pack(fill="x", padx=8, pady=(0,6))
        tk.Button(btn_row, text="💾 Create Backup Now", bg="#7c3aed", fg="white",
                  font=FONT_B, relief="flat", padx=10, pady=4,
                  command=lambda: self._k3_manual_backup()).pack(side="left", padx=(0,6))
        tk.Button(btn_row, text="🔄 Refresh List", bg=PANEL, fg=FG,
                  font=FONT_SM, relief="flat", padx=8, pady=4,
                  command=lambda: self._k3_refresh_backup_list()).pack(side="left", padx=(0,6))
        tk.Button(btn_row, text="📂 Open Backup Folder", bg=PANEL, fg=FG,
                  font=FONT_SM, relief="flat", padx=8, pady=4,
                  command=lambda: self._k3_open_backup_folder()).pack(side="left")

        # Split: left=list, right=preview+actions
        split = tk.Frame(parent, bg=BG)
        split.pack(fill="both", expand=True, padx=8, pady=4)

        # Left: backup list
        left = tk.Frame(split, bg=BG, width=320)
        left.pack(side="left", fill="both", padx=(0,6))
        left.pack_propagate(False)
        tk.Label(left, text="📋 Backup History (newest first):", bg=BG, fg=GREEN, font=FONT_B).pack(anchor="w")

        lb_frame = tk.Frame(left, bg=BG)
        lb_frame.pack(fill="both", expand=True)
        lsb = tk.Scrollbar(lb_frame)
        lsb.pack(side="right", fill="y")
        self._k3_backup_lb = tk.Listbox(lb_frame, bg=ENTRY_BG, fg=FG,
                                         selectmode="single", yscrollcommand=lsb.set,
                                         selectbackground="#7c3aed", font=("Courier New", 9),
                                         relief="flat", activestyle="none")
        self._k3_backup_lb.pack(fill="both", expand=True)
        lsb.config(command=self._k3_backup_lb.yview)
        self._k3_backup_lb.bind("<<ListboxSelect>>", lambda e: self._k3_on_backup_select())

        # Backup count label
        self._k3_backup_count_lbl = tk.Label(left, text="0 backups", bg=BG, fg=SUBTEXT, font=FONT_SM)
        self._k3_backup_count_lbl.pack(anchor="w", pady=(2,0))

        # Right: preview + actions
        right = tk.Frame(split, bg=BG)
        right.pack(side="right", fill="both", expand=True)

        tk.Label(right, text="👁️ Preview (first 60 lines):", bg=BG, fg=GREEN, font=FONT_B).pack(anchor="w")
        prev_frame = tk.Frame(right, bg=BG)
        prev_frame.pack(fill="both", expand=True)
        psb = tk.Scrollbar(prev_frame)
        psb.pack(side="right", fill="y")
        self._k3_backup_preview = tk.Text(prev_frame, bg="#08080f", fg="#94a3b8",
                                           font=("Courier New", 9), yscrollcommand=psb.set,
                                           relief="flat", state="disabled", wrap="none")
        self._k3_backup_preview.pack(fill="both", expand=True)
        psb.config(command=self._k3_backup_preview.yview)
        self._k3_backup_preview.tag_config("add",  foreground="#4ade80")
        self._k3_backup_preview.tag_config("head", foreground="#a78bfa", font=("Courier New",9,"bold"))
        self._k3_backup_preview.tag_config("info", foreground="#60a5fa")

        # Action buttons for selected backup
        act_row = tk.Frame(right, bg=BG)
        act_row.pack(fill="x", pady=(4,0))
        tk.Button(act_row, text="↩️ Restore This Backup", bg=RED, fg="white",
                  font=FONT_B, relief="flat", padx=10, pady=4,
                  command=lambda: self._k3_restore_backup()).pack(side="left", padx=(0,6))
        tk.Button(act_row, text="🔍 Diff vs Current", bg=ACCENT, fg="white",
                  font=FONT_SM, relief="flat", padx=8, pady=4,
                  command=lambda: self._k3_diff_backup()).pack(side="left", padx=(0,6))
        tk.Button(act_row, text="🗑️ Delete Backup", bg=PANEL, fg=FG,
                  font=FONT_SM, relief="flat", padx=8, pady=4,
                  command=lambda: self._k3_delete_backup()).pack(side="left")

        # Status label
        self._k3_backup_status = tk.Label(right, text="Select a backup to preview",
                                           bg=BG, fg=SUBTEXT, font=FONT_SM)
        self._k3_backup_status.pack(anchor="w", pady=(4,0))

        # Store selected
        self._k3_selected_backup = None

        # Load list on build
        self.root.after(100, self._k3_refresh_backup_list)

    def _k3_get_backups(self):
        bdir = self._k3_backup_dir()
        files = sorted(
            [f for f in os.listdir(bdir) if f.startswith("MegaADB_backup_") and f.endswith(".py")],
            reverse=True
        )
        return files

    def _k3_refresh_backup_list(self):
        self._k3_backup_lb.delete(0, "end")
        backups = self._k3_get_backups()
        for bfile in backups:
            # Parse timestamp from filename: MegaADB_backup_YYYYMMDD_HHMMSS_reason.py
            parts = bfile.replace("MegaADB_backup_","").replace(".py","").split("_", 2)
            try:
                date = parts[0]  # YYYYMMDD
                time_ = parts[1]  # HHMMSS
                reason = parts[2] if len(parts) > 2 else "manual"
                display = f"{date[:4]}-{date[4:6]}-{date[6:]}  {time_[:2]}:{time_[2:4]}:{time_[4:]}  [{reason[:25]}]"
            except Exception:
                display = bfile
            self._k3_backup_lb.insert("end", display)
        count = len(backups)
        self._k3_backup_count_lbl.config(
            text=f"{count} backup{'s' if count != 1 else ''} | max 20 kept",
            fg=GREEN if count > 0 else SUBTEXT
        )
        # Clear preview
        self._k3_backup_preview.config(state="normal")
        self._k3_backup_preview.delete("1.0","end")
        if not backups:
            self._k3_backup_preview.insert("end", "No backups yet.\nCreate one manually or insert a feature to auto-create.\n", "info")
        self._k3_backup_preview.config(state="disabled")
        self._k3_selected_backup = None

    def _k3_on_backup_select(self):
        sel = self._k3_backup_lb.curselection()
        if not sel: return
        backups = self._k3_get_backups()
        idx = sel[0]
        if idx >= len(backups): return
        bfile = backups[idx]
        bpath = os.path.join(self._k3_backup_dir(), bfile)
        self._k3_selected_backup = bpath

        # Show preview (first 60 lines)
        self._k3_backup_preview.config(state="normal")
        self._k3_backup_preview.delete("1.0","end")
        try:
            with open(bpath, encoding="utf-8") as f:
                lines = f.readlines()
            size_kb = os.path.getsize(bpath) // 1024
            self._k3_backup_preview.insert("end",
                f"📄 {bfile}\n"
                f"   Size: {size_kb} KB  |  Lines: {len(lines)}\n"
                f"{'─'*50}\n", "head")
            for i, line in enumerate(lines[:60]):
                self._k3_backup_preview.insert("end", f"{i+1:4d} │ {line}")
            if len(lines) > 60:
                self._k3_backup_preview.insert("end",
                    f"\n... ({len(lines)-60} more lines) ...\n", "info")
        except Exception as e:
            self._k3_backup_preview.insert("end", f"Error reading: {e}\n")
        self._k3_backup_preview.config(state="disabled")
        self._k3_backup_status.config(text=f"Selected: {bfile}", fg=ACCENT)

    def _k3_manual_backup(self):
        try:
            bpath = self._k3_create_backup(reason="manual")
            self._k3_refresh_backup_list()
            self._k3_backup_status.config(text=f"✅ Backup created: {os.path.basename(bpath)}", fg=SUCCESS)
            messagebox.showinfo("✅ Backup Created", f"Backup saved:\n{bpath}")
        except Exception as e:
            messagebox.showerror("Backup Error", str(e))

    def _k3_open_backup_folder(self):
        bdir = self._k3_backup_dir()
        import subprocess
        try:
            if sys.platform == "win32":
                os.startfile(bdir)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", bdir])
            else:
                subprocess.Popen(["xdg-open", bdir])
        except Exception:
            messagebox.showinfo("📂 Backup Folder", f"Path:\n{bdir}")

    def _k3_restore_backup(self):
        if not self._k3_selected_backup:
            messagebox.showinfo("Restore", "Select a backup from the list first.")
            return
        bpath = self._k3_selected_backup
        bname = os.path.basename(bpath)
        fpath = _main_script_path()

        if not messagebox.askyesno("↩️ Restore Backup",
                f"Restore this backup?\n\n{bname}\n\n"
                f"⚠️ Current file will be backed up first, then replaced.\n"
                f"MegaADB must be restarted after restore.\n\nContinue?"):
            return
        try:
            import shutil
            # Backup current before restore
            pre_restore = self._k3_create_backup(reason="pre_restore")
            # Restore
            shutil.copy2(bpath, fpath)
            self._k3_refresh_backup_list()
            self._k3_backup_status.config(text=f"✅ Restored! Pre-restore backup: {os.path.basename(pre_restore)}", fg=SUCCESS)
            messagebox.showinfo("✅ Restored",
                f"File restored from backup:\n{bname}\n\n"
                f"Pre-restore backup saved:\n{os.path.basename(pre_restore)}\n\n"
                f"⚡ Restart MegaADB to apply restored version.")
        except Exception as e:
            messagebox.showerror("Restore Error", str(e))

    def _k3_diff_backup(self):
        if not self._k3_selected_backup:
            messagebox.showinfo("Diff", "Select a backup from the list first.")
            return
        bpath = self._k3_selected_backup
        fpath = _main_script_path()

        def _do():
            try:
                import difflib
                with open(bpath, encoding="utf-8") as f:
                    old_lines = f.readlines()
                with open(fpath, encoding="utf-8") as f:
                    new_lines = f.readlines()

                diff = list(difflib.unified_diff(
                    old_lines, new_lines,
                    fromfile=f"BACKUP: {os.path.basename(bpath)}",
                    tofile="CURRENT: MegaADB_V7_ULTRA_PRO.py",
                    n=3
                ))

                # Show diff popup
                def _show():
                    d = tk.Toplevel(self.root)
                    d.title("🔍 Diff — Backup vs Current")
                    d.configure(bg=BG)
                    d.geometry("900x600")

                    tk.Label(d, text=f"🔍 Changes: Backup → Current  ({len(diff)} diff lines)",
                             bg=BG, fg="#a78bfa", font=FONT_B).pack(anchor="w", padx=8, pady=(6,2))

                    stats_add = sum(1 for l in diff if l.startswith("+") and not l.startswith("+++"))
                    stats_del = sum(1 for l in diff if l.startswith("-") and not l.startswith("---"))
                    tk.Label(d, text=f"  +{stats_add} lines added   -{stats_del} lines removed",
                             bg=BG, fg=SUBTEXT, font=FONT_SM).pack(anchor="w", padx=8)

                    txt_frame = tk.Frame(d, bg=BG)
                    txt_frame.pack(fill="both", expand=True, padx=8, pady=4)
                    hsb = tk.Scrollbar(txt_frame, orient="horizontal")
                    hsb.pack(side="bottom", fill="x")
                    vsb = tk.Scrollbar(txt_frame)
                    vsb.pack(side="right", fill="y")
                    txt = tk.Text(txt_frame, bg="#05050f", fg="#e2e8f0",
                                  font=("Courier New", 9), relief="flat",
                                  wrap="none", yscrollcommand=vsb.set, xscrollcommand=hsb.set)
                    txt.pack(fill="both", expand=True)
                    vsb.config(command=txt.yview)
                    hsb.config(command=txt.xview)
                    txt.tag_config("add",  foreground="#4ade80", background="#052e16")
                    txt.tag_config("del",  foreground="#ef4444", background="#2d0000")
                    txt.tag_config("head", foreground="#a78bfa", font=("Courier New",9,"bold"))
                    txt.tag_config("ctx",  foreground="#6b7280")

                    if not diff:
                        txt.insert("end", "✅ No differences found. Files are identical.\n", "add")
                    else:
                        for line in diff:
                            if line.startswith("+++") or line.startswith("---") or line.startswith("@@"):
                                txt.insert("end", line, "head")
                            elif line.startswith("+"):
                                txt.insert("end", line, "add")
                            elif line.startswith("-"):
                                txt.insert("end", line, "del")
                            else:
                                txt.insert("end", line, "ctx")
                    txt.config(state="disabled")

                    btn_row = tk.Frame(d, bg=BG)
                    btn_row.pack(fill="x", padx=8, pady=(0,6))
                    tk.Button(btn_row, text="📋 Copy Diff", bg=ACCENT, fg="white",
                              font=FONT_SM, relief="flat", padx=8, pady=4,
                              command=lambda: (self.root.clipboard_clear(),
                                              self.root.clipboard_append("".join(diff)))).pack(side="left", padx=(0,6))
                    tk.Button(btn_row, text="↩️ Restore This Backup", bg=RED, fg="white",
                              font=FONT_B, relief="flat", padx=8, pady=4,
                              command=lambda: (d.destroy(), self._k3_restore_backup())).pack(side="left")
                    tk.Button(btn_row, text="Close", bg=PANEL, fg=FG,
                              font=FONT_SM, relief="flat", padx=8, pady=4,
                              command=d.destroy).pack(side="right")

                self.root.after(0, _show)
            except Exception as e:
                self.root.after(0, lambda err=e: messagebox.showerror("Diff Error", str(err)))

        threading.Thread(target=_do, daemon=True).start()

    def _k3_delete_backup(self):
        if not self._k3_selected_backup:
            messagebox.showinfo("Delete", "Select a backup from the list first.")
            return
        bname = os.path.basename(self._k3_selected_backup)
        if not messagebox.askyesno("🗑️ Delete Backup", f"Delete this backup?\n\n{bname}\n\nThis cannot be undone."):
            return
        try:
            os.remove(self._k3_selected_backup)
            self._k3_selected_backup = None
            self._k3_refresh_backup_list()
            self._k3_backup_status.config(text="🗑️ Backup deleted.", fg=SUBTEXT)
        except Exception as e:
            messagebox.showerror("Delete Error", str(e))

    # ── K3 Tab 2: Auto Bug Fix ────────────────────────────────
    def _k3_build_bugfix_tab(self, parent):
        # Status bar
        status_bar = tk.Frame(parent, bg="#0d0d1a")
        status_bar.pack(fill="x", padx=8, pady=(8,4))
        tk.Label(status_bar, text="🔴 Auto Bug Fix — Real-time logcat monitoring + AI diagnosis",
                 bg="#0d0d1a", fg="#f87171", font=FONT_B).pack(side="left", padx=6, pady=4)
        self._k3_monitor_status = tk.Label(status_bar, text="⏹ Stopped", bg="#0d0d1a", fg=SUBTEXT, font=FONT_SM)
        self._k3_monitor_status.pack(side="right", padx=10)

        # Controls row
        ctrl = tk.Frame(parent, bg=BG)
        ctrl.pack(fill="x", padx=8, pady=(0,4))
        self._k3_monitor_running = False
        self._k3_monitor_thread = None

        tk.Button(ctrl, text="▶ Start Monitor", bg=SUCCESS, fg="white",
                  font=FONT_B, relief="flat", padx=10, pady=4,
                  command=self._k3_start_monitor).pack(side="left", padx=(0,6))
        tk.Button(ctrl, text="⏹ Stop", bg=RED, fg="white",
                  font=FONT_B, relief="flat", padx=10, pady=4,
                  command=self._k3_stop_monitor).pack(side="left", padx=(0,6))
        tk.Button(ctrl, text="🧹 Clear", bg=PANEL, fg=FG,
                  font=FONT_SM, relief="flat", padx=8, pady=4,
                  command=self._k3_clear_buglog).pack(side="left", padx=(0,12))

        # Filters
        tk.Label(ctrl, text="Detect:", bg=BG, fg=SUBTEXT, font=FONT_SM).pack(side="left")
        self._k3_filter_crash = tk.BooleanVar(value=True)
        self._k3_filter_anr   = tk.BooleanVar(value=True)
        self._k3_filter_oom   = tk.BooleanVar(value=True)
        self._k3_filter_err   = tk.BooleanVar(value=True)
        for txt, var in [("CRASH",self._k3_filter_crash),("ANR",self._k3_filter_anr),
                          ("OOM",self._k3_filter_oom),("ERROR",self._k3_filter_err)]:
            tk.Checkbutton(ctrl, text=txt, variable=var, bg=BG, fg=FG,
                           selectcolor=ENTRY_BG, activebackground=BG, font=FONT_SM).pack(side="left", padx=3)

        # Auto-fix toggle
        self._k3_autofix_en = tk.BooleanVar(value=True)
        tk.Checkbutton(ctrl, text="🤖 AI Auto-Fix", variable=self._k3_autofix_en,
                       bg=BG, fg="#a78bfa", selectcolor=ENTRY_BG, activebackground=BG,
                       font=FONT_B).pack(side="right", padx=6)

        # Split: left=live log, right=AI fixes
        split = tk.Frame(parent, bg=BG)
        split.pack(fill="both", expand=True, padx=8, pady=4)

        # Live logcat panel (left)
        left = tk.Frame(split, bg=BG)
        left.pack(side="left", fill="both", expand=True, padx=(0,4))
        tk.Label(left, text="📡 Live Logcat Stream:", bg=BG, fg=GREEN, font=FONT_B).pack(anchor="w")
        lsb = tk.Scrollbar(left)
        lsb.pack(side="right", fill="y")
        self._k3_live_log = tk.Text(left, bg="#050510", fg="#94a3b8", font=("Courier New", 9),
                                     yscrollcommand=lsb.set, relief="flat", state="disabled", wrap="none")
        self._k3_live_log.pack(fill="both", expand=True)
        lsb.config(command=self._k3_live_log.yview)
        self._k3_live_log.tag_config("crash", foreground="#ef4444")
        self._k3_live_log.tag_config("anr",   foreground="#f97316")
        self._k3_live_log.tag_config("oom",   foreground="#eab308")
        self._k3_live_log.tag_config("err",   foreground="#f87171")
        self._k3_live_log.tag_config("ok",    foreground="#4ade80")

        # AI Fix panel (right)
        right = tk.Frame(split, bg=BG, width=340)
        right.pack(side="right", fill="both", padx=(4,0))
        right.pack_propagate(False)
        tk.Label(right, text="🤖 AI Diagnosis & Auto-Fix:", bg=BG, fg="#a78bfa", font=FONT_B).pack(anchor="w")
        rsb = tk.Scrollbar(right)
        rsb.pack(side="right", fill="y")
        self._k3_fix_log = tk.Text(right, bg="#0a0a1a", fg="#e2e8f0", font=("Segoe UI", 9),
                                    yscrollcommand=rsb.set, relief="flat", state="disabled", wrap="word")
        self._k3_fix_log.pack(fill="both", expand=True)
        rsb.config(command=self._k3_fix_log.yview)
        self._k3_fix_log.tag_config("header", foreground="#a78bfa", font=("Segoe UI", 9, "bold"))
        self._k3_fix_log.tag_config("fix",    foreground="#86efac")
        self._k3_fix_log.tag_config("warn",   foreground="#fbbf24")
        self._k3_fix_log.tag_config("cmd",    foreground="#60a5fa", font=("Courier New", 9))

        # Bug counter
        self._k3_bug_count = 0
        self._k3_last_crash_pkg = ""
        self._k3_processed_crashes = set()

    def _k3_log_live(self, msg, tag=None):
        def _do():
            self._k3_live_log.config(state="normal")
            self._k3_live_log.insert("end", msg, tag or "")
            # Keep max 2000 lines
            lines = int(self._k3_live_log.index("end-1c").split(".")[0])
            if lines > 2000:
                self._k3_live_log.delete("1.0", f"{lines-1800}.0")
            self._k3_live_log.see("end")
            self._k3_live_log.config(state="disabled")
        self.root.after(0, _do)

    def _k3_log_fix(self, msg, tag=None):
        def _do():
            self._k3_fix_log.config(state="normal")
            self._k3_fix_log.insert("end", msg, tag or "")
            self._k3_fix_log.see("end")
            self._k3_fix_log.config(state="disabled")
        self.root.after(0, _do)

    def _k3_clear_buglog(self):
        self._k3_live_log.config(state="normal")
        self._k3_live_log.delete("1.0", "end")
        self._k3_live_log.config(state="disabled")
        self._k3_fix_log.config(state="normal")
        self._k3_fix_log.delete("1.0", "end")
        self._k3_fix_log.config(state="disabled")
        self._k3_bug_count = 0
        self._k3_processed_crashes = set()

    def _k3_start_monitor(self):
        if not self._dev():
            messagebox.showwarning("📱", "No device connected."); return
        if self._k3_monitor_running:
            messagebox.showinfo("Monitor", "Already running."); return
        self._k3_monitor_running = True
        self.root.after(0, lambda: self._k3_monitor_status.config(text="🟢 Monitoring...", fg=SUCCESS))
        self._k3_log_live("🟢 Live monitor started. Watching for crashes/ANR/OOM...\n", "ok")
        self._k3_monitor_thread = threading.Thread(target=self._k3_monitor_loop, daemon=True)
        self._k3_monitor_thread.start()

    def _k3_stop_monitor(self):
        self._k3_monitor_running = False
        self.root.after(0, lambda: self._k3_monitor_status.config(text="⏹ Stopped", fg=SUBTEXT))
        self._k3_log_live("⏹ Monitor stopped.\n", "ok")

    def _k3_monitor_loop(self):
        self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.READ_LOGS"], timeout=8)
        self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.DUMP"], timeout=8)
        import subprocess
        import re
        from megaadb.config import NO_WINDOW
        adb_path = getattr(self, "ADB_PATH", "adb")
        dev = getattr(self, "device_serial", None)
        cmd = [adb_path]
        if dev: cmd += ["-s", dev]
        cmd += ["logcat", "-v", "time", "-b", "crash,main,system"]

        try:
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    text=True, bufsize=1,
                                        creationflags=NO_WINDOW)
        except Exception as e:
            self._k3_log_live(f"❌ Could not start logcat: {e}\n", "err")
            self._k3_monitor_running = False
            return

        crash_buffer = []
        crash_collecting = False
        crash_pkg = ""

        CRASH_RE  = re.compile(r"FATAL EXCEPTION|AndroidRuntime.*FATAL|Process:.*died|art.*DoThrow")
        ANR_RE    = re.compile(r"ANR in |Input dispatch|Application is not responding|Timeout dispatching")
        OOM_RE    = re.compile(r"OutOfMemoryError|Low memory|onLowMemory|low_mem|Kill.*oom_adj")
        ERR_RE    = re.compile(r"\bE/\b|\bERROR\b|\bException\b")
        PKG_RE    = re.compile(r"Process:\s*([\w\.]+)")

        for line in proc.stdout:
            if not self._k3_monitor_running:
                proc.terminate()
                break

            line = line.rstrip()

            # Classify
            is_crash = self._k3_filter_crash.get() and bool(CRASH_RE.search(line))
            is_anr   = self._k3_filter_anr.get()   and bool(ANR_RE.search(line))
            is_oom   = self._k3_filter_oom.get()   and bool(OOM_RE.search(line))
            is_err   = self._k3_filter_err.get()   and bool(ERR_RE.search(line))

            if is_crash:
                # Extract package
                m = PKG_RE.search(line)
                if m: crash_pkg = m.group(1)
                crash_collecting = True
                crash_buffer = [line]
                self._k3_log_live(f"💥 {line}\n", "crash")
            elif is_anr:
                self._k3_log_live(f"🔴 ANR: {line}\n", "anr")
                if self._k3_autofix_en.get():
                    threading.Thread(target=self._k3_ai_diagnose, args=("ANR", line, ""), daemon=True).start()
            elif is_oom:
                self._k3_log_live(f"⚠️  OOM: {line}\n", "oom")
                if self._k3_autofix_en.get():
                    threading.Thread(target=self._k3_ai_diagnose, args=("OOM", line, ""), daemon=True).start()
            elif crash_collecting:
                crash_buffer.append(line)
                self._k3_log_live(f"  {line}\n", "crash")
                # Collect up to 30 lines for context
                if len(crash_buffer) >= 30 or "--- beginning of" in line:
                    crash_text = "\n".join(crash_buffer)
                    crash_key = crash_text[:100]
                    if crash_key not in self._k3_processed_crashes:
                        self._k3_processed_crashes.add(crash_key)
                        self._k3_bug_count += 1
                        if self._k3_autofix_en.get():
                            threading.Thread(target=self._k3_ai_diagnose,
                                             args=("CRASH", crash_pkg, crash_text),
                                             daemon=True).start()
                        else:
                            self._k3_log_fix(f"\n⚠️ CRASH detected in: {crash_pkg}\n(AI Auto-Fix is OFF)\n", "warn")
                    crash_collecting = False
                    crash_buffer = []
            elif is_err:
                self._k3_log_live(f"  {line}\n", "err")
            else:
                # Show only important normal lines (not spam)
                if any(x in line for x in ["W/", "I/ActivityManager", "I/System"]):
                    self._k3_log_live(f"{line}\n")

    def _k3_ai_diagnose(self, bug_type, pkg_or_line, stack_trace):
        """Send crash/ANR/OOM to AI for diagnosis and auto-fix suggestion."""
        self._k3_log_fix(f"\n{'═'*40}\n", None)
        self._k3_log_fix(f"🤖 AI Diagnosing {bug_type}...\n", "header")
        if pkg_or_line:
            self._k3_log_fix(f"   Package: {pkg_or_line}\n", "warn")

        prompt = (
            f"Android device bug detected via ADB logcat.\n"
            f"Bug type: {bug_type}\n"
            f"Package/Info: {pkg_or_line}\n"
        )
        if stack_trace:
            prompt += f"Stack trace:\n{stack_trace[:1500]}\n"
        prompt += (
            "\nProvide:\n"
            "1. Root cause (1-2 sentences)\n"
            "2. Severity: LOW/MEDIUM/HIGH/CRITICAL\n"
            "3. ADB commands to fix/mitigate (each on separate line starting with 'CMD:')\n"
            "4. User action needed (if any)\n"
            "Keep response under 200 words. Be specific."
        )

        collected = []
        done_event = threading.Event()

        def on_chunk(t): collected.append(t)
        def on_done(full):
            self._k3_render_ai_fix(bug_type, pkg_or_line, full)
            done_event.set()
        def on_error(e):
            self._k3_log_fix(f"   ❌ AI error: {e}\n", "warn")
            done_event.set()

        self._ai_call([{"role":"user","content":prompt}],
                      on_chunk=on_chunk, on_done=on_done, on_error=on_error)

    def _k3_render_ai_fix(self, bug_type, pkg, response):
        self._k3_log_fix("📋 Diagnosis:\n", "header")
        cmds = []
        for line in response.splitlines():
            if line.startswith("CMD:"):
                cmd = line[4:].strip()
                cmds.append(cmd)
                self._k3_log_fix(f"  ▸ {cmd}\n", "cmd")
            elif "CRITICAL" in line or "HIGH" in line:
                self._k3_log_fix(f"  {line}\n", "crash")
            elif "MEDIUM" in line or "LOW" in line:
                self._k3_log_fix(f"  {line}\n", "warn")
            else:
                self._k3_log_fix(f"  {line}\n", "fix")

        # Auto-apply ADB fix commands
        if cmds and self._k3_autofix_en.get():
            self._k3_log_fix(f"\n⚡ Auto-applying {len(cmds)} fix command(s)...\n", "header")
            for cmd in cmds:
                out, _, rc = self._shell(cmd)
                status = "✅" if rc == 0 else "⚠️"
                self._k3_log_fix(f"  {status} {cmd}\n     → {out.strip()[:80]}\n", "cmd")
            self._k3_log_fix("✅ Auto-fix applied.\n", "fix")

        # Special: if crash in specific app, offer force-stop
        if pkg and "." in pkg and bug_type == "CRASH":
            def _offer():
                if messagebox.askyesno("💥 App Crashed",
                        f"'{pkg}' crashed.\nForce-stop and clear cache?"):
                    self._shell(f"am force-stop {pkg}")
                    self._shell(f"pm clear {pkg}")
                    self._k3_log_fix(f"✅ Force-stopped + cleared: {pkg}\n", "fix")
            self.root.after(0, _offer)

    # ── K3 Tab 3: AI Chat ─────────────────────────────────────
    def _k3_build_chat_tab(self, parent):
        tk.Label(parent, text="💬 AI Chat — Ask anything about your device, ADB, repair, flashing...",
                 bg=BG, fg="#a78bfa", font=FONT_B).pack(anchor="w", padx=8, pady=(8,2))

        # Chat history display
        chat_frame = tk.Frame(parent, bg=BG)
        chat_frame.pack(fill="both", expand=True, padx=8, pady=4)
        csb = tk.Scrollbar(chat_frame)
        csb.pack(side="right", fill="y")
        self._k3_chat_display = tk.Text(chat_frame, bg="#08080f", fg="#e2e8f0",
                                         font=("Segoe UI", 10), yscrollcommand=csb.set,
                                         relief="flat", state="disabled", wrap="word")
        self._k3_chat_display.pack(fill="both", expand=True)
        csb.config(command=self._k3_chat_display.yview)
        self._k3_chat_display.tag_config("user",   foreground="#60a5fa", font=("Segoe UI",10,"bold"))
        self._k3_chat_display.tag_config("ai",     foreground="#86efac")
        self._k3_chat_display.tag_config("system", foreground="#6b7280", font=("Segoe UI",9,"italic"))
        self._k3_chat_display.tag_config("cmd",    foreground="#c084fc", font=("Courier New",10))
        self._k3_chat_display.tag_config("error",  foreground="#ef4444")

        # Quick prompts
        qp_frame = tk.Frame(parent, bg=BG)
        qp_frame.pack(fill="x", padx=8, pady=(0,4))
        tk.Label(qp_frame, text="Quick:", bg=BG, fg=SUBTEXT, font=FONT_SM).pack(side="left")
        quick_prompts = [
            "diagnose my device",
            "why is my battery draining fast",
            "how to fix bootloop",
            "check device health",
            "what ADB commands can help",
        ]
        for qp in quick_prompts:
            tk.Button(qp_frame, text=qp, bg=PANEL, fg=SUBTEXT,
                      font=("Segoe UI",8), relief="flat", padx=6, pady=2,
                      command=lambda p=qp: self._k3_quick_prompt(p)).pack(side="left", padx=2)

        # Input row
        inp_frame = tk.Frame(parent, bg=BG)
        inp_frame.pack(fill="x", padx=8, pady=(0,8))
        self._k3_chat_entry = tk.Entry(inp_frame, bg=ENTRY_BG, fg=FG, font=("Segoe UI",11),
                                        insertbackground=FG, relief="flat")
        self._k3_chat_entry.pack(side="left", fill="x", expand=True, ipady=6, padx=(0,6))
        tk.Button(inp_frame, text="Send ➤", bg="#7c3aed", fg="white",
                  font=FONT_B, relief="flat", padx=12, pady=5,
                  command=self._k3_send_chat).pack(side="left")
        tk.Button(inp_frame, text="🗑️", bg=PANEL, fg=FG,
                  font=FONT_SM, relief="flat", padx=6, pady=5,
                  command=self._k3_clear_chat).pack(side="left", padx=(4,0))
        self._k3_chat_entry.bind("<Return>", lambda e: self._k3_send_chat())

        # Init with device context
        self._k3_chat_history = []
        self._k3_chat_display.config(state="normal")
        self._k3_chat_display.insert("end", "🤖 K3 AI Chat ready. Ask anything about your Android device!\n", "system")
        self._k3_chat_display.insert("end", "   Device info will be included automatically for device-specific questions.\n\n", "system")
        self._k3_chat_display.config(state="disabled")

    def _k3_chat_append(self, text, tag=None):
        def _do():
            self._k3_chat_display.config(state="normal")
            self._k3_chat_display.insert("end", text, tag or "")
            self._k3_chat_display.see("end")
            self._k3_chat_display.config(state="disabled")
        self.root.after(0, _do)

    def _k3_quick_prompt(self, prompt):
        self._k3_chat_entry.delete(0, "end")
        self._k3_chat_entry.insert(0, prompt)
        self._k3_send_chat()

    def _k3_clear_chat(self):
        self._k3_chat_history = []
        self._k3_chat_display.config(state="normal")
        self._k3_chat_display.delete("1.0", "end")
        self._k3_chat_display.insert("end", "🤖 Chat cleared.\n\n", "system")
        self._k3_chat_display.config(state="disabled")

    def _k3_send_chat(self):
        msg = self._k3_chat_entry.get().strip()
        if not msg: return
        if not self.ai_api_key:
            messagebox.showwarning("API Key", "No AI API key set.\nGo to 🤖 AI Assistant tab → set API key first.")
            return
        self._k3_chat_entry.delete(0, "end")
        self._k3_chat_append(f"👤 You: {msg}\n", "user")

        # Auto-attach device info if device connected
        device_ctx = ""
        if self._dev():
            out, _, _ = self._shell(
                "getprop ro.product.model ; getprop ro.product.brand ; "
                "getprop ro.build.version.release ; getprop ro.board.platform ; "
                "cat /sys/class/power_supply/battery/capacity 2>/dev/null ; "
                "cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null"
            )
            lines = out.splitlines()
            device_ctx = (
                f"\n[Device Context: {lines[0].strip() if lines else '?'} "
                f"({lines[1].strip() if len(lines)>1 else '?'}), "
                f"Android {lines[2].strip() if len(lines)>2 else '?'}, "
                f"SOC: {lines[3].strip() if len(lines)>3 else '?'}, "
                f"Battery: {lines[4].strip() if len(lines)>4 else '?'}%, "
                f"Temp: {int(lines[5].strip())/1000 if len(lines)>5 and lines[5].strip().isdigit() and int(lines[5].strip())>1000 else lines[5].strip() if len(lines)>5 else '?'}°C]"
            )

        system_prompt = (
            "You are K3 AI — an expert Android device assistant embedded in MegaADB tool.\n"
            "You help with: ADB commands, device repair, flashing, debugging, app issues, "
            "performance, battery, network, bootloader, recovery, custom ROMs, and all Android topics.\n"
            "Be concise. Format ADB commands clearly. If suggesting ADB commands, prefix with 'adb shell'.\n"
            "Always consider device safety first."
        )

        full_msg = msg + device_ctx
        self._k3_chat_history.append({"role": "user", "content": full_msg})
        # Keep last 20 messages
        if len(self._k3_chat_history) > 20:
            self._k3_chat_history = self._k3_chat_history[-20:]

        self._k3_chat_append("🤖 K3 AI: ", "ai")

        full_response = []
        def on_chunk(t):
            full_response.append(t)
            # Detect ADB commands and color them
            self._k3_chat_append(t, "ai")

        def on_done(full):
            self._k3_chat_history.append({"role": "assistant", "content": full})
            self._k3_chat_append("\n\n", None)

        def on_error(e):
            self._k3_chat_append(f"\n❌ Error: {e}\n\n", "error")

        threading.Thread(target=self._ai_call,
                         kwargs=dict(messages=self._k3_chat_history,
                                     system_prompt=system_prompt,
                                     on_chunk=on_chunk, on_done=on_done, on_error=on_error),
                         daemon=True).start()
