"""
Tests for theme utility module.

Tests the pastel color theme, symbols, and formatting functions.
"""

import pytest


class TestPastelColors:
    """Tests for PASTEL_COLORS dictionary."""

    def test_colors_defined(self):
        """All expected colors should be defined."""
        from optimize_browsers.utils.theme import PASTEL_COLORS

        expected_colors = [
            "primary",
            "secondary",
            "accent",
            "success",
            "warning",
            "error",
            "info",
            "browser",
            "value",
            "key",
            "heading",
            "muted",
            "subtle",
            "running",
            "stopped",
            "policies",
            "new",
            "changed",
            "unchanged",
            "skipped",
        ]

        for color in expected_colors:
            assert color in PASTEL_COLORS, f"Missing color: {color}"

    def test_colors_are_valid_hex(self):
        """All colors should be valid hex codes."""
        from optimize_browsers.utils.theme import PASTEL_COLORS

        for name, color in PASTEL_COLORS.items():
            assert color.startswith("#"), f"Color {name} should start with #"
            assert len(color) == 7, f"Color {name} should be 7 chars (#RRGGBB)"


class TestPastelTheme:
    """Tests for PASTEL_THEME Rich theme."""

    def test_theme_is_theme_instance(self):
        """PASTEL_THEME should be a Rich Theme instance."""
        from rich.theme import Theme

        from optimize_browsers.utils.theme import PASTEL_THEME

        assert isinstance(PASTEL_THEME, Theme)

    def test_theme_has_styles(self):
        """Theme should have defined styles."""
        from optimize_browsers.utils.theme import PASTEL_THEME

        # Check that theme has styles (styles is a property)
        assert PASTEL_THEME.styles is not None


class TestSoftSymbols:
    """Tests for SOFT_SYMBOLS dictionary."""

    def test_symbols_defined(self):
        """All expected symbols should be defined."""
        from optimize_browsers.utils.theme import SOFT_SYMBOLS

        expected_symbols = [
            "check",
            "cross",
            "bullet",
            "arrow_right",
            "dot_filled",
            "dot_empty",
            "info",
            "plus",
            "minus",
            "tilde",
            "equals",
        ]

        for symbol in expected_symbols:
            assert symbol in SOFT_SYMBOLS, f"Missing symbol: {symbol}"

    def test_symbols_are_strings(self):
        """All symbols should be non-empty strings."""
        from optimize_browsers.utils.theme import SOFT_SYMBOLS

        for name, symbol in SOFT_SYMBOLS.items():
            assert isinstance(symbol, str), f"Symbol {name} should be string"
            assert len(symbol) > 0, f"Symbol {name} should not be empty"


class TestGetStatusIndicator:
    """Tests for get_status_indicator function."""

    def test_active_returns_filled_dot(self):
        """Active status should return filled dot."""
        from optimize_browsers.utils.theme import SOFT_SYMBOLS, get_status_indicator

        result = get_status_indicator(True)
        assert result == SOFT_SYMBOLS["dot_filled"]

    def test_inactive_returns_empty_dot(self):
        """Inactive status should return empty dot."""
        from optimize_browsers.utils.theme import SOFT_SYMBOLS, get_status_indicator

        result = get_status_indicator(False)
        assert result == SOFT_SYMBOLS["dot_empty"]


class TestFormatSuccess:
    """Tests for format_success function."""

    def test_returns_string(self):
        """Should return a formatted string."""
        from optimize_browsers.utils.theme import format_success

        result = format_success("Test message")
        assert isinstance(result, str)

    def test_contains_message(self):
        """Result should contain the input message."""
        from optimize_browsers.utils.theme import format_success

        result = format_success("Test message")
        assert "Test message" in result

    def test_contains_success_style(self):
        """Result should contain success style markers."""
        from optimize_browsers.utils.theme import format_success

        result = format_success("Test")
        assert "[success]" in result or "success" in result.lower()


class TestFormatError:
    """Tests for format_error function."""

    def test_returns_string(self):
        """Should return a formatted string."""
        from optimize_browsers.utils.theme import format_error

        result = format_error("Error message")
        assert isinstance(result, str)

    def test_contains_message(self):
        """Result should contain the input message."""
        from optimize_browsers.utils.theme import format_error

        result = format_error("Error message")
        assert "Error message" in result

    def test_contains_error_style(self):
        """Result should contain error style markers."""
        from optimize_browsers.utils.theme import format_error

        result = format_error("Test")
        assert "[error]" in result or "error" in result.lower()


class TestFormatWarning:
    """Tests for format_warning function."""

    def test_returns_string(self):
        """Should return a formatted string."""
        from optimize_browsers.utils.theme import format_warning

        result = format_warning("Warning message")
        assert isinstance(result, str)

    def test_contains_message(self):
        """Result should contain the input message."""
        from optimize_browsers.utils.theme import format_warning

        result = format_warning("Warning message")
        assert "Warning message" in result

    def test_contains_warning_style(self):
        """Result should contain warning style markers."""
        from optimize_browsers.utils.theme import format_warning

        result = format_warning("Test")
        assert "[warning]" in result or "warning" in result.lower()


class TestFormatInfo:
    """Tests for format_info function."""

    def test_returns_string(self):
        """Should return a formatted string."""
        from optimize_browsers.utils.theme import format_info

        result = format_info("Info message")
        assert isinstance(result, str)

    def test_contains_message(self):
        """Result should contain the input message."""
        from optimize_browsers.utils.theme import format_info

        result = format_info("Info message")
        assert "Info message" in result

    def test_contains_info_style(self):
        """Result should contain info style markers."""
        from optimize_browsers.utils.theme import format_info

        result = format_info("Test")
        assert "[info]" in result or "info" in result.lower()
