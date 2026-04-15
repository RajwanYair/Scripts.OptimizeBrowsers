"""
Tests for CLI module.
"""

import pytest
from click.testing import CliRunner

from optimize_browsers.cli import main


class TestCLI:
    """Tests for CLI commands."""

    @pytest.fixture
    def runner(self):
        """Create CLI test runner."""
        return CliRunner()

    def test_cli_help(self, runner):
        """CLI should show help."""
        result = runner.invoke(main, ["--help"])
        assert result.exit_code == 0
        assert "Cross-platform browser performance" in result.output

    def test_cli_version(self, runner):
        """CLI should show version."""
        result = runner.invoke(main, ["--version"])
        assert result.exit_code == 0
        assert "optimize-browsers" in result.output

    def test_list_browsers_command(self, runner):
        """list-browsers command should work."""
        result = runner.invoke(main, ["list-browsers"])
        # May find browsers or not, but shouldn't crash
        # Exit code 0 or 1 depending on browsers found
        assert result.exit_code in (0, 1)

    def test_list_profiles_command(self, runner):
        """list-profiles command should work."""
        result = runner.invoke(main, ["list-profiles"])
        assert result.exit_code == 0
        assert "highest_performance" in result.output.lower()
        assert "balanced" in result.output.lower()

    def test_status_command(self, runner):
        """status command should work."""
        result = runner.invoke(main, ["status"])
        # Exit code 0 or 1 depending on browsers found
        assert result.exit_code in (0, 1)

    def test_info_command(self, runner):
        """info command should work."""
        result = runner.invoke(main, ["info"])
        assert result.exit_code == 0
        assert "System Information" in result.output

    def test_apply_dry_run_without_admin(self, runner):
        """apply with --dry-run should work without admin."""
        result = runner.invoke(main, ["apply", "--dry-run"])
        # Should complete (exit code 0 or 1 depending on browsers found)
        assert result.exit_code in (0, 1)  # May fail if no browsers detected

    def test_apply_with_profile(self, runner):
        """apply should accept profile option."""
        result = runner.invoke(main, ["apply", "--profile", "balanced", "--dry-run"])
        # Exit code 0 or 1 depending on browsers found
        assert result.exit_code in (0, 1)

    def test_apply_with_keep_awake(self, runner):
        """apply should accept keep-awake URLs."""
        result = runner.invoke(
            main,
            [
                "apply",
                "--dry-run",
                "--keep-awake",
                "teams.microsoft.com",
                "--keep-awake",
                "outlook.com",
            ],
        )
        # Exit code 0 or 1 depending on browsers found
        assert result.exit_code in (0, 1)


class TestCLIHelper:
    """Tests for CLI helper functions."""

    def test_print_header_no_crash(self):
        """print_header should not crash."""
        from optimize_browsers.cli import print_header

        # Just verify it doesn't raise
        print_header()

    def test_print_error_no_crash(self):
        """print_error should not crash."""
        from optimize_browsers.cli import print_error

        print_error("Test error message")

    def test_print_warning_no_crash(self):
        """print_warning should not crash."""
        from optimize_browsers.cli import print_warning

        print_warning("Test warning message")

    def test_print_success_no_crash(self):
        """print_success should not crash."""
        from optimize_browsers.cli import print_success

        print_success("Test success message")

    def test_print_info_no_crash(self):
        """print_info should not crash."""
        from optimize_browsers.cli import print_info

        print_info("Test info message")


class TestCLIAdvanced:
    """Advanced CLI tests."""

    @pytest.fixture
    def runner(self):
        """Create CLI test runner."""
        return CliRunner()

    def test_main_without_subcommand(self, runner):
        """Main without subcommand should show help."""
        result = runner.invoke(main, [])
        assert result.exit_code == 0
        assert "Cross-platform browser" in result.output

    def test_apply_with_browser_filter(self, runner):
        """apply should accept --browser option."""
        result = runner.invoke(
            main,
            ["apply", "--dry-run", "--browser", "edge"],
        )
        # Exit code 0 or 1 depending on browser found
        assert result.exit_code in (0, 1)

    def test_apply_with_verbose(self, runner):
        """apply should accept --verbose option."""
        result = runner.invoke(
            main,
            ["apply", "--dry-run", "--verbose"],
        )
        assert result.exit_code in (0, 1)

    def test_apply_all_profiles(self, runner):
        """apply should accept all profile options."""
        profiles = [
            "highest_performance",
            "balanced",
            "resource_min",
            "enterprise",
            "privacy",
        ]

        for profile in profiles:
            result = runner.invoke(
                main,
                ["apply", "--dry-run", "--profile", profile],
            )
            assert result.exit_code in (0, 1), f"Profile {profile} failed"

    def test_reset_command_exists(self, runner):
        """reset command should exist."""
        result = runner.invoke(main, ["reset", "--help"])
        assert result.exit_code == 0
        assert "Reset" in result.output or "reset" in result.output

    def test_reset_dry_run(self, runner):
        """reset with --dry-run should work."""
        result = runner.invoke(main, ["reset", "--dry-run"])
        # Exit code 0 or 1 depending on browsers found
        assert result.exit_code in (0, 1)

    def test_gui_command_exists(self, runner):
        """gui command should exist."""
        result = runner.invoke(main, ["gui", "--help"])
        assert result.exit_code == 0

    def test_web_command_exists(self, runner):
        """web command should exist."""
        result = runner.invoke(main, ["web", "--help"])
        assert result.exit_code == 0

    def test_apply_with_invalid_browser(self, runner):
        """apply with invalid browser should fail gracefully."""
        result = runner.invoke(
            main,
            ["apply", "--dry-run", "--browser", "invalid_browser"],
        )
        # Should fail with error about invalid browser
        assert result.exit_code == 1

    def test_verbose_global_option(self, runner):
        """--verbose global option should be accepted."""
        result = runner.invoke(main, ["--verbose", "list-profiles"])
        assert result.exit_code == 0


class TestCLIConsoleOutput:
    """Tests for console object and themes."""

    def test_console_created(self):
        """Console object should be created."""
        from optimize_browsers.cli import console

        assert console is not None

    def test_error_console_created(self):
        """Error console object should be created."""
        from optimize_browsers.cli import error_console

        assert error_console is not None
