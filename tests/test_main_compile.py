"""Verify MegaADB_V7_ULTRA_PRO.py compiles cleanly (no syntax errors)."""

from __future__ import annotations

import os
import py_compile

import pytest


REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN_SCRIPT = os.path.join(REPO_ROOT, "MegaADB_V7_ULTRA_PRO.py")


def test_main_script_present():
    assert os.path.exists(MAIN_SCRIPT), \
        f"MegaADB_V7_ULTRA_PRO.py not found at {MAIN_SCRIPT}"


def test_main_script_compiles():
    """py_compile catches syntax errors without executing."""
    try:
        py_compile.compile(MAIN_SCRIPT, doraise=True)
    except py_compile.PyCompileError as e:
        pytest.fail(f"MegaADB_V7_ULTRA_PRO.py failed to compile:\n{e}")
