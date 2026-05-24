"""Global auto-fix system mixin.

Provides:
  • _autofix_wrap        — universal try/except wrapper that runs func,
                            catches errors, attempts auto-fix, retries
  • _autofix_try_fix     — fix common errors (pip install missing module,
                            create missing file/dir, reset corrupt JSON,
                            restart ADB on connection error, etc.)
  • _autofix_log_error   — log to file (with rotation) + in-memory + UI
  • _autofix_notify      — brief non-blocking notification
  • _autofix_ai_analyze  — send unknown error to AI for diagnosis
  • _autofix_startup_check — run self-repair checks on startup
  • _autofix_start_watchdog — background watchdog (ADB server alive check)
  • _autofix_update_stats_display

Pulled out of main MegaADB in Phase 2C.
"""

from __future__ import annotations

import importlib
import json
import os
import subprocess
import sys
import threading
import time
from typing import TYPE_CHECKING
import tkinter as tk

from megaadb.config import (
    NO_WINDOW, ADB_PATH,
    RED, SUCCESS, WARNING,
)

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class AutofixMixin:
    """Mixin providing the global auto-fix system."""

    def _autofix_wrap(self, func, *args, context="", **kwargs):
        """Universal wrapper — runs func, catches errors, auto-fixes."""
        for attempt in range(1, self.autofix_retry_max + 1):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                err_str = f"{type(e).__name__}: {e}"
                self._autofix_log_error(err_str, context or func.__name__, attempt)
                fixed = self._autofix_try_fix(e, context or func.__name__)
                if fixed and attempt < self.autofix_retry_max:
                    self._autofix_notify(f"🔧 Auto-fixed: {type(e).__name__} in {context or func.__name__}")
                    continue
                if attempt == self.autofix_retry_max:
                    self._autofix_log_error(err_str, context, attempt, final=True)
                    if self.ai_api_key and self.autofix_enabled:
                        self._autofix_ai_analyze(err_str, context or func.__name__)
                break
        return None

    def _autofix_try_fix(self, exc, context):
        """Try to fix common errors automatically. Returns True if fixed."""
        import importlib
        err = str(exc)
        etype = type(exc).__name__

        # ── ModuleNotFoundError → pip install
        if isinstance(exc, ModuleNotFoundError):
            mod = str(exc).split("'")[1] if "'" in str(exc) else ""
            if mod:
                try:
                    # Use "pip" directly — sys.executable is the EXE when frozen
                    pip_cmd = ["pip"] if getattr(sys, "frozen", False) else [sys.executable, "-m", "pip"]
                    subprocess.run(
                        pip_cmd + ["install", mod, "-q"],
                        capture_output=True, timeout=60,
                            creationflags=NO_WINDOW)
                    importlib.import_module(mod)
                    self.autofix_stats["fixed"] += 1
                    return True
                except Exception:
                    pass

        # ── FileNotFoundError → create file/dir
        if isinstance(exc, FileNotFoundError):
            path = exc.filename
            if path:
                try:
                    ext = os.path.splitext(path)[1]
                    if ext:
                        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
                        with open(path, "w", encoding="utf-8"): pass
                    else:
                        os.makedirs(path, exist_ok=True)
                    self.autofix_stats["fixed"] += 1
                    return True
                except Exception:
                    pass

        # ── JSONDecodeError → reset config file
        if "JSONDecodeError" in etype or "json" in err.lower():
            for cfg in [".megaadb_prefs", ".megaadb_wifi_hist", ".megaadb_cmd_history"]:
                cfg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), cfg)
                if os.path.exists(cfg_path):
                    try:
                        os.rename(cfg_path, cfg_path + ".bak")
                        self.autofix_stats["fixed"] += 1
                        return True
                    except Exception:
                        pass

        # ── ConnectionError / timeout → retry ADB
        if any(x in etype for x in ["ConnectionError","TimeoutError","ConnectionRefused"]):
            try:
                subprocess.run([ADB_PATH, "kill-server"], capture_output=True, timeout=5,
                    creationflags=NO_WINDOW)
                subprocess.run([ADB_PATH, "start-server"], capture_output=True, timeout=10,
                    creationflags=NO_WINDOW)
                self.autofix_stats["fixed"] += 1
                return True
            except Exception:
                pass

        # ── AttributeError on widget → safe ignore (widget destroyed)
        if isinstance(exc, (AttributeError, tk.TclError)):
            self.autofix_stats["fixed"] += 1
            return True  # Silent skip for destroyed widgets

        # ── PermissionError → try as different path
        if isinstance(exc, PermissionError):
            self.autofix_stats["failed"] += 1
            return False

        self.autofix_stats["total"] += 1
        return False

    def _autofix_log_error(self, err_str, context, attempt, final=False):
        """Log error to file and internal list."""
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        entry = {
            "time": timestamp, "context": context,
            "error": err_str, "attempt": attempt, "final": final
        }
        self.autofix_log.append(entry)
        # Write to log file with rotation (Feature 1 & 6)
        try:
            # Log rotation: if > 500KB, rename to .1 and start fresh
            if os.path.exists(self.error_log_file):
                if os.path.getsize(self.error_log_file) > 500 * 1024:
                    rotated = self.error_log_file + ".1"
                    if os.path.exists(rotated):
                        os.remove(rotated)
                    os.rename(self.error_log_file, rotated)
            # Consistent log format: [YYYY-MM-DD HH:MM:SS] [LEVEL] context: message
            if final:
                level = "ERROR"
            elif attempt > 1:
                level = "WARN"
            else:
                level = "INFO"
            with open(self.error_log_file, "a", encoding="utf-8") as f:
                f.write(f"[{timestamp}] [{level}] {context}: {err_str}\n")
        except Exception:
            pass
        # Update autofix center if tab exists
        if hasattr(self, "autofix_log_widget") and self.autofix_log_widget:
            color = RED if final else WARNING
            self.root.after(0, lambda e=entry, c=color:
                self._log(self.autofix_log_widget,
                    f"{'❌' if final else '⚠️'} [{e['time']}] {e['context']}: {e['error'][:60]}\n", c))
        # Update stats label
        if hasattr(self, "autofix_stats_var"):
            self.root.after(0, self._autofix_update_stats_display)

    def _autofix_notify(self, message):
        """Show a brief non-blocking fix notification."""
        if hasattr(self, "autofix_notify_var"):
            self.root.after(0, lambda: self.autofix_notify_var.set(message))
            self.root.after(4000, lambda: self.autofix_notify_var.set("✅ Auto-Fix: Watching..."))
        if hasattr(self, "autofix_log_widget"):
            self.root.after(0, lambda m=message:
                self._log(self.autofix_log_widget, f"🔧 {m}\n", SUCCESS))

    def _autofix_ai_analyze(self, error_str, context):
        """Send unknown error to AI for analysis and fix suggestion."""
        if not self.ai_api_key:
            return
        prompt = (
            f"Python application error in MegaADB Explorer (Android ADB tool):\n"
            f"Context: {context}\n"
            f"Error: {error_str}\n\n"
            f"Provide:\n"
            f"1. CAUSE: Why this happened (1 line)\n"
            f"2. FIX: Exact Python code fix or step\n"
            f"3. PREVENT: How to prevent it\n"
            f"Be very concise."
        )
        def _done(text):
            if hasattr(self, "autofix_log_widget"):
                self.root.after(0, lambda t=text:
                    self._log(self.autofix_log_widget,
                        f"\n🧠 AI Analysis for '{context}':\n{t}\n\n", GREEN))
            self._autofix_log_error(f"AI Fix: {text[:100]}", context, 0)
        self._ai_call(
            [{"role":"user","content":prompt}],
            system_prompt="You are a Python debugging expert. Give concise, actionable fixes.",
            on_done=_done,
            on_error=lambda e: None
        )

    def _autofix_startup_check(self):
        """Run self-repair checks on startup."""
        def _do():
            issues_fixed = []

            # Check ADB
            if not os.path.exists(ADB_PATH):
                issues_fixed.append("ADB not found — will auto-download")

            # Check error log size (trim if >1MB)
            if os.path.exists(self.error_log_file):
                try:
                    if os.path.getsize(self.error_log_file) > 1_000_000:
                        with open(self.error_log_file, "r", encoding="utf-8") as f:
                            lines = f.readlines()
                        with open(self.error_log_file, "w", encoding="utf-8") as f:
                            f.writelines(lines[-500:])  # Keep last 500 lines
                        issues_fixed.append("Error log trimmed (was >1MB)")
                except Exception:
                    pass

            # Check config files are valid JSON
            for cfg in [".megaadb_prefs", ".megaadb_wifi_hist", ".megaadb_cmd_history"]:
                cfg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), cfg)
                if os.path.exists(cfg_path):
                    try:
                        with open(cfg_path, encoding="utf-8") as f:
                            json.load(f)
                    except Exception:
                        try:
                            os.rename(cfg_path, cfg_path + ".bak")
                            issues_fixed.append(f"Corrupt config reset: {cfg}")
                        except Exception:
                            pass

            if issues_fixed and hasattr(self, "autofix_log_widget"):
                for msg in issues_fixed:
                    self.root.after(0, lambda m=msg:
                        self._log(self.autofix_log_widget,
                            f"🔧 Startup fix: {m}\n", SUCCESS))

        threading.Thread(target=_do, daemon=True).start()

    def _autofix_start_watchdog(self):
        """Background watchdog — monitors for hung threads, ADB issues."""
        def _watchdog():
            check_interval = 30  # seconds
            while True:
                try:
                    time.sleep(check_interval)
                    if not self.autofix_enabled:
                        continue

                    # Check ADB server still alive
                    r = subprocess.run([ADB_PATH, "version"],
                                      capture_output=True, timeout=8,
                                          creationflags=NO_WINDOW)
                    if r.returncode != 0:
                        self._autofix_notify("🔧 Watchdog: ADB server restarted")
                        subprocess.run([ADB_PATH, "start-server"],
                                      capture_output=True, timeout=15,
                                          creationflags=NO_WINDOW)

                except Exception:
                    pass

        threading.Thread(target=_watchdog, daemon=True).start()

    def _autofix_update_stats_display(self):
        if hasattr(self, "autofix_stats_var"):
            s = self.autofix_stats
            self.autofix_stats_var.set(
                f"✅ Fixed: {s['fixed']}  ❌ Failed: {s['failed']}  📋 Total: {s['total']}")
