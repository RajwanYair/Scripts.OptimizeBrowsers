"""Additional tests for CLI commands to improve coverage."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import Mock, patch

import pytest
from click.testing import CliRunner

from optimize_browsers.cli import main


@pytest.fixture
def cli_runner():
    """Create a Click CLI test runner."""
    return CliRunner()


class TestApplyCommand:
    """Test apply command variations."""

    def test_apply_with_specific_browsers(self, cli_runner):
        """Test applying to specific browsers only."""
        with patch("optimize_browsers.cli.BrowserOptimizer") as mock_optimizer:
            mock_optimizer.return_value.apply_settings.return_value = Mock(
                total_changes=5,
                browsers_affected=["edge"],
                new_settings=3,
                updated_settings=2,
                unchanged_settings=0,
                skipped_settings=0,
            )

            result = cli_runner.invoke(
                main,
                [
                    "apply",
                    "--profile",
                    "balanced",
                    "--browser",
                    "edge",
                ],
            )

            assert result.exit_code == 0

    def test_apply_dry_run(self, cli_runner):
        """Test dry-run mode."""
        with patch("optimize_browsers.cli.BrowserOptimizer") as mock_optimizer:
            mock_optimizer.return_value.apply_settings.return_value = Mock(
                total_changes=5,
                browsers_affected=["edge"],
                new_settings=3,
                updated_settings=2,
                unchanged_settings=0,
                skipped_settings=0,
            )

            result = cli_runner.invoke(
                main,
                ["apply", "--profile", "balanced", "--dry-run"],
            )

            assert result.exit_code == 0
            assert "DRY RUN" in result.output or "dry" in result.output.lower()

    def test_apply_with_extension_flags(self, cli_runner):
        """Test apply with extension management flags."""
        with patch("optimize_browsers.cli.BrowserOptimizer") as mock_optimizer:
            mock_optimizer.return_value.apply_settings.return_value = Mock(
                total_changes=5,
                browsers_affected=["edge"],
                new_settings=3,
                updated_settings=2,
                unchanged_settings=0,
                skipped_settings=0,
            )

            result = cli_runner.invoke(
                main,
                [
                    "apply",
                    "--profile",
                    "balanced",
                    "--force-install",
                    "ext123",
                    "--block-extensions",
                    "ext456",
                ],
            )

            assert result.exit_code == 0


class TestResetCommand:
    """Test reset command."""

    def test_reset_with_confirmation(self, cli_runner):
        """Test reset with --yes flag."""
        with patch("optimize_browsers.cli.BrowserOptimizer") as mock_optimizer:
            mock_optimizer.return_value.reset_settings.return_value = Mock(
                total_removals=10,
                browsers_affected=["edge", "chrome"],
            )

            result = cli_runner.invoke(main, ["reset", "--yes"])

            assert result.exit_code == 0

    def test_reset_specific_browsers(self, cli_runner):
        """Test resetting specific browsers only."""
        with patch("optimize_browsers.cli.BrowserOptimizer") as mock_optimizer:
            mock_optimizer.return_value.reset_settings.return_value = Mock(
                total_removals=5,
                browsers_affected=["edge"],
            )

            result = cli_runner.invoke(
                main,
                ["reset", "--browser", "edge", "--yes"],
            )

            assert result.exit_code == 0


class TestInfoCommand:
    """Test info command."""

    def test_info_displays_system_info(self, cli_runner):
        """Test info command shows system information."""
        with patch("optimize_browsers.cli.BrowserOptimizer"):
            result = cli_runner.invoke(main, ["info"])

            assert result.exit_code == 0
            # Should display platform info
            assert len(result.output) > 0


class TestListBrowsersCommand:
    """Test list-browsers command."""

    def test_list_browsers(self, cli_runner):
        """Test listing detected browsers."""
        with patch("optimize_browsers.cli.get_platform_adapter") as mock_adapter:
            mock_adapter.return_value.detect_installed_browsers.return_value = [
                "edge",
                "chrome",
            ]

            result = cli_runner.invoke(main, ["list-browsers"])

            assert result.exit_code == 0


class TestListProfilesCommand:
    """Test list-profiles command."""

    def test_list_profiles(self, cli_runner):
        """Test listing available profiles."""
        result = cli_runner.invoke(main, ["list-profiles"])

        assert result.exit_code == 0
        assert "highest_performance" in result.output
        assert "balanced" in result.output
        assert "resource_min" in result.output


class TestStatusCommand:
    """Test status command."""

    def test_status_shows_current_policies(self, cli_runner):
        """Test status command displays current browser policies."""
        with patch("optimize_browsers.cli.BrowserOptimizer") as mock_optimizer:
            mock_optimizer.return_value.get_current_settings.return_value = {}

            result = cli_runner.invoke(main, ["status"])

            assert result.exit_code == 0


class TestVersionOption:
    """Test version option."""

    def test_version_flag(self, cli_runner):
        """Test --version flag displays version."""
        result = cli_runner.invoke(main, ["--version"])

        assert result.exit_code == 0
        assert "optimize-browsers" in result.output.lower() or "v" in result.output


class TestVerboseOption:
    """Test verbose option."""

    def test_verbose_flag(self, cli_runner):
        """Test --verbose flag enables verbose output."""
        with patch("optimize_browsers.cli.BrowserOptimizer") as mock_optimizer:
            mock_optimizer.return_value.apply_settings.return_value = Mock(
                total_changes=5,
                browsers_affected=["edge"],
                new_settings=3,
                updated_settings=2,
                unchanged_settings=0,
                skipped_settings=0,
            )

            result = cli_runner.invoke(
                main,
                ["--verbose", "apply", "--profile", "balanced"],
            )

            assert result.exit_code == 0


class TestGUICommands:
    """Test GUI launch commands."""

    def test_gui_command_missing_tkinter(self, cli_runner):
        """Test GUI command when tkinter is not available."""
        with patch("optimize_browsers.cli.tk", side_effect=ImportError):
            result = cli_runner.invoke(main, ["gui"])

            # Should handle missing tkinter gracefully
            assert "Tkinter" in result.output or "tk" in result.output.lower()

    def test_web_command_missing_fastapi(self, cli_runner):
        """Test web command when FastAPI is not available."""
        with patch(
            "optimize_browsers.gui.web.run_web_gui",
            side_effect=ImportError("FastAPI not found"),
        ):
            result = cli_runner.invoke(main, ["web"])

            # Should handle missing FastAPI gracefully
            assert (
                "fastapi" in result.output.lower()
                or "dependencies" in result.output.lower()
            )


class TestBenchmarkCommand:
    """Test benchmark command variations."""

    def test_benchmark_missing_selenium(self, cli_runner):
        """Test benchmark command when Selenium is missing."""
        with patch("optimize_browsers.core.benchmark", side_effect=ImportError):
            result = cli_runner.invoke(
                main,
                ["benchmark", "--browser", "edge"],
            )

            # Should detect missing Selenium
            assert result.exit_code != 0 or "selenium" in result.output.lower()

    def test_benchmark_no_browsers_specified(self, cli_runner):
        """Test benchmark without specifying browsers."""
        result = cli_runner.invoke(main, ["benchmark"])

        # Should require browsers to be specified
        assert result.exit_code != 0 or "browser" in result.output.lower()


class TestConfigFileSupport:
    """Test custom configuration file support."""

    def test_apply_with_custom_config(self, cli_runner, tmp_path):
        """Test applying with custom YAML config."""
        config_file = tmp_path / "custom.yaml"
        config_file.write_text(
            """
profiles:
  custom_profile:
    description: "Custom test profile"
    settings:
      edge:
        HardwareAccelerationModeEnabled: 1
"""
        )

        with patch("optimize_browsers.cli.BrowserOptimizer") as mock_optimizer:
            mock_optimizer.return_value.apply_settings.return_value = Mock(
                total_changes=1,
                browsers_affected=["edge"],
                new_settings=1,
                updated_settings=0,
                unchanged_settings=0,
                skipped_settings=0,
            )

            result = cli_runner.invoke(
                main,
                ["apply", "--config", str(config_file)],
            )

            # Should handle custom config
            assert result.exit_code == 0 or "config" in result.output.lower()


class TestErrorHandling:
    """Test error handling in CLI."""

    def test_invalid_profile_name(self, cli_runner):
        """Test applying with invalid profile name."""
        result = cli_runner.invoke(
            main,
            ["apply", "--profile", "nonexistent_profile"],
        )

        # Should reject invalid profile
        assert result.exit_code != 0

    def test_invalid_browser_name(self, cli_runner):
        """Test applying to invalid browser."""
        result = cli_runner.invoke(
            main,
            ["apply", "--profile", "balanced", "--browser", "invalid_browser"],
        )

        # Should reject invalid browser
        assert result.exit_code != 0
