"""Auto-install missing optional Python dependencies on startup.

Runs `pip install` in subprocess for any package not importable. Designed
to be PyInstaller-safe (won't re-invoke the bundled .exe as 'python -m pip').

Heavy / system-dep packages (whisper, pyaudio, edlclient) are NOT
auto-installed here — those go through the user-triggered '🚀 Auto Setup'
tab in the GUI.
"""

from __future__ import annotations

import os
import subprocess
import sys

# Packages that get silently installed on app launch.
# Keep this minimal — only what's required by always-loaded tabs.
OPTIONAL_DEPS: dict[str, str] = {
    # Core
    "requests":     "requests",
    "PIL":          "Pillow",
    "psutil":       "psutil",
    "qrcode":       "qrcode[pil]",
    # Security / backup
    "cryptography": "cryptography",
    # Reports
    "reportlab":    "reportlab",
    # AI Pro (optional)
    "pyttsx3":      "pyttsx3",
    # NOTE: pyaudio + whisper NOT auto-installed (large + need system deps)
    # NOTE: edlclient + payload-dumper auto-installed on first need (heavy)
}


def auto_install_deps() -> None:
    """Auto-install any missing OPTIONAL_DEPS packages on startup.

    Silent — failures don't crash the app, just leave the import to fail
    naturally when the user opens a tab that needs the missing dep.
    """
    missing = []
    for module, pkg in OPTIONAL_DEPS.items():
        try:
            __import__(module)
        except ImportError:
            missing.append(pkg)

    if not missing:
        return

    # When frozen as a PyInstaller EXE, sys.executable points to the EXE
    # itself — using it with "-m pip" would re-launch the EXE, not pip.
    # Detect the real python.exe next to the EXE or fall back to "pip".
    frozen = getattr(sys, "frozen", False)
    if frozen:
        exe_dir = os.path.dirname(sys.executable)
        py_cmd = None
        for candidate in (
            os.path.join(exe_dir, "python.exe"),
            os.path.join(exe_dir, "python3.exe"),
            "python", "python3",
        ):
            try:
                r = subprocess.run([candidate, "--version"],
                                   capture_output=True, timeout=5)
                if r.returncode == 0:
                    py_cmd = [candidate, "-m", "pip"]
                    break
            except Exception:
                continue
        if py_cmd is None:
            py_cmd = ["pip"]  # last resort: system pip on PATH
    else:
        py_cmd = [sys.executable, "-m", "pip"]

    try:
        for pkg in missing:
            subprocess.run(py_cmd + ["install", pkg, "-q", "--timeout", "30"],
                           capture_output=True, timeout=60)
    except Exception:
        pass


# Backwards-compat alias (private name used in legacy entry point)
_auto_install_deps = auto_install_deps
