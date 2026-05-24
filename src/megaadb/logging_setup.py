"""Centralized logging configuration for MegaADB.

Rotating file handler in OS-standard log directory:
  • Windows: %LOCALAPPDATA%\\MegaADB\\logs\\megaadb.log
  • macOS:   ~/Library/Logs/MegaADB/megaadb.log
  • Linux:   ~/.megaadb/logs/megaadb.log

Rotation: 5 MB per file, 5 backups (megaadb.log.1 ... .5)

Usage:
    from megaadb.logging_setup import setup_logging, log
    setup_logging()
    log.info("App starting")
"""

from __future__ import annotations

import logging
import logging.handlers
import os
import sys


def get_log_dir() -> str:
    """Return cross-platform log directory path (may not exist yet)."""
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
        return os.path.join(base, "MegaADB", "logs")
    elif sys.platform == "darwin":
        return os.path.expanduser("~/Library/Logs/MegaADB")
    else:
        return os.path.expanduser("~/.megaadb/logs")


# Backwards-compat alias (private name used in legacy entry point)
_get_log_dir = get_log_dir


def setup_logging(level: int = logging.INFO) -> logging.Logger:
    """Initialize root logger with rotating file + console handlers.

    Idempotent — safe to call multiple times.

    Returns:
        Logger named 'megaadb' for app code to use.
    """
    log_dir = get_log_dir()
    try:
        os.makedirs(log_dir, exist_ok=True)
    except Exception:
        log_dir = None

    root = logging.getLogger()
    if getattr(root, "_megaadb_configured", False):
        return logging.getLogger("megaadb")
    root.setLevel(level)
    fmt = logging.Formatter(
        "%(asctime)s [%(levelname).1s] %(name)s:%(lineno)d  %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    if log_dir:
        try:
            fh = logging.handlers.RotatingFileHandler(
                os.path.join(log_dir, "megaadb.log"),
                maxBytes=5 * 1024 * 1024,
                backupCount=5,
                encoding="utf-8",
            )
            fh.setFormatter(fmt)
            fh.setLevel(logging.DEBUG)
            root.addHandler(fh)
        except Exception:
            pass

    # Console handler only when run from terminal (not from PyInstaller .exe)
    if not getattr(sys, "frozen", False) and sys.stdout and sys.stdout.isatty():
        ch = logging.StreamHandler()
        ch.setFormatter(fmt)
        ch.setLevel(level)
        root.addHandler(ch)

    root._megaadb_configured = True  # type: ignore[attr-defined]
    _log = logging.getLogger("megaadb")
    _log.info("════════ MegaADB starting ════════ pid=%d  platform=%s",
              os.getpid(), sys.platform)
    return _log


# Module-level logger — usable before setup_logging() is called, just no
# output will be emitted until setup runs.
log = logging.getLogger("megaadb")
