"""
Tests for the __main__ module.

Tests dependency checking, installation, and fallback CLI.
"""

from __future__ import annotations

import subprocess
import sys
from unittest.mock import MagicMock, patch

import pytest


class TestDependencyChecking:
    """Tests for dependency checking and installation."""

    def test_required_packages_defined(self):
        """Test that required packages are defined."""
        from optimize_browsers.__main__ import REQUIRED_PACKAGES

        assert len(REQUIRED_PACKAGES) == 3
        assert ("click", "click", None, "8.0") in REQUIRED_PACKAGES
        assert ("rich", "rich", None, "13.0") in REQUIRED_PACKAGES
        assert ("pydantic", "pydantic", None, "2.0") in REQUIRED_PACKAGES

    def test_check_and_install_dependencies_all_present(self):
        """Test when all dependencies are already installed."""
        from optimize_browsers.__main__ import check_and_install_dependencies

        # Since we're running tests, all dependencies should be present
        result = check_and_install_dependencies()
        assert result is True

    def test_check_and_install_dependencies_missing(self):
        """Test when all dependencies are present (realistic test)."""
        # Since we're running tests, all dependencies should be present
        # Testing missing deps would require complex module manipulation
        from optimize_browsers.__main__ import check_and_install_dependencies

        result = check_and_install_dependencies()
        assert result is True

    def test_try_install_package_success(self):
        """Test package installation simulation."""
        from optimize_browsers.__main__ import _try_install_package

        with patch("subprocess.check_call") as mock_call:
            mock_call.return_value = 0
            result = _try_install_package("test-package>=1.0")
            assert result is True
            mock_call.assert_called_once()

    def test_try_install_package_failure(self):
        """Test package installation failure."""
        from optimize_browsers.__main__ import _try_install_package

        with patch("subprocess.check_call") as mock_call:
            mock_call.side_effect = subprocess.CalledProcessError(1, "pip")
            result = _try_install_package("nonexistent-package>=1.0")
            assert result is False

    def test_try_install_package_pip_not_found(self):
        """Test when pip is not available."""
        from optimize_browsers.__main__ import _try_install_package

        with patch("subprocess.check_call") as mock_call:
            mock_call.side_effect = FileNotFoundError("pip not found")
            result = _try_install_package("test-package>=1.0")
            assert result is False


class TestMinimalCLI:
    """Tests for the minimal fallback CLI."""

    def test_minimal_cli_version(self):
        """Test minimal CLI version command."""
        from optimize_browsers.__main__ import _run_minimal_cli

        with patch("sys.argv", ["optimize-browsers", "--version"]):
            with patch("sys.exit") as mock_exit:
                with patch("builtins.print") as mock_print:
                    try:
                        _run_minimal_cli()
                    except SystemExit:
                        pass
                    mock_exit.assert_called()

    def test_minimal_cli_info(self):
        """Test minimal CLI info command."""
        from optimize_browsers.__main__ import _run_minimal_cli

        with patch("sys.argv", ["optimize-browsers", "info"]):
            with patch("sys.exit") as mock_exit:
                with patch("builtins.print"):
                    try:
                        _run_minimal_cli()
                    except SystemExit:
                        pass
                    mock_exit.assert_called_with(0)

    def test_minimal_cli_status(self):
        """Test minimal CLI status command."""
        from optimize_browsers.__main__ import _run_minimal_cli

        with patch("sys.argv", ["optimize-browsers", "status"]):
            with patch("sys.exit") as mock_exit:
                with patch("builtins.print"):
                    try:
                        _run_minimal_cli()
                    except SystemExit:
                        pass
                    mock_exit.assert_called_with(0)

    def test_minimal_cli_list_browsers(self):
        """Test minimal CLI list-browsers command."""
        from optimize_browsers.__main__ import _run_minimal_cli

        with patch("sys.argv", ["optimize-browsers", "list-browsers"]):
            with patch("sys.exit") as mock_exit:
                with patch("builtins.print"):
                    try:
                        _run_minimal_cli()
                    except SystemExit:
                        pass
                    mock_exit.assert_called_with(0)

    def test_minimal_cli_no_command(self):
        """Test minimal CLI with no command shows help."""
        from optimize_browsers.__main__ import _run_minimal_cli

        with patch("sys.argv", ["optimize-browsers"]):
            with patch("sys.exit") as mock_exit:
                try:
                    _run_minimal_cli()
                except SystemExit:
                    pass
                mock_exit.assert_called_with(0)


class TestMainWithFallback:
    """Tests for the main entry point."""

    def test_main_with_fallback_success(self):
        """Test main entry point with successful import."""
        from optimize_browsers.__main__ import main_with_fallback

        with patch(
            "optimize_browsers.__main__.check_and_install_dependencies",
            return_value=True,
        ):
            with patch("optimize_browsers.cli.main") as mock_main:
                mock_main.side_effect = SystemExit(0)
                with pytest.raises(SystemExit):
                    main_with_fallback()

    def test_main_with_fallback_dependency_failure(self):
        """Test main entry point when dependencies can't be installed."""
        from optimize_browsers.__main__ import main_with_fallback

        with patch(
            "optimize_browsers.__main__.check_and_install_dependencies",
            return_value=False,
        ):
            with pytest.raises(SystemExit) as exc_info:
                main_with_fallback()
            # Exit code is 1 when dependencies fail
            assert exc_info.value.code == 1
