"""Verify every Phase 2B tab mixin file exposes the expected class.

We don't instantiate the mixins (they need a live MegaADB host), but we
do verify the class is importable, inherits from TabMixinBase, and
exposes the expected `_tab_<name>` method.
"""

from __future__ import annotations

import importlib
import pkgutil

import pytest

# Tab mixins import tkinter at top — skip the whole file if missing
pytest.importorskip("tkinter")

import megaadb.tabs  # noqa: E402


def _tab_modules():
    """Yield (modname, expected_class_name) for every tab mixin file."""
    skip = {"_base", "__init__"}
    for info in pkgutil.iter_modules(megaadb.tabs.__path__):
        if info.name in skip:
            continue
        # Convert snake_case → PascalCase + 'TabMixin'
        cls_name = "".join(p.capitalize() for p in info.name.split("_")) + "TabMixin"
        yield info.name, cls_name


TAB_MODULES = list(_tab_modules())


def test_tabs_package_has_91_files():
    """Phase 2B extracted 91 tab mixin files (one per registered notebook tab)."""
    assert len(TAB_MODULES) == 91, \
        f"Expected 91 tab mixin files, got {len(TAB_MODULES)}: {[n for n,_ in TAB_MODULES]}"


@pytest.mark.parametrize("modname,cls_name", TAB_MODULES)
def test_tab_module_class_present(modname, cls_name):
    """Each tabs/<name>.py should expose <Name>TabMixin."""
    mod = importlib.import_module(f"megaadb.tabs.{modname}")
    assert hasattr(mod, cls_name), \
        f"megaadb.tabs.{modname} should export class {cls_name}"


@pytest.mark.parametrize("modname,cls_name", TAB_MODULES)
def test_tab_class_inherits_base(modname, cls_name):
    from megaadb.tabs._base import TabMixinBase
    mod = importlib.import_module(f"megaadb.tabs.{modname}")
    cls = getattr(mod, cls_name)
    assert issubclass(cls, TabMixinBase), \
        f"{cls_name} should inherit from TabMixinBase"


@pytest.mark.parametrize("modname,cls_name", TAB_MODULES)
def test_tab_class_has_tab_method(modname, cls_name):
    """Each tab mixin should expose at least one `_tab_<name>` method."""
    mod = importlib.import_module(f"megaadb.tabs.{modname}")
    cls = getattr(mod, cls_name)
    # Look for any _tab_X method on the mixin (not inherited from base).
    tab_methods = [name for name in cls.__dict__ if name.startswith("_tab_")]
    assert tab_methods, \
        f"{cls_name} should define at least one _tab_<name> method (got {list(cls.__dict__.keys())[:10]})"
