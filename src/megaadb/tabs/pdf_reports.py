"""PDF/HTML Reports tab — collect device data + generate HTML/TXT report.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import subprocess
import sys
import threading
import time
import tkinter as tk
import webbrowser
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, PANEL, GREEN, SUBTEXT, SUCCESS, TEXT,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class PdfReportsTabMixin(TabMixinBase):
    """Adds the '📄 PDF Reports' tab to MegaADB."""

    def _tab_pdf_reports(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📄 PDF Reports")

        tk.Label(frame, text="📄 PDF & HTML Report Generator",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(8,4))
        tk.Label(frame,
            text="Device health, security scan, performance — PDF/HTML report generate karo",
            bg=BG, fg=SUBTEXT, font=FONT).pack(pady=(0,6))

        types_frame = tk.Frame(frame, bg=PANEL, padx=15, pady=10)
        types_frame.pack(fill="x", padx=8, pady=4)
        tk.Label(types_frame, text="📋 Select Reports:",
                 bg=PANEL, fg=GREEN, font=FONT_B).pack(anchor="w")
        rg = tk.Frame(types_frame, bg=PANEL); rg.pack(fill="x", pady=4)
        self.rpt_items = {}
        rpt_list = [
            ("📱 Device Info",      "device",   True),
            ("🔋 Battery Health",   "battery",  True),
            ("💾 Storage Analysis", "storage",  True),
            ("🔍 Security Scan",    "security", True),
            ("📊 App Statistics",   "apps",     True),
            ("🌡 Temperature",      "temp",     True),
            ("🌐 Network Info",     "network",  False),
            ("📜 Error Log",        "errors",   False),
        ]
        for i, (label, key, default) in enumerate(rpt_list):
            var = tk.BooleanVar(value=default)
            self.rpt_items[key] = var
            r, c = i // 4, i % 4
            tk.Checkbutton(rg, text=label, variable=var,
                           bg=PANEL, fg=TEXT, font=FONT,
                           selectcolor=PANEL).grid(row=r, column=c, padx=12, pady=2, sticky="w")

        cfg_row = tk.Frame(frame, bg=BG3, pady=6); cfg_row.pack(fill="x", padx=8, pady=4)
        tk.Label(cfg_row, text="Format:", bg=BG3, fg=TEXT, font=FONT_B).pack(side="left", padx=6)
        self.rpt_fmt_var = tk.StringVar(value="HTML")
        for fmt in ["HTML", "TXT"]:
            tk.Radiobutton(cfg_row, text=fmt, variable=self.rpt_fmt_var, value=fmt,
                           bg=BG3, fg=TEXT, font=FONT, selectcolor=BG3).pack(side="left", padx=6)
        tk.Label(cfg_row, text="  Title:", bg=BG3, fg=TEXT, font=FONT).pack(side="left", padx=4)
        self.rpt_title_var = tk.StringVar(value="Device Health Report")
        tk.Entry(cfg_row, textvariable=self.rpt_title_var,
                 bg=PANEL, fg=TEXT, font=FONT, width=28,
                 relief="flat").pack(side="left", padx=4)

        btn_row = tk.Frame(frame, bg=BG3, pady=4); btn_row.pack(fill="x", padx=8)
        self._btn(btn_row, "📊 Collect Data",  self._rpt_collect,  "B.TButton").pack(side="left", padx=4)
        self._btn(btn_row, "📄 Generate Report", self._rpt_generate, "G.TButton").pack(side="left", padx=4)
        self._btn(btn_row, "🌐 Open Report",   self._rpt_open,     "TButton").pack(side="left", padx=4)
        self._btn(btn_row, "📤 Share",         self._rpt_share,    "TButton").pack(side="left", padx=4)

        self.rpt_prog_var = tk.StringVar(value="Ready")
        tk.Label(frame, textvariable=self.rpt_prog_var,
                 bg=BG, fg=GREEN, font=FONT_B).pack(pady=4)
        lf, self.rpt_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=8, pady=4)
        self.rpt_last_file = None

    def _rpt_collect(self):
        if not self._require_device(): return
        def _do():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.BATTERY_STATS"], timeout=8)
            self._start_prog()
            self.pdf_report_data = {}
            self._log(self.rpt_log, "📊 Collecting device data...\n", GREEN)
            self.root.after(0, lambda: self.rpt_prog_var.set("Collecting..."))

            if self.rpt_items.get("device", tk.BooleanVar()).get():
                info = {}
                for k, cmd in [("Model","getprop ro.product.model"),
                               ("Brand","getprop ro.product.brand"),
                               ("Android","getprop ro.build.version.release"),
                               ("SDK","getprop ro.build.version.sdk"),
                               ("Build","getprop ro.build.display.id"),
                               ("Serial","getprop ro.serialno")]:
                    out,_,_ = self._adb(["shell",cmd],timeout=8)
                    info[k] = out.strip()
                self.pdf_report_data["device"] = info
                self._log(self.rpt_log, "  ✅ Device info collected\n")

            if self.rpt_items.get("battery", tk.BooleanVar()).get():
                out,_,_ = self._adb(["shell","dumpsys battery"],timeout=10)
                batt = {}
                for line in out.splitlines():
                    if ":" in line:
                        k,_,v = line.partition(":"); batt[k.strip()] = v.strip()
                for p in ["/sys/class/power_supply/battery/charge_full",
                          "/sys/class/power_supply/bms/charge_full"]:
                    out2,_,rc = self._adb(["shell",f"cat {p} 2>/dev/null"],timeout=6)
                    if rc==0 and out2.strip().lstrip("-").isdigit():
                        batt["current_capacity"] = str(abs(int(out2.strip()))//1000)+" mAh"; break
                for p in ["/sys/class/power_supply/battery/charge_full_design",
                          "/sys/class/power_supply/bms/charge_full_design"]:
                    out3,_,rc = self._adb(["shell",f"cat {p} 2>/dev/null"],timeout=6)
                    if rc==0 and out3.strip().lstrip("-").isdigit():
                        batt["design_capacity"] = str(abs(int(out3.strip()))//1000)+" mAh"; break
                for p in ["/sys/class/power_supply/battery/cycle_count"]:
                    out4,_,rc = self._adb(["shell",f"cat {p} 2>/dev/null"],timeout=6)
                    if rc==0 and out4.strip().isdigit():
                        batt["cycle_count"] = out4.strip(); break
                self.pdf_report_data["battery"] = batt
                self._log(self.rpt_log, "  ✅ Battery data collected\n")

            if self.rpt_items.get("storage", tk.BooleanVar()).get():
                out,_,_ = self._adb(["shell","df -h"],timeout=10)
                self.pdf_report_data["storage"] = out
                self._log(self.rpt_log, "  ✅ Storage data collected\n")

            if self.rpt_items.get("apps", tk.BooleanVar()).get():
                out,_,_ = self._adb(["shell","pm list packages -3 2>/dev/null"],timeout=20)
                pkgs = [l.replace("package:","").strip() for l in out.splitlines() if l.strip()]
                self.pdf_report_data["apps"] = pkgs
                self._log(self.rpt_log, f"  ✅ {len(pkgs)} apps collected\n")

            if self.rpt_items.get("network", tk.BooleanVar()).get():
                out,_,_ = self._adb(["shell","getprop dhcp.wlan0.ipaddress"],timeout=6)
                self.pdf_report_data["network"] = {"ip": out.strip()}
                self._log(self.rpt_log, "  ✅ Network data collected\n")

            if self.rpt_items.get("errors", tk.BooleanVar()).get():
                self.pdf_report_data["errors"] = self.autofix_log[-20:] if self.autofix_log else []
                self._log(self.rpt_log, "  ✅ Error log collected\n")

            count = len(self.pdf_report_data)
            self.root.after(0, lambda: self.rpt_prog_var.set(f"✅ {count} sections collected"))
            self._log(self.rpt_log, f"\n✅ Data collection complete! ({count} sections)\n"
                      f"Click 'Generate Report' to create the report.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _rpt_generate(self):
        if not self.pdf_report_data:
            messagebox.showwarning("⚠️","Pehle 'Collect Data' run karo!"); return

        title = self.rpt_title_var.get()
        fmt   = self.rpt_fmt_var.get()
        ts    = time.strftime("%Y%m%d_%H%M%S")
        dest  = os.path.join(os.path.expanduser("~"), "Desktop",
                             f"megaadb_report_{ts}.{fmt.lower()}")

        def _do():
            self._start_prog()
            self._log(self.rpt_log, f"📄 Generating {fmt} report...\n", GREEN)

            if fmt == "HTML":
                self._rpt_write_html(dest, title)
            else:
                self._rpt_write_txt(dest, title)

            self.rpt_last_file = dest
            self.root.after(0, lambda: self.rpt_prog_var.set(f"✅ Report: {os.path.basename(dest)}"))
            self._log(self.rpt_log, f"✅ Report saved:\n{dest}\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _rpt_write_html(self, dest, title):
        d = self.pdf_report_data
        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        device_name = d.get("device",{}).get("Model","Unknown Device")

        sections = []
        if "device" in d:
            rows = "".join(f"<tr><td>{k}</td><td>{v}</td></tr>"
                          for k,v in d["device"].items())
            sections.append(f"<div class='section'><h2>📱 Device Information</h2>"
                           f"<table>{rows}</table></div>")
        if "battery" in d:
            b = d["battery"]
            level = b.get("level","?")
            try: lvl_int = int(level)
            except ValueError: lvl_int = 0
            bar_color = "#00ff88" if lvl_int>50 else "#ffaa00" if lvl_int>20 else "#ff4444"
            rows = "".join(f"<tr><td>{k}</td><td>{v}</td></tr>"
                          for k,v in b.items() if k not in ["level"])
            sections.append(f"<div class='section'><h2>🔋 Battery Health</h2>"
                           f"<div class='battery-bar'>"
                           f"<div style='width:{lvl_int}%;background:{bar_color};height:20px;border-radius:4px;'></div></div>"
                           f"<p style='color:{bar_color};font-size:24px;font-weight:bold'>{level}%</p>"
                           f"<table>{rows}</table></div>")
        if "storage" in d:
            sections.append(f"<div class='section'><h2>💾 Storage</h2>"
                           f"<pre>{d['storage']}</pre></div>")
        if "apps" in d:
            apps_html = "".join(f"<span class='app-badge'>{p}</span>"
                               for p in d["apps"][:50])
            sections.append(f"<div class='section'><h2>📦 Installed Apps ({len(d['apps'])})</h2>"
                           f"<div class='apps-grid'>{apps_html}</div></div>")
        if "errors" in d and d["errors"]:
            err_rows = "".join(
                f"<tr><td>{e.get('time','')}</td><td>{e.get('context','')}</td>"
                f"<td>{e.get('error','')[:60]}</td></tr>"
                for e in d["errors"])
            sections.append(f"<div class='section'><h2>🔧 Auto-Fix Log</h2>"
                           f"<table><tr><th>Time</th><th>Context</th><th>Error</th></tr>"
                           f"{err_rows}</table></div>")

        html = f"""<!DOCTYPE html>
<html><head><meta charset='utf-8'><title>{title}</title>
<style>
  * {{box-sizing:border-box; margin:0; padding:0}}
  body {{background:#0d0d1a; color:#e0e0f0; font-family:'Consolas',monospace; padding:30px}}
  .header {{background:linear-gradient(135deg,#1a0030,#0a0015); border-radius:12px; padding:30px; margin-bottom:24px; border:1px solid #aa00ff}}
  .header h1 {{color:#aa00ff; font-size:28px; margin-bottom:8px}}
  .header p {{color:#8855aa; font-size:14px}}
  .section {{background:#13131f; border-radius:10px; padding:20px; margin-bottom:16px; border:1px solid #2a2a3a}}
  .section h2 {{color:#00ff88; font-size:16px; margin-bottom:12px; border-bottom:1px solid #2a2a3a; padding-bottom:8px}}
  table {{width:100%; border-collapse:collapse}}
  td,th {{padding:8px 12px; border-bottom:1px solid #1a1a2e; text-align:left; font-size:13px}}
  th {{color:#00ff88; font-weight:bold}}
  td:first-child {{color:#8855aa; width:40%}}
  pre {{font-size:11px; color:#a0b4e0; line-height:1.5; overflow-x:auto}}
  .battery-bar {{background:#1a1a2e; border-radius:6px; height:20px; margin:8px 0; overflow:hidden}}
  .app-badge {{display:inline-block; background:#1a1a2e; border:1px solid #2a2a3a; color:#8855aa;
              padding:3px 8px; margin:3px; border-radius:4px; font-size:11px}}
  .apps-grid {{line-height:2}}
  .footer {{text-align:center; color:#555; font-size:11px; margin-top:24px}}
</style></head><body>
<div class='header'>
  <h1>⚡ {title}</h1>
  <p>📱 Device: {device_name} &nbsp;|&nbsp; 🕐 {ts} &nbsp;|&nbsp; ⚡ MegaADB V6 ULTRA — Powered by UGGAMER</p>
</div>
{"".join(sections)}
<div class='footer'>Generated by MegaADB Explorer V6 ULTIMATE | Powered by UGGAMER | {ts}</div>
</body></html>"""

        with open(dest, "w", encoding="utf-8") as f:
            f.write(html)

    def _rpt_write_txt(self, dest, title):
        d = self.pdf_report_data
        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        lines = [
            f"{'='*60}",
            f"  {title}",
            f"  Generated: {ts}",
            "  MegaADB V6 ULTRA | Powered by UGGAMER",
            f"{'='*60}",
        ]
        if "device" in d:
            lines += ["\n[DEVICE INFO]"]
            for k,v in d["device"].items():
                lines.append(f"  {k:<18}: {v}")
        if "battery" in d:
            lines += ["\n[BATTERY]"]
            for k,v in d["battery"].items():
                lines.append(f"  {k:<18}: {v}")
        if "storage" in d:
            lines += ["\n[STORAGE]", d["storage"]]
        if "apps" in d:
            lines += [f"\n[APPS — {len(d['apps'])} installed]"]
            for pkg in d["apps"][:30]:
                lines.append(f"  {pkg}")
        with open(dest, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

    def _rpt_open(self):
        if self.rpt_last_file and os.path.exists(self.rpt_last_file):
            if self.rpt_last_file.endswith(".html"):
                webbrowser.open(f"file:///{self.rpt_last_file.replace(os.sep, '/')}")
            elif sys.platform == "win32":
                os.startfile(self.rpt_last_file)
            else:
                subprocess.run(["xdg-open", self.rpt_last_file], check=False)
        else:
            messagebox.showwarning("⚠️", "Pehle report generate karo!")

    def _rpt_share(self):
        if not self.rpt_last_file:
            messagebox.showwarning("⚠️","Pehle report generate karo!"); return
        dest_dir = os.path.dirname(self.rpt_last_file)
        if sys.platform == "win32":
            os.startfile(dest_dir)
        else:
            subprocess.run(["xdg-open", dest_dir], check=False)
        messagebox.showinfo("📤 Share",
            f"Report folder open kiya:\n{dest_dir}\n\nFile: {os.path.basename(self.rpt_last_file)}")
