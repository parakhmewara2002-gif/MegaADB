"""Pytest configuration for MegaADB.

Ensures `src/` is on sys.path so `import megaadb` works in tests, and
provides shared fixtures.
"""

from __future__ import annotations

import os
import sys

# Add src/ to sys.path so `from megaadb...` works
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(REPO_ROOT, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)
