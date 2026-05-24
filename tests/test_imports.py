"""Smoke tests: verify every module in the megaadb package imports cleanly.

This catches syntax errors, broken `from megaadb...` imports, and any
top-level statement that fails on a clean Python install.
"""

from __future__ import annotations

import importlib
import pkgutil

import pytest

import megaadb

# Most mixins import tkinter at module level — skip those when tkinter is
# unavailable (some headless Linux CI images miss python3-tk).
_HAS_TK = True
try:
    import tkinter  # noqa: F401
except ImportError:
    _HAS_TK = False


def _walk(pkg):
    """Yield every importable submodule name under a package."""
    for info in pkgutil.walk_packages(pkg.__path__, prefix=pkg.__name__ + "."):
        yield info.name


_TK_FREE_MODULES = {
    "megaadb",
    "megaadb.config",
    "megaadb.logging_setup",
    "megaadb.deps",
    "megaadb.core",
    "megaadb.core.usb_db",
}


@pytest.mark.parametrize("modname", sorted(_walk(megaadb)))
def test_module_imports(modname):
    """Every src/megaadb/**/*.py must import without errors (tk-deps skipped if no tkinter)."""
    if not _HAS_TK and modname not in _TK_FREE_MODULES:
        pytest.skip(f"{modname} imports tkinter (not installed in this env)")
    importlib.import_module(modname)


def test_megaadb_version_exposed():
    assert hasattr(megaadb, "__version__") or hasattr(megaadb, "APP_VERSION"), \
        "megaadb package should expose a version"


def test_core_modules_present():
    """Foundation modules from Phase 2A are all present."""
    import megaadb.config  # noqa: F401
    import megaadb.logging_setup  # noqa: F401
    import megaadb.deps  # noqa: F401
    import megaadb.core.usb_db  # noqa: F401


def test_phase2c_mixins_present():
    """Phase 2C shared-helper mixin modules are all present."""
    if not _HAS_TK:
        pytest.skip("tkinter not installed in this env")
    from megaadb.ui.widgets import UiWidgetsMixin  # noqa: F401
    from megaadb.ui.adb_core import AdbCoreMixin  # noqa: F401
    from megaadb.ui.theme import ThemeMixin  # noqa: F401
    from megaadb.ui.tools import UtilToolsMixin  # noqa: F401
    from megaadb.ai.core import AiCoreMixin  # noqa: F401
    from megaadb.autofix import AutofixMixin  # noqa: F401
    from megaadb.state import StateMixin  # noqa: F401
