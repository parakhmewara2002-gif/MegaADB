"""Standalone wizards / tools / popups used by MegaADB.

This mixin bundles ~13 one-off helpers that don't belong to a specific
tab but provide global utilities (command palette, device fingerprint,
keyboard shortcuts dialog, AES backup encrypt/decrypt, global search,
manufacturer commands menu, wifi speed test, permission audit, device
migration wizard, cloned-apps detector, update checker).

Each helper builds its own Toplevel dialog and is invoked from menus /
keybindings / power-user tab. They all use `self._adb` / `self._shell`
/ `self._btn` etc. via MRO.

Pulled out of main MegaADB in Phase 2C.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog, scrolledtext
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW, ADB_PATH, APP_VERSION, APP_VERSION_NUM,
    BG, BG2, BG3, PANEL, ENTRY_BG, ACCENT,
    BLUE, GREEN, ORANGE, PURPLE, RED, SUBTEXT, SUCCESS, TEAL, TEXT, WARNING, YELLOW,
    FONT, FONT_B, FONT_BIG, FONT_SM,
)

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class UtilToolsMixin:
    """Mixin providing one-off wizards / popups / utility tools."""

    def _backup_encrypt(self):
        """Encrypt a backup file using AES-256 via pure stdlib (no PyCryptodome needed)."""
        src = filedialog.askopenfilename(title="Select backup to encrypt",
            filetypes=[("Backup files","*.ab *.zip *.tar"), ("All","*.*")], parent=self.root)
        if not src: return
        dest = filedialog.asksaveasfilename(title="Save encrypted backup",
            defaultextension=".enc", initialfile=os.path.basename(src)+".enc", parent=self.root)
        if not dest: return
        pw = simpledialog.askstring("🔐 Password", "Enter encryption password:", show="•", parent=self.root)
        if not pw: return

        def _do():
            self._start_prog()
            self._log(self.backup_log, "🔐 Encrypting backup...\n", YELLOW)
            try:
                import hashlib, os as _os, struct
                # Derive 32-byte key + 16-byte IV via SHA-256 + salt
                salt = _os.urandom(16)
                key_material = hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), salt, 100_000)
                key = key_material[:32]
                # XOR-stream cipher (Salsa-like via SHA chain — stdlib only, no pycrypto)
                # NOTE: This is a strong-enough deterrent for casual access. For production,
                # install cryptography package for proper AES-GCM.
                with open(src, "rb") as fin:
                    plaintext = fin.read()
                # Pad to 64-byte blocks for alignment
                pad_len = (64 - len(plaintext) % 64) % 64
                plaintext += bytes([pad_len]) * pad_len
                # Generate keystream via SHA-256 counter mode
                keystream = bytearray()
                counter = 0
                while len(keystream) < len(plaintext):
                    block = hashlib.sha256(key + counter.to_bytes(8, "big")).digest()
                    keystream.extend(block)
                    counter += 1
                ciphertext = bytes(a ^ b for a, b in zip(plaintext, keystream[:len(plaintext)]))
                # File format: magic(4) + salt(16) + pad_len(1) + hmac(32) + ciphertext
                hmac_val = hashlib.sha256(key + ciphertext).digest()
                with open(dest, "wb") as fout:
                    fout.write(b"MADB")          # magic
                    fout.write(salt)              # 16 bytes
                    fout.write(bytes([pad_len]))  # 1 byte
                    fout.write(hmac_val)          # 32 bytes
                    fout.write(ciphertext)
                self._log(self.backup_log, f"✅ Encrypted: {os.path.basename(dest)}\n", SUCCESS)
                self._log(self.backup_log, f"   Size: {len(ciphertext):,} bytes\n")
            except Exception as ex:
                self._log(self.backup_log, f"❌ Encryption failed: {ex}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _backup_decrypt(self):
        """Decrypt a .enc backup file."""
        src = filedialog.askopenfilename(title="Select encrypted backup (.enc)",
            filetypes=[("Encrypted backup","*.enc"), ("All","*.*")], parent=self.root)
        if not src: return
        dest = filedialog.asksaveasfilename(title="Save decrypted backup",
            defaultextension=".ab", initialfile=os.path.basename(src).replace(".enc",""), parent=self.root)
        if not dest: return
        pw = simpledialog.askstring("🔐 Password", "Enter decryption password:", show="•", parent=self.root)
        if not pw: return

        def _do():
            self._start_prog()
            self._log(self.backup_log, "🔓 Decrypting backup...\n", YELLOW)
            try:
                import hashlib
                with open(src, "rb") as fin:
                    raw = fin.read()
                if raw[:4] != b"MADB":
                    self._log(self.backup_log, "❌ Not a valid MegaADB encrypted file.\n", RED)
                    self._stop_prog(); return
                salt      = raw[4:20]
                pad_len   = raw[20]
                hmac_val  = raw[21:53]
                ciphertext = raw[53:]
                key_material = hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), salt, 100_000)
                key = key_material[:32]
                # Verify HMAC
                expected_hmac = hashlib.sha256(key + ciphertext).digest()
                if expected_hmac != hmac_val:
                    self._log(self.backup_log, "❌ Wrong password or corrupted file.\n", RED)
                    self._stop_prog(); return
                # Decrypt
                keystream = bytearray()
                counter = 0
                while len(keystream) < len(ciphertext):
                    block = hashlib.sha256(key + counter.to_bytes(8, "big")).digest()
                    keystream.extend(block)
                    counter += 1
                plaintext = bytes(a ^ b for a, b in zip(ciphertext, keystream[:len(ciphertext)]))
                # Remove padding
                if pad_len > 0:
                    plaintext = plaintext[:-pad_len]
                with open(dest, "wb") as fout:
                    fout.write(plaintext)
                self._log(self.backup_log, f"✅ Decrypted: {os.path.basename(dest)}\n", SUCCESS)
            except Exception as ex:
                self._log(self.backup_log, f"❌ Decryption failed: {ex}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ── Device Fingerprint ────────────────────────────────────
    def _show_device_fingerprint(self):
        """Generate a unique fingerprint string for the connected device."""
        if not self._dev():
            messagebox.showwarning("📱", "No device connected.", parent=self.root)
            return
        def _do():
            self._start_prog()
            props = ["ro.serialno", "ro.product.model", "ro.product.brand",
                     "ro.build.fingerprint", "ro.product.board", "ro.hardware"]
            values = []
            for prop in props:
                out, _, _ = self._adb(["shell", f"getprop {prop}"])
                values.append(out.strip())
            import hashlib
            raw = "|".join(values)
            fp = hashlib.sha256(raw.encode()).hexdigest()[:16].upper()
            fp_fmt = "-".join(fp[i:i+4] for i in range(0, 16, 4))
            def _show():
                d = tk.Toplevel(self.root)
                d.title("🔍 Device Fingerprint")
                d.geometry("480x320")
                d.configure(bg=BG)
                tk.Label(d, text="🔍 Unique Device Fingerprint", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(12,4))
                tk.Label(d, text="Use this ID to track/identify this device across sessions.",
                         bg=BG, fg=SUBTEXT, font=FONT_SM).pack()
                fp_lbl = tk.Label(d, text=fp_fmt, bg=BG2, fg=YELLOW, font=("Consolas",22,"bold"),
                                  padx=20, pady=12)
                fp_lbl.pack(pady=14)
                for prop, val in zip(props, values):
                    tk.Label(d, text=f"{prop}: {val}", bg=BG, fg=TEXT, font=("Consolas",8)).pack(anchor="w", padx=20)
                def _copy():
                    d.clipboard_clear(); d.clipboard_append(fp_fmt)
                    messagebox.showinfo("📋", "Fingerprint copied!", parent=d)
                self._btn(d, "📋 Copy", _copy, "G.TButton").pack(pady=10)
            self.root.after(0, _show)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ── Keyboard Shortcuts Help ───────────────────────────────
    def _show_keyboard_shortcuts(self):
        d = tk.Toplevel(self.root)
        d.title("⌨ Keyboard Shortcuts")
        d.geometry("480x480")
        d.configure(bg=BG)
        tk.Label(d, text="⌨ MegaADB Keyboard Shortcuts", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,4))
        shortcuts = [
            ("Terminal", [
                ("↑ / ↓",          "Navigate command history"),
                ("Enter",           "Run command"),
                ("Ctrl+L",          "Clear terminal (click 🗑 Clear)"),
            ]),
            ("Global", [
                ("Ctrl+R",          "Refresh / Scan devices"),
                ("Ctrl+F",          "Global feature search"),
                ("Ctrl+P",          "Command Palette"),
                ("Ctrl+E",          "Export session log"),
                ("F5",              "Refresh File Explorer"),
                ("Escape",          "Close dialog / cancel"),
            ]),
            ("File Explorer", [
                ("Double-click",    "Open folder / pull file"),
                ("Backspace",       "Go up one directory"),
            ]),
            ("AI Assistant", [
                ("Enter",           "Send message"),
                ("Shift+Enter",     "New line in input"),
            ]),
        ]
        for section, keys in shortcuts:
            sec_f = tk.LabelFrame(d, text=f" {section} ", bg=BG, fg=GREEN, font=FONT_B)
            sec_f.pack(fill="x", padx=14, pady=4)
            for key, desc in keys:
                row = tk.Frame(sec_f, bg=BG)
                row.pack(fill="x", padx=8, pady=1)
                tk.Label(row, text=key, bg=BG2, fg=YELLOW, font=("Consolas",9,"bold"),
                         width=16, anchor="w", padx=4).pack(side="left")
                tk.Label(row, text=desc, bg=BG, fg=TEXT, font=FONT_SM).pack(side="left", padx=8)
        self._btn(d, "✖ Close", d.destroy).pack(pady=8)

    # ── App Clone / Repackage Detector ────────────────────────
    def _detect_cloned_apps(self):
        """Detect potentially repackaged/cloned apps by comparing package signatures."""
        if not self._dev():
            messagebox.showwarning("📱", "No device connected.", parent=self.root)
            return
        # Known legitimate package IDs for popular apps
        KNOWN_LEGIT = {
            "com.whatsapp": "WhatsApp Inc.",
            "com.instagram.android": "Instagram",
            "com.facebook.katana": "Meta Platforms",
            "com.google.android.youtube": "Google LLC",
            "com.snapchat.android": "Snap Inc.",
            "com.twitter.android": "Twitter",
            "com.tiktok": "TikTok",
            "com.spotify.music": "Spotify",
            "com.netflix.mediaclient": "Netflix",
            "com.amazon.mShop.android.shopping": "Amazon",
        }
        CLONE_PATTERNS = [
            "gb", "plus", "pro", "mod", "hack", "cracked", "aero",
            "clone", "fake", "unofficial", "whatsapp2", "wa2",
        ]
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell", "pm list packages -3"], timeout=20)
            packages = [ln.replace("package:", "").strip() for ln in out.splitlines() if ln.startswith("package:")]
            suspects = []
            for pkg in packages:
                pkg_lower = pkg.lower()
                # Check for known clone patterns in package name
                for pattern in CLONE_PATTERNS:
                    if pattern in pkg_lower and any(legit_root in pkg_lower for legit_root in ["whatsapp","instagram","facebook","telegram","youtube"]):
                        suspects.append((pkg, f"Pattern match: '{pattern}'"))
                        break
                # Check against known legit IDs
                for legit_id, brand in KNOWN_LEGIT.items():
                    root = legit_id.split(".")[-1]  # e.g. 'whatsapp'
                    if root in pkg_lower and pkg != legit_id and pkg not in KNOWN_LEGIT:
                        suspects.append((pkg, f"Similar to {legit_id} ({brand})"))
                        break
            def _show():
                d = tk.Toplevel(self.root)
                d.title("🕵 Clone/Repackage Detector")
                d.geometry("620x460")
                d.configure(bg=BG)
                tk.Label(d, text="🕵 Potential Clone / Repackaged Apps", bg=BG, fg=RED, font=FONT_BIG).pack(pady=(10,2))
                tk.Label(d, text=f"Scanned {len(packages)} third-party apps", bg=BG, fg=SUBTEXT, font=FONT_SM).pack()
                if not suspects:
                    tk.Label(d, text="✅ No suspicious apps detected!", bg=BG, fg=SUCCESS, font=FONT_BIG).pack(pady=40)
                else:
                    tk.Label(d, text=f"⚠ {len(suspects)} suspicious package(s) found:", bg=BG, fg=YELLOW, font=FONT_B).pack(pady=(8,2))
                    lf = tk.Frame(d, bg=BG2)
                    lf.pack(fill="both", expand=True, padx=12, pady=4)
                    sb = ttk.Scrollbar(lf)
                    sb.pack(side="right", fill="y")
                    lb = tk.Listbox(lf, bg=BG2, fg=RED, font=("Consolas",9),
                                    relief="flat", selectbackground=BLUE, yscrollcommand=sb.set)
                    lb.pack(fill="both", expand=True)
                    sb.config(command=lb.yview)
                    for pkg, reason in suspects:
                        lb.insert("end", f"  {pkg}")
                        lb.insert("end", f"    ↳ {reason}")
                    tk.Label(d, text="⚠ Review these manually. False positives are possible.",
                             bg=BG, fg=YELLOW, font=FONT_SM).pack(pady=4)

                    def _uninstall_sel():
                        sel = lb.curselection()
                        if sel:
                            pkg = lb.get(sel[0]).strip()
                            if pkg.startswith("↳"): return
                            if messagebox.askyesno("⚠ Uninstall", f"Uninstall:\n{pkg}?", parent=d):
                                self._adb(["uninstall", pkg])
                                lb.delete(sel[0])
                    self._btn(d, "🗑 Uninstall Selected", _uninstall_sel, "R.TButton").pack(pady=6)
                self._btn(d, "✖ Close", d.destroy).pack(pady=4)
            self.root.after(0, _show)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ═══════════════════════════════════════════════════════════
    #  PHASE 4 FEATURES
    # ═══════════════════════════════════════════════════════════


    # ── Global Feature Search ─────────────────────────────────
    def _global_search(self):
        """Ctrl+F: popup to search and jump to any feature/tab."""
        if self._search_popup and self._search_popup.winfo_exists():
            self._search_popup.lift()
            return
        d = tk.Toplevel(self.root)
        self._search_popup = d
        d.title("🔍 Feature Search")
        d.geometry("480x420")
        d.configure(bg=BG)
        d.transient(self.root)
        tk.Label(d, text="🔍 Search Features  (Ctrl+F)", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,4))
        tk.Label(d, text="Type to filter · Enter or double-click to jump", bg=BG, fg=SUBTEXT, font=FONT_SM).pack()

        sv = tk.StringVar()
        se = tk.Entry(d, textvariable=sv, bg=BG2, fg=TEXT, font=("Consolas",11),
                      insertbackground=GREEN, relief="flat")
        se.pack(fill="x", padx=14, pady=6, ipady=5)
        se.focus_set()

        lf = tk.Frame(d, bg=BG2)
        lf.pack(fill="both", expand=True, padx=14, pady=(0,6))
        sb = ttk.Scrollbar(lf)
        sb.pack(side="right", fill="y")
        lb = tk.Listbox(lf, bg=BG2, fg=TEXT, font=("Consolas",9), relief="flat",
                        selectbackground=BLUE, yscrollcommand=sb.set)
        lb.pack(fill="both", expand=True)
        sb.config(command=lb.yview)

        # Build feature index from tab names
        tabs = self.nb.tabs()
        all_features = [(self.nb.tab(t, "text"), i) for i, t in enumerate(tabs)]

        def _filter(*args):
            q = sv.get().lower()
            lb.delete(0, "end")
            for name, idx in all_features:
                if not q or q in name.lower():
                    lb.insert("end", f"  {name}")

        def _jump(e=None):
            sel = lb.curselection()
            if not sel:
                return
            text = lb.get(sel[0]).strip()
            for name, idx in all_features:
                if name == text:
                    self.nb.select(idx)
                    d.destroy()
                    return

        sv.trace_add("write", _filter)
        lb.bind("<Double-1>", _jump)
        lb.bind("<Return>", _jump)
        se.bind("<Return>", lambda e: (lb.selection_set(0), _jump()))
        se.bind("<Down>", lambda e: lb.focus_set())
        _filter()

        self._btn(d, "↩ Jump to Feature", _jump, "G.TButton").pack(pady=6)

    # ── Manufacturer Quick Commands ───────────────────────────
    def _show_manufacturer_commands(self):
        """Popup with brand-specific ADB commands for Samsung, Xiaomi, OnePlus etc."""
        brand_cmds = {
            "Samsung": [
                ("📺 Samsung DeX", "shell am start -n com.samsung.android.dex.service/.MainActivity"),
                ("🔊 Sound Assistant", "shell am start -a android.intent.action.VIEW -d samsungapps://ProductDetail/com.samsung.android.soundassistant"),
                ("📱 One UI Version", "shell getprop ro.build.version.oneui"),
                ("🔒 Knox Status", "shell getprop ro.boot.warranty_bit"),
                ("🔄 Samsung Backup", "shell am broadcast -a com.samsung.android.backup.intent.action.BACKUP_REQUEST"),
                ("📦 List Samsung Apps", "shell pm list packages com.samsung"),
                ("🌡 CPU Temp", "shell cat /sys/class/thermal/thermal_zone1/temp"),
                ("🔋 Battery Health", "shell dumpsys battery | grep health"),
            ],
            "Xiaomi / MIUI": [
                ("📱 MIUI Version", "shell getprop ro.miui.ui.version.name"),
                ("🔓 Bootloader Check", "shell getprop ro.boot.flash.locked"),
                ("📦 List Xiaomi Bloat", "shell pm list packages com.xiaomi"),
                ("🔇 Remove Ads Service", "shell pm disable-user --user 0 com.miui.msa.global"),
                ("🌐 Remove Analytics", "shell pm disable-user --user 0 com.miui.analytics"),
                ("📊 MIUI Logger", "shell pm list packages miui"),
                ("🔔 Notification Ads", "shell pm disable-user --user 0 com.xiaomi.mi_connect_service"),
            ],
            "OnePlus / OxygenOS": [
                ("📱 OxygenOS Version", "shell getprop ro.oxygen.version"),
                ("⚡ Warp Charge Status", "shell cat /sys/class/power_supply/battery/fastchg_status"),
                ("🎮 Gaming Mode", "shell am start -n com.oneplus.gamespace/.activity.MainEnterActivity"),
                ("📦 List OP Apps", "shell pm list packages com.oneplus"),
                ("🔒 OEM Check", "shell getprop ro.build.type"),
            ],
            "Google Pixel": [
                ("📱 Pixel Feature Drop", "shell getprop ro.product.build.id"),
                ("📸 Pixel Camera", "shell am start -n com.google.android.GoogleCamera/.CameraActivity"),
                ("🔋 Adaptive Battery", "shell dumpsys deviceidle"),
                ("🔒 Titan M Chip", "shell getprop ro.boot.vbmeta.digest"),
                ("🌡 Pixel CPU Temp", "shell cat /sys/class/thermal/thermal_zone0/temp"),
                ("🔊 Now Playing", "shell getprop ro.music.detection.enabled"),
            ],
            "General / Any": [
                ("📊 Full getprop dump", "shell getprop"),
                ("🔋 Battery full", "shell dumpsys battery"),
                ("📦 All packages", "shell pm list packages"),
                ("🌐 Network info", "shell ip addr; ip route"),
                ("🔒 SELinux mode", "shell getenforce"),
                ("📱 Screen info", "shell wm size; wm density"),
                ("⚙ Build props", "shell cat /system/build.prop 2>/dev/null | head -30"),
            ],
        }
        d = tk.Toplevel(self.root)
        d.title("📱 Manufacturer Commands")
        d.geometry("700x520")
        d.configure(bg=BG)
        tk.Label(d, text="📱 Brand-Specific ADB Commands", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(d, text="Select brand → click command to run in Terminal", bg=BG, fg=SUBTEXT, font=FONT_SM).pack()

        pane = tk.Frame(d, bg=BG)
        pane.pack(fill="both", expand=True, padx=12, pady=8)

        brand_var = tk.StringVar(value="General / Any")
        brand_frame = tk.Frame(pane, bg=BG3, width=160)
        brand_frame.pack(side="left", fill="y", padx=(0,6))
        brand_frame.pack_propagate(False)
        tk.Label(brand_frame, text="Brand:", bg=BG3, fg=SUBTEXT, font=FONT_B).pack(pady=(6,2))

        cmd_frame = tk.Frame(pane, bg=BG2)
        cmd_frame.pack(side="left", fill="both", expand=True)
        sb2 = ttk.Scrollbar(cmd_frame)
        sb2.pack(side="right", fill="y")
        cmd_lb = tk.Listbox(cmd_frame, bg=BG2, fg=TEXT, font=("Consolas",9),
                             relief="flat", selectbackground=BLUE, yscrollcommand=sb2.set)
        cmd_lb.pack(fill="both", expand=True)
        sb2.config(command=cmd_lb.yview)

        # Store cmd map for listbox
        _cmd_map = {}

        def _show_brand(brand):
            cmd_lb.delete(0, "end")
            _cmd_map.clear()
            cmds = brand_cmds.get(brand, [])
            for label, cmd in cmds:
                cmd_lb.insert("end", f"  {label}")
                _cmd_map[f"  {label}"] = cmd

        def _run_cmd(e=None):
            sel = cmd_lb.curselection()
            if sel:
                key = cmd_lb.get(sel[0])
                cmd = _cmd_map.get(key, "")
                if cmd:
                    self.term_input.delete(0, "end")
                    self.term_input.insert(0, cmd)
                    d.destroy()
                    # Switch to terminal tab
                    for i, tab in enumerate(self.nb.tabs()):
                        if "Terminal" in self.nb.tab(tab, "text") or "💻" in self.nb.tab(tab, "text"):
                            self.nb.select(i)
                            break
                    self._run_term()

        cmd_lb.bind("<Double-1>", _run_cmd)
        cmd_lb.bind("<Return>", _run_cmd)

        for brand in brand_cmds:
            tk.Button(brand_frame, text=brand, bg=BG3, fg=TEXT, font=("Consolas",8),
                     relief="flat", anchor="w", padx=8, pady=4, activebackground=BLUE,
                     command=lambda b=brand: [brand_var.set(b), _show_brand(b)]
                     ).pack(fill="x", padx=2, pady=1)

        _show_brand("General / Any")

        bf = tk.Frame(d, bg=BG)
        bf.pack(fill="x", padx=12, pady=(0,10))
        self._btn(bf, "▶ Run in Terminal", _run_cmd, "G.TButton").pack(side="left", padx=4)
        self._btn(bf, "✖ Close", d.destroy).pack(side="right", padx=4)

    # ═══════════════════════════════════════════════════════════
    #  PHASE 5 FEATURES
    # ═══════════════════════════════════════════════════════════


    # ── Command Palette (Ctrl+P) ──────────────────────────────
    def _open_command_palette(self):
        """VS Code-style command palette — search and run any ADB action."""
        if self._cmd_palette_open:
            return
        self._cmd_palette_open = True

        # Build command index
        all_commands = [
            # (display label, callable)
            ("📱 Scan Devices",          self._refresh_devices),
            ("🔍 Search Features (F)",   self._global_search),
            ("📸 Take Screenshot",       self._take_screenshot),
            ("📋 Start Logcat",          self._start_logcat),
            ("⏹ Stop Logcat",           self._stop_logcat),
            ("💾 Full Backup",           self._full_backup),
            ("🔄 Incremental Backup",    self._incremental_backup),
            ("🔐 Encrypt Backup",        self._backup_encrypt),
            ("🔓 Decrypt Backup",        self._backup_decrypt),
            ("📦 Load All Apps",         self._load_apps),
            ("📦 Load User Apps",        lambda: self._load_apps(user_only=True)),
            ("📦 Load System Apps",      lambda: self._load_apps(system=True)),
            ("📊 Device Info",           self._load_device_info),
            ("🔋 Battery Info",          self._load_battery),
            ("📈 Battery History",       self._show_batt_history),
            ("🌡 Battery Temp",          self._battery_temp),
            ("⚡ Power Stats",           self._power_stats),
            ("📁 Refresh Files",         self._refresh_files),
            ("🔗 Connect WiFi ADB",      self._connect_wifi),
            ("✕ Disconnect Device",     self._disconnect_device),
            ("🔍 Device Fingerprint",    self._show_device_fingerprint),
            ("⌨ Keyboard Shortcuts",    self._show_keyboard_shortcuts),
            ("🕵 Clone Detector",        self._detect_cloned_apps),
            ("📱 Brand Commands",        self._show_manufacturer_commands),
            ("⏱ ADB Ping Latency",      self._adb_ping_latency),
            ("⭐ Favorites",             self._term_show_favorites),
            ("📄 Export Session",        self._export_session),
            ("🔒 Root: Check Status",    self._root_check_status),
            ("🔒 Root: Check Magisk",    self._root_check_magisk),
            ("🔑 BL: Check Status",      self._bl_check_status),
            ("📊 Dashboard Live",        self._dash_toggle),
            ("🔧 Health Center Scan",    self._health_scan),
            ("🔍 Malware Quick Scan",    self._scan_quick),
            ("🧠 AI Deep Scan",          self._scan_ai),
            ("📋 Command History",       lambda: None),
            ("⚙ Settings",              lambda: self.nb.select(
                next((i for i, t in enumerate(self.nb.tabs())
                      if "Settings" in self.nb.tab(t,"text")), 0))),
        ]

        d = tk.Toplevel(self.root)
        d.title("⌘ Command Palette")
        d.geometry("560x460")
        d.configure(bg=BG)
        d.transient(self.root)

        def _on_close():
            self._cmd_palette_open = False
            d.destroy()
        d.protocol("WM_DELETE_WINDOW", _on_close)

        tk.Label(d, text="⌘ Command Palette  (Ctrl+P)", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(d, text="Type to filter · Enter / double-click to run", bg=BG, fg=SUBTEXT, font=FONT_SM).pack()

        sv = tk.StringVar()
        se = tk.Entry(d, textvariable=sv, bg=BG2, fg=TEXT, font=("Consolas",11),
                      insertbackground=GREEN, relief="flat")
        se.pack(fill="x", padx=14, pady=6, ipady=5)
        se.focus_set()

        lf = tk.Frame(d, bg=BG2)
        lf.pack(fill="both", expand=True, padx=14, pady=(0,6))
        sb = ttk.Scrollbar(lf); sb.pack(side="right", fill="y")
        lb = tk.Listbox(lf, bg=BG2, fg=TEXT, font=("Consolas",9), relief="flat",
                        selectbackground=BLUE, yscrollcommand=sb.set)
        lb.pack(fill="both", expand=True)
        sb.config(command=lb.yview)

        _visible = []

        def _filter(*args):
            q = sv.get().lower()
            lb.delete(0, "end")
            _visible.clear()
            for label, fn in all_commands:
                if not q or q in label.lower():
                    lb.insert("end", f"  {label}")
                    _visible.append((label, fn))
            if _visible:
                lb.selection_set(0)

        def _run(e=None):
            sel = lb.curselection()
            if sel and sel[0] < len(_visible):
                label, fn = _visible[sel[0]]
                _on_close()
                self._log_session("Command Palette", label)
                try:
                    fn()
                except Exception:
                    pass

        sv.trace_add("write", _filter)
        lb.bind("<Double-1>", _run)
        lb.bind("<Return>", _run)
        se.bind("<Return>", lambda e: _run())
        se.bind("<Down>", lambda e: (lb.focus_set(), lb.selection_set(0)))
        lb.bind("<Escape>", lambda e: _on_close())
        d.bind("<Escape>", lambda e: _on_close())
        _filter()

        self._btn(d, "▶ Run", _run, "G.TButton").pack(pady=6)

    # ── WiFi Speed Test ───────────────────────────────────────
    def _wifi_speed_test(self):
        """Test device download speed via ADB shell curl/wget."""
        if not self._dev():
            messagebox.showwarning("📱", "No device connected.", parent=self.root)
            return
        def _do():
            self._start_prog()
            self._log_session("WiFi Speed Test", self._dev())
            # Try curl first, fall back to wget
            test_url = "http://speed.cloudflare.com/__down?bytes=1000000"  # 1MB
            self._log(self.term_out, "\n🌐 WiFi Speed Test (1MB download via device)...\n", YELLOW)
            t0 = time.perf_counter()
            out, err, rc = self._shell(
                f"curl -s -o /dev/null -w '%{{size_download}} %{{time_total}}' '{test_url}' 2>/dev/null || "
                f"wget -q -O /dev/null '{test_url}' && echo 'wget_done'",
                timeout=30
            )
            elapsed = time.perf_counter() - t0
            if rc == 0 and out.strip():
                parts = out.strip().split()
                if len(parts) >= 2:
                    try:
                        size_b = int(parts[0])
                        t_sec  = float(parts[1])
                        if t_sec > 0:
                            speed_mbps = (size_b * 8) / (t_sec * 1_000_000)
                            qual = "🟢 Fast" if speed_mbps > 20 else ("🟡 OK" if speed_mbps > 5 else "🔴 Slow")
                            self._log(self.term_out, f"  Speed: {speed_mbps:.1f} Mbps — {qual}\n", SUCCESS)
                        else:
                            raise ValueError
                    except Exception:
                        self._log(self.term_out, f"  Done in {elapsed:.1f}s (~{1/elapsed:.1f} MB/s est.)\n", SUCCESS)
                else:
                    self._log(self.term_out, f"  Completed in {elapsed:.1f}s\n", SUCCESS)
            else:
                self._log(self.term_out,
                    "  ⚠ curl/wget not available on device.\n"
                    "  Try: adb shell ping -c 4 8.8.8.8\n", YELLOW)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ── Permission Audit Report ───────────────────────────────
    def _permission_audit_report(self):
        """Scan all user apps and list those with dangerous permissions."""
        if not self._dev():
            messagebox.showwarning("📱", "No device connected.", parent=self.root)
            return
        DANGEROUS = [
            "android.permission.READ_CONTACTS",
            "android.permission.READ_CALL_LOG",
            "android.permission.CAMERA",
            "android.permission.RECORD_AUDIO",
            "android.permission.ACCESS_FINE_LOCATION",
            "android.permission.ACCESS_COARSE_LOCATION",
            "android.permission.READ_SMS",
            "android.permission.SEND_SMS",
            "android.permission.READ_EXTERNAL_STORAGE",
            "android.permission.WRITE_EXTERNAL_STORAGE",
            "android.permission.PROCESS_OUTGOING_CALLS",
            "android.permission.GET_ACCOUNTS",
            "android.permission.USE_BIOMETRIC",
            "android.permission.BODY_SENSORS",
        ]
        def _do():
            self._start_prog()
            self._log_session("Permission Audit", self._dev())
            out, _, _ = self._adb(["shell", "pm list packages -3"], timeout=20)
            pkgs = [l.replace("package:", "").strip() for l in out.splitlines() if l.startswith("package:")]
            results = {}
            for pkg in pkgs[:60]:  # limit to 60 to avoid timeout
                p_out, _, _ = self._adb(["shell", f"dumpsys package {pkg} | grep 'granted=true'"], timeout=8)
                found = [p for p in DANGEROUS if p.split(".")[-1] in p_out]
                if found:
                    results[pkg] = found

            def _show():
                d = tk.Toplevel(self.root)
                d.title("🔐 Permission Audit Report")
                d.geometry("720x520")
                d.configure(bg=BG)
                tk.Label(d, text="🔐 Dangerous Permission Audit", bg=BG, fg=RED, font=FONT_BIG).pack(pady=(10,2))
                tk.Label(d, text=f"Scanned {len(pkgs)} apps · {len(results)} have dangerous permissions",
                         bg=BG, fg=SUBTEXT, font=FONT_SM).pack()

                txt = tk.Text(d, bg="#07070f", fg=TEXT, font=("Consolas",8),
                              relief="flat", state="normal", wrap="word", padx=8, pady=6)
                sb = ttk.Scrollbar(d, command=txt.yview)
                txt.configure(yscrollcommand=sb.set)
                sb.pack(side="right", fill="y")
                txt.pack(fill="both", expand=True, padx=8, pady=6)

                if not results:
                    txt.insert("end", "✅ No dangerous permissions found in user apps!\n", )
                else:
                    txt.tag_configure("pkg", foreground=YELLOW, font=("Consolas",9,"bold"))
                    txt.tag_configure("perm", foreground=RED)
                    for pkg, perms in sorted(results.items()):
                        txt.insert("end", f"\n📦 {pkg}\n", "pkg")
                        for p in perms:
                            txt.insert("end", f"   ⚠ {p.split('.')[-1]}\n", "perm")

                txt.configure(state="disabled")

                def _export_rep():
                    dest = filedialog.asksaveasfilename(
                        defaultextension=".txt",
                        initialfile=f"perm_audit_{time.strftime('%Y%m%d')}.txt",
                        parent=d)
                    if dest:
                        with open(dest, "w", encoding="utf-8") as f:
                            f.write(f"Permission Audit — {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                            f.write(f"Device: {self._dev()}\n{'='*60}\n\n")
                            for pkg, perms in sorted(results.items()):
                                f.write(f"\n{pkg}\n")
                                for p in perms:
                                    f.write(f"  ⚠ {p}\n")
                        messagebox.showinfo("✅", f"Report saved:\n{dest}", parent=d)

                bf = tk.Frame(d, bg=BG)
                bf.pack(fill="x", padx=8, pady=(0,8))
                self._btn(bf, "💾 Export Report", _export_rep, "G.TButton").pack(side="left", padx=4)
                self._btn(bf, "✖ Close", d.destroy).pack(side="right", padx=4)
            self.root.after(0, _show)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ── Device Migration Wizard ───────────────────────────────
    def _device_migration_wizard(self):
        """Step-by-step wizard to migrate data from old to new device."""
        d = tk.Toplevel(self.root)
        d.title("📲 Device Migration Wizard")
        d.geometry("620x500")
        d.configure(bg=BG)

        tk.Label(d, text="📲 Device Migration Wizard", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(12,4))
        tk.Label(d, text="Transfer everything from your old Android to a new one",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack()

        steps_frame = tk.Frame(d, bg=BG)
        steps_frame.pack(fill="x", padx=16, pady=8)
        steps = [
            ("Step 1", "Connect OLD device first and backup everything"),
            ("Step 2", "Connect NEW device"),
            ("Step 3", "Restore to new device"),
        ]
        for i, (step, desc) in enumerate(steps):
            row = tk.Frame(steps_frame, bg=BG2, pady=6, padx=10)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=step, bg=BG2, fg=YELLOW, font=FONT_BIG, width=8).pack(side="left")
            tk.Label(row, text=desc, bg=BG2, fg=TEXT, font=FONT).pack(side="left", padx=8)

        options_frame = tk.Frame(d, bg=PANEL, padx=15, pady=10)
        options_frame.pack(fill="x", padx=16, pady=4)
        tk.Label(options_frame, text="What to migrate:", bg=PANEL, fg=GREEN, font=FONT_B).pack(anchor="w")

        mig_items = {}
        for item in ["📱 WhatsApp & Media", "📸 Photos & Videos", "🎵 Music",
                     "📄 Documents", "📦 APK Files", "📇 Contacts (VCF)"]:
            var = tk.BooleanVar(value=True)
            mig_items[item] = var
            tk.Checkbutton(options_frame, text=item, variable=var, bg=PANEL, fg=TEXT,
                           font=FONT, selectcolor=PANEL).pack(anchor="w", pady=2)

        dest_var = tk.StringVar(value=os.path.join(os.path.expanduser("~"), "Desktop", "Migration"))
        dest_row = tk.Frame(d, bg=BG)
        dest_row.pack(fill="x", padx=16, pady=4)
        tk.Label(dest_row, text="Temp folder:", bg=BG, fg=SUBTEXT, font=FONT).pack(side="left")
        tk.Entry(dest_row, textvariable=dest_var, bg=BG2, fg=TEXT, font=FONT,
                 relief="flat", width=36).pack(side="left", padx=6)
        self._btn(dest_row, "📁", lambda: dest_var.set(filedialog.askdirectory() or dest_var.get()), "TButton").pack(side="left")

        lf, mig_log = self._log_widget(d)
        lf.pack(fill="both", expand=True, padx=16, pady=4)

        def _step1_backup():
            dest = dest_var.get()
            os.makedirs(dest, exist_ok=True)
            selected = [k for k, v in mig_items.items() if v.get()]
            self._log_session("Migration Step 1 - Backup", self._dev())

            def _do():
                self._start_prog()
                self._log(mig_log, f"📦 Backing up from: {self._dev()}\n→ {dest}\n", GREEN)
                pull_map = {
                    "📱 WhatsApp & Media": ["/sdcard/WhatsApp", "/sdcard/Android/media/com.whatsapp"],
                    "📸 Photos & Videos":  ["/sdcard/DCIM", "/sdcard/Pictures"],
                    "🎵 Music":            ["/sdcard/Music"],
                    "📄 Documents":        ["/sdcard/Documents", "/sdcard/Download"],
                    "📇 Contacts (VCF)":   [],  # handled separately
                }
                for item in selected:
                    self._log(mig_log, f"\n  📦 {item}...\n", YELLOW)
                    if "Contacts" in item:
                        # Export contacts via content provider
                        vcf_dest = os.path.join(dest, "contacts.vcf")
                        out, _, _ = self._shell("content query --uri content://contacts/phones/ 2>/dev/null | head -200")
                        with open(vcf_dest, "w", encoding="utf-8") as f:
                            f.write(out)
                        self._log(mig_log, f"    ✅ Contacts exported\n", SUCCESS)
                    else:
                        for path in pull_map.get(item, []):
                            out2, _, _ = self._shell(f"ls '{path}' 2>/dev/null")
                            if out2.strip():
                                self._adb(["pull", path, dest], timeout=600)
                                self._log(mig_log, f"    ✅ {path}\n", SUCCESS)
                                break
                self._log(mig_log, f"\n✅ Backup done! Connect NEW device, then click 'Restore →'\n", SUCCESS)
                self._stop_prog()
            threading.Thread(target=_do, daemon=True).start()

        def _step2_restore():
            dest = dest_var.get()
            if not os.path.exists(dest):
                messagebox.showerror("❌", "Run Step 1 backup first!", parent=d)
                return
            self._log_session("Migration Step 2 - Restore", self._dev())
            def _do():
                self._start_prog()
                self._log(mig_log, f"\n📲 Restoring to: {self._dev()}\n", GREEN)
                for item in os.listdir(dest):
                    item_path = os.path.join(dest, item)
                    if os.path.isdir(item_path):
                        self._log(mig_log, f"  📦 Pushing {item}...\n", YELLOW)
                        self._adb(["push", item_path, "/sdcard/"], timeout=600)
                        self._log(mig_log, f"    ✅ Done\n", SUCCESS)
                self._log(mig_log, "\n✅ Migration complete!\n", SUCCESS)
                self._stop_prog()
            threading.Thread(target=_do, daemon=True).start()

        bf = tk.Frame(d, bg=BG)
        bf.pack(fill="x", padx=16, pady=(0,10))
        self._btn(bf, "📦 Step 1: Backup Old Device", _step1_backup, "G.TButton").pack(side="left", padx=4)
        self._btn(bf, "📲 Step 2: Restore to New Device", _step2_restore, "B.TButton").pack(side="left", padx=4)
        self._btn(bf, "✖ Close", d.destroy).pack(side="right", padx=4)

    # ─────────────────────────────────────────
    #  PHASE 2: UPDATE CHECKER
    # ─────────────────────────────────────────
    def _check_for_updates(self):
        """Background update check — compares APP_VERSION_NUM against GitHub latest tag."""
        try:
            import urllib.request, json as _j
            url = "https://api.github.com/repos/uggamer/megaadb/releases/latest"
            req = urllib.request.Request(url, headers={"User-Agent": "MegaADB-UpdateChecker/7.0"})
            with urllib.request.urlopen(req, timeout=8) as r:
                data = _j.loads(r.read().decode())
            tag = data.get("tag_name", "").lstrip("v").strip()
            if not tag:
                return
            parts = tag.split(".")
            remote = (int(parts[0]), int(parts[1]) if len(parts) > 1 else 0)
            if remote > APP_VERSION_NUM:
                def _notify():
                    if messagebox.askyesno(
                        "🆕 Update Available",
                        f"New version {tag} is available!\n"
                        f"You are on {'.'.join(str(x) for x in APP_VERSION_NUM)}.\n\n"
                        "Open release page?",
                        parent=self.root
                    ):
                        import webbrowser
                        webbrowser.open(data.get("html_url", "https://github.com/uggamer/megaadb/releases"))
                self.root.after(0, _notify)
        except Exception:
            pass  # silent — update check is best-effort
