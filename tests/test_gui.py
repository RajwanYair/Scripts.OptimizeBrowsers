"""
Tests for the GUI modules.

Tests desktop (Tkinter) and web (FastAPI) GUI components.
"""

from __future__ import annotations

from unittest.mock import MagicMock, Mock, patch

import pytest

# --- Desktop GUI Tests ---


class TestDesktopGUI:
    """Tests for the desktop GUI module."""

    def test_colors_defined(self):
        """Test that pastel colors are defined."""
        from optimize_browsers.gui.desktop import COLORS

        assert "primary" in COLORS
        assert "success" in COLORS
        assert "warning" in COLORS
        assert "error" in COLORS
        assert COLORS["primary"] == "#7EB8DA"
        assert COLORS["success"] == "#9CD8AC"

    def test_run_desktop_gui_function_exists(self):
        """Test that run_desktop_gui function exists."""
        from optimize_browsers.gui.desktop import run_desktop_gui

        assert callable(run_desktop_gui)

    @patch("optimize_browsers.gui.desktop.tk.Tk")
    def test_gui_app_initialization(self, mock_tk):
        """Test GUI app can be initialized."""
        mock_root = MagicMock()
        mock_tk.return_value = mock_root

        # Mock tk.StringVar and tk.BooleanVar to avoid Tk initialization issues
        with patch(
            "optimize_browsers.gui.desktop.tk.StringVar"
        ) as mock_stringvar, patch(
            "optimize_browsers.gui.desktop.tk.BooleanVar"
        ) as mock_boolvar, patch(
            "optimize_browsers.gui.desktop.ttk.Style"
        ) as mock_style, patch(
            "optimize_browsers.gui.desktop.ttk.Frame"
        ) as mock_frame:

            mock_stringvar.return_value = MagicMock()
            mock_boolvar.return_value = MagicMock()

            from optimize_browsers.gui.desktop import OptimizeBrowsersGUI

            # Should not raise
            app = OptimizeBrowsersGUI()

            # Check basic setup
            mock_root.title.assert_called_once_with("Optimize-Browsers")


# --- Web GUI Tests ---


class TestWebGUI:
    """Tests for the web GUI module."""

    def test_fastapi_availability_check(self):
        """Test FASTAPI_AVAILABLE flag exists."""
        from optimize_browsers.gui import web

        assert hasattr(web, "FASTAPI_AVAILABLE")

    def test_html_template_defined(self):
        """Test that HTML template is defined."""
        from optimize_browsers.gui.web import HTML_TEMPLATE

        assert "<!DOCTYPE html>" in HTML_TEMPLATE
        assert "Optimize-Browsers" in HTML_TEMPLATE
        assert "bootstrap" in HTML_TEMPLATE.lower()

    def test_run_web_gui_function_exists(self):
        """Test that run_web_gui function exists."""
        from optimize_browsers.gui.web import run_web_gui

        assert callable(run_web_gui)

    def test_pydantic_models_defined(self):
        """Test that Pydantic models are defined."""
        from optimize_browsers.gui.web import (
            OptimizeRequest,
            OptimizeResponse,
            ProfileInfo,
            ResetRequest,
            StatusResponse,
        )

        # Test OptimizeRequest defaults
        req = OptimizeRequest()
        assert req.profile == "highest_performance"
        assert req.dry_run is False
        assert req.browsers is None

        # Test ResetRequest
        reset = ResetRequest()
        assert reset.browsers is None

    @pytest.mark.skipif(
        not pytest.importorskip("fastapi", reason="FastAPI not installed"),
        reason="FastAPI not installed",
    )
    def test_create_app_returns_fastapi(self):
        """Test that create_app returns a FastAPI instance."""
        from optimize_browsers.gui.web import FASTAPI_AVAILABLE, create_app

        if not FASTAPI_AVAILABLE:
            pytest.skip("FastAPI not available")

        from fastapi import FastAPI

        app = create_app()
        assert isinstance(app, FastAPI)

    @pytest.mark.skipif(
        not pytest.importorskip("fastapi", reason="FastAPI not installed"),
        reason="FastAPI not installed",
    )
    def test_api_routes_registered(self):
        """Test that API routes are registered."""
        from optimize_browsers.gui.web import FASTAPI_AVAILABLE, create_app

        if not FASTAPI_AVAILABLE:
            pytest.skip("FastAPI not available")

        app = create_app()
        routes = [route.path for route in app.routes]

        assert "/" in routes
        assert "/api/status" in routes
        assert "/api/profiles" in routes
        assert "/api/optimize" in routes
        assert "/api/reset" in routes
        assert "/api/health" in routes


# --- Integration Tests ---


class TestGUIIntegration:
    """Integration tests for GUI modules with core components."""

    def test_gui_imports_optimizer(self):
        """Test that GUI can import optimizer."""
        # This should not raise
        from optimize_browsers.core.optimizer import BrowserOptimizer
        from optimize_browsers.gui.desktop import OptimizeBrowsersGUI

        assert True

    def test_web_imports_profiles(self):
        """Test that web GUI can import profiles."""
        from optimize_browsers.core.profiles import ProfileName, list_profiles
        from optimize_browsers.gui.web import ProfileInfo

        profiles = list_profiles()
        profile_names = [p.name for p in profiles]
        assert ProfileName.PRIVACY in profile_names


# --- CLI GUI Command Tests ---


class TestCLIGUICommands:
    """Tests for GUI commands in CLI."""

    def test_gui_command_exists(self):
        """Test that gui command is registered."""
        from optimize_browsers.cli import main

        # Check command is registered
        commands = main.commands
        assert "gui" in commands

    def test_web_command_exists(self):
        """Test that web command is registered."""
        from optimize_browsers.cli import main

        commands = main.commands
        assert "web" in commands

    def test_web_command_has_options(self):
        """Test that web command has host and port options."""
        from optimize_browsers.cli import main

        web_cmd = main.commands["web"]
        param_names = [p.name for p in web_cmd.params]

        assert "host" in param_names
        assert "port" in param_names
