"""Tests for megaadb.ui.widgets pure-logic helpers."""

from __future__ import annotations

import pytest

# UiWidgetsMixin imports tkinter at module top — skip whole file if missing
pytest.importorskip("tkinter")

from megaadb.ui.widgets import UiWidgetsMixin  # noqa: E402


class TestSqStaticMethod:
    """UiWidgetsMixin._sq escapes paths for single-quoted shell strings."""

    def test_no_quote_unchanged(self):
        assert UiWidgetsMixin._sq("/sdcard/Download") == "/sdcard/Download"

    def test_single_quote_escaped(self):
        # ' → '\''  (standard sh-quoting for embedding ' in '...')
        assert UiWidgetsMixin._sq("it's") == "it'\\''s"

    def test_multiple_quotes(self):
        assert UiWidgetsMixin._sq("a'b'c") == "a'\\''b'\\''c"

    def test_empty_string(self):
        assert UiWidgetsMixin._sq("") == ""

    def test_spaces_unchanged(self):
        assert UiWidgetsMixin._sq("hello world") == "hello world"

    def test_special_chars_pass_through(self):
        # Backslashes / dollars / quotes-other-than-single all pass through
        # untouched because they're safe inside single-quoted shell strings.
        assert UiWidgetsMixin._sq("$VAR\\path\"x\"") == "$VAR\\path\"x\""
