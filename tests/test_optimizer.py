"""
Comprehensive tests for optimizer module.

Tests the BrowserOptimizer class and related data classes.
"""

from unittest.mock import MagicMock, patch

import pytest


class TestBrowserResult:
    """Tests for BrowserResult dataclass."""

    def test_creation(self):
        """Should create BrowserResult instance."""
        from optimize_browsers.config.models import BrowserName
        from optimize_browsers.core.optimizer import BrowserResult

        result = BrowserResult(
            browser=BrowserName.EDGE,
            display_name="Microsoft Edge",
        )

        assert result.browser == BrowserName.EDGE
        assert result.display_name == "Microsoft Edge"
        assert result.success is True

    def test_applied_count_default(self):
        """applied_count should return 0 by default."""
        from optimize_browsers.config.models import BrowserName
        from optimize_browsers.core.optimizer import BrowserResult

        result = BrowserResult(
            browser=BrowserName.CHROME,
            display_name="Google Chrome",
        )

        assert result.applied_count == 0

    def test_skipped_count_default(self):
        """skipped_count should return 0 by default."""
        from optimize_browsers.config.models import BrowserName
        from optimize_browsers.core.optimizer import BrowserResult

        result = BrowserResult(
            browser=BrowserName.FIREFOX,
            display_name="Firefox",
        )

        assert result.skipped_count == 0

    def test_failed_count_default(self):
        """failed_count should return 0 by default."""
        from optimize_browsers.config.models import BrowserName
        from optimize_browsers.core.optimizer import BrowserResult

        result = BrowserResult(
            browser=BrowserName.BRAVE,
            display_name="Brave",
        )

        assert result.failed_count == 0

    def test_new_settings_default(self):
        """new_settings should return empty list by default."""
        from optimize_browsers.config.models import BrowserName
        from optimize_browsers.core.optimizer import BrowserResult

        result = BrowserResult(
            browser=BrowserName.OPERA,
            display_name="Opera",
        )

        assert result.new_settings == []

    def test_updated_settings_default(self):
        """updated_settings should return empty list by default."""
        from optimize_browsers.config.models import BrowserName
        from optimize_browsers.core.optimizer import BrowserResult

        result = BrowserResult(
            browser=BrowserName.VIVALDI,
            display_name="Vivaldi",
        )

        assert result.updated_settings == []

    def test_admin_only_skipped_default(self):
        """admin_only_skipped should return empty list by default."""
        from optimize_browsers.config.models import BrowserName
        from optimize_browsers.core.optimizer import BrowserResult

        result = BrowserResult(
            browser=BrowserName.ARC,
            display_name="Arc",
        )

        assert result.admin_only_skipped == []


class TestOptimizationSummary:
    """Tests for OptimizationSummary dataclass."""

    def test_creation(self):
        """Should create OptimizationSummary instance."""
        from optimize_browsers.core.optimizer import OptimizationSummary
        from optimize_browsers.platforms.base import PolicyLevel

        summary = OptimizationSummary(
            profile="highest_performance",
            platform="windows",
            privilege_level=PolicyLevel.USER,
            dry_run=True,
        )

        assert summary.profile == "highest_performance"
        assert summary.platform == "windows"
        assert summary.dry_run is True

    def test_total_browsers_empty(self):
        """total_browsers should be 0 with no results."""
        from optimize_browsers.core.optimizer import OptimizationSummary
        from optimize_browsers.platforms.base import PolicyLevel

        summary = OptimizationSummary(
            profile="balanced",
            platform="linux",
            privilege_level=PolicyLevel.ADMIN,
            dry_run=False,
        )

        assert summary.total_browsers == 0

    def test_successful_browsers_empty(self):
        """successful_browsers should be 0 with no results."""
        from optimize_browsers.core.optimizer import OptimizationSummary
        from optimize_browsers.platforms.base import PolicyLevel

        summary = OptimizationSummary(
            profile="resource_min",
            platform="macos",
            privilege_level=PolicyLevel.USER,
            dry_run=False,
        )

        assert summary.successful_browsers == 0

    def test_all_successful_empty(self):
        """all_successful should be True with no results."""
        from optimize_browsers.core.optimizer import OptimizationSummary
        from optimize_browsers.platforms.base import PolicyLevel

        summary = OptimizationSummary(
            profile="enterprise",
            platform="windows",
            privilege_level=PolicyLevel.ADMIN,
            dry_run=True,
        )

        assert summary.all_successful is True

    def test_is_user_level(self):
        """is_user_level should reflect privilege level."""
        from optimize_browsers.core.optimizer import OptimizationSummary
        from optimize_browsers.platforms.base import PolicyLevel

        user_summary = OptimizationSummary(
            profile="privacy",
            platform="windows",
            privilege_level=PolicyLevel.USER,
            dry_run=False,
        )

        admin_summary = OptimizationSummary(
            profile="privacy",
            platform="windows",
            privilege_level=PolicyLevel.ADMIN,
            dry_run=False,
        )

        assert user_summary.is_user_level is True
        assert admin_summary.is_user_level is False

    def test_has_admin_only_skipped_empty(self):
        """has_admin_only_skipped should be False with no results."""
        from optimize_browsers.core.optimizer import OptimizationSummary
        from optimize_browsers.platforms.base import PolicyLevel

        summary = OptimizationSummary(
            profile="highest_performance",
            platform="linux",
            privilege_level=PolicyLevel.USER,
            dry_run=False,
        )

        assert summary.has_admin_only_skipped is False


class TestBrowserOptimizer:
    """Tests for BrowserOptimizer class."""

    def test_creation_default_adapter(self):
        """Should create optimizer with auto-detected adapter."""
        from optimize_browsers.core.optimizer import BrowserOptimizer

        optimizer = BrowserOptimizer()
        assert optimizer.adapter is not None

    def test_creation_with_custom_adapter(self):
        """Should create optimizer with custom adapter."""
        from optimize_browsers.core.optimizer import BrowserOptimizer

        mock_adapter = MagicMock()
        mock_adapter.platform_name = "test"

        optimizer = BrowserOptimizer(adapter=mock_adapter)
        assert optimizer.adapter is mock_adapter

    def test_creation_with_keep_awake_urls(self):
        """Should store keep-awake URLs."""
        from optimize_browsers.core.optimizer import BrowserOptimizer

        urls = ["teams.microsoft.com", "outlook.com"]
        optimizer = BrowserOptimizer(keep_awake_urls=urls)

        assert optimizer.keep_awake_urls == urls

    def test_platform_property(self):
        """platform property should return adapter platform name."""
        from optimize_browsers.core.optimizer import BrowserOptimizer

        optimizer = BrowserOptimizer()
        assert isinstance(optimizer.platform, str)
        assert len(optimizer.platform) > 0

    def test_is_admin_returns_bool(self):
        """is_admin should return boolean."""
        from optimize_browsers.core.optimizer import BrowserOptimizer

        optimizer = BrowserOptimizer()
        result = optimizer.is_admin()

        assert isinstance(result, bool)

    def test_detect_browsers_returns_list(self):
        """detect_browsers should return a list."""
        from optimize_browsers.core.optimizer import BrowserOptimizer

        optimizer = BrowserOptimizer()
        browsers = optimizer.detect_browsers()

        assert isinstance(browsers, list)

    def test_apply_profile_dry_run(self):
        """apply_profile with dry_run should not modify system."""
        from optimize_browsers.core.optimizer import (
            BrowserOptimizer,
            OptimizationSummary,
        )

        optimizer = BrowserOptimizer()
        summary = optimizer.apply_profile(
            profile="highest_performance",
            dry_run=True,
        )

        assert isinstance(summary, OptimizationSummary)
        assert summary.dry_run is True

    def test_apply_profile_with_profile_name_enum(self):
        """apply_profile should accept ProfileName enum."""
        from optimize_browsers.core.optimizer import BrowserOptimizer
        from optimize_browsers.core.profiles import ProfileName

        optimizer = BrowserOptimizer()
        summary = optimizer.apply_profile(
            profile=ProfileName.BALANCED,
            dry_run=True,
        )

        assert summary.profile == "balanced"

    def test_apply_profile_with_browser_filter(self):
        """apply_profile should accept browser filter."""
        from optimize_browsers.config.models import BrowserName
        from optimize_browsers.core.optimizer import BrowserOptimizer

        optimizer = BrowserOptimizer()
        summary = optimizer.apply_profile(
            profile="resource_min",
            browsers=[BrowserName.EDGE],
            dry_run=True,
        )

        # Should complete without error
        assert summary is not None

    def test_get_browser_status_returns_dict(self):
        """get_browser_status should return a dictionary."""
        from optimize_browsers.core.optimizer import BrowserOptimizer

        optimizer = BrowserOptimizer()
        status = optimizer.get_browser_status()

        assert isinstance(status, dict)

    def test_get_browser_status_with_specific_browser(self):
        """get_browser_status should filter by browser."""
        from optimize_browsers.config.models import BrowserName
        from optimize_browsers.core.optimizer import BrowserOptimizer

        optimizer = BrowserOptimizer()
        status = optimizer.get_browser_status(browser=BrowserName.CHROME)

        assert isinstance(status, dict)
        # If Chrome detected, should only have Chrome in results
        for browser_name in status.keys():
            if status:  # Only check if any browsers found
                assert browser_name == BrowserName.CHROME

    @staticmethod
    def test_list_profiles_static():
        """list_profiles should return profile information."""
        from optimize_browsers.core.optimizer import BrowserOptimizer
        from optimize_browsers.core.profiles import list_profiles

        profiles = list_profiles()

        # list_profiles returns a list of Profile objects
        assert isinstance(profiles, list)
        assert len(profiles) > 0

        # Check that expected profiles exist
        profile_names = [p.name.value for p in profiles]
        assert "highest_performance" in profile_names
        assert "balanced" in profile_names
        assert "resource_min" in profile_names

    def test_privilege_level_property(self):
        """privilege_level should return PolicyLevel."""
        from optimize_browsers.core.optimizer import BrowserOptimizer
        from optimize_browsers.platforms.base import PolicyLevel

        optimizer = BrowserOptimizer()
        level = optimizer.privilege_level

        assert isinstance(level, PolicyLevel)


class TestOptimizationResultAlias:
    """Test backward compatibility alias."""

    def test_alias_exists(self):
        """OptimizationResult should be alias for BrowserResult."""
        from optimize_browsers.core.optimizer import BrowserResult, OptimizationResult

        assert OptimizationResult is BrowserResult


class TestOptimizerWithMockAdapter:
    """Tests using mocked adapter for isolated unit testing."""

    def test_apply_profile_with_mock_adapter(self):
        """Should apply profile through mock adapter."""
        from optimize_browsers.config.models import BrowserName
        from optimize_browsers.core.optimizer import BrowserOptimizer
        from optimize_browsers.platforms.base import (
            DetectedBrowser,
            PolicyLevel,
            PolicySummary,
        )

        # Create mock adapter
        mock_adapter = MagicMock()
        mock_adapter.platform_name = "test_platform"
        mock_adapter.privilege_level = PolicyLevel.USER
        mock_adapter.is_admin.return_value = False

        # Mock detected browsers
        mock_browser = DetectedBrowser(
            name=BrowserName.EDGE,
            display_name="Microsoft Edge",
            version="120.0.0",
            executable_path="/test/path",
            is_running=False,
            has_policies=False,
            engine="Chromium",
        )
        mock_adapter.detect_browsers.return_value = [mock_browser]

        # Mock policy application
        mock_adapter.apply_policy.return_value = MagicMock(
            applied=True,
            browser=BrowserName.EDGE,
        )

        optimizer = BrowserOptimizer(adapter=mock_adapter)
        summary = optimizer.apply_profile("balanced", dry_run=True)

        assert summary.platform == "test_platform"
        assert summary.privilege_level == PolicyLevel.USER

    def test_detect_browsers_with_mock(self):
        """Should use adapter's detect_browsers."""
        from optimize_browsers.config.models import BrowserName
        from optimize_browsers.core.optimizer import BrowserOptimizer
        from optimize_browsers.platforms.base import DetectedBrowser, PolicyLevel

        mock_adapter = MagicMock()
        mock_adapter.privilege_level = PolicyLevel.USER

        expected_browser = DetectedBrowser(
            name=BrowserName.FIREFOX,
            display_name="Firefox",
            version="115.0",
            executable_path="/usr/bin/firefox",
            is_running=True,
            has_policies=True,
            engine="Gecko",
        )
        mock_adapter.detect_browsers.return_value = [expected_browser]

        optimizer = BrowserOptimizer(adapter=mock_adapter)
        browsers = optimizer.detect_browsers()

        assert len(browsers) == 1
        assert browsers[0].name == BrowserName.FIREFOX
        assert browsers[0].engine == "Gecko"


class TestNewGUICompatibilityMethods:
    """Tests for GUI compatibility methods (optimize_all, reset_all)."""

    def test_optimize_all_exists(self):
        """optimize_all method should exist."""
        from optimize_browsers.core.optimizer import BrowserOptimizer

        optimizer = BrowserOptimizer()
        assert hasattr(optimizer, "optimize_all")
        assert callable(optimizer.optimize_all)

    def test_reset_all_exists(self):
        """reset_all method should exist."""
        from optimize_browsers.core.optimizer import BrowserOptimizer

        optimizer = BrowserOptimizer()
        assert hasattr(optimizer, "reset_all")
        assert callable(optimizer.reset_all)

    def test_optimize_all_returns_summary(self):
        """optimize_all should return OptimizationSummary."""
        from optimize_browsers.core.optimizer import (
            BrowserOptimizer,
            OptimizationSummary,
        )
        from optimize_browsers.core.profiles import ProfileName

        optimizer = BrowserOptimizer()
        summary = optimizer.optimize_all(ProfileName.BALANCED, dry_run=True)

        assert isinstance(summary, OptimizationSummary)
        assert summary.profile == "balanced"
        assert summary.dry_run is True

    def test_reset_all_returns_summary(self):
        """reset_all should return OptimizationSummary."""
        from optimize_browsers.core.optimizer import (
            BrowserOptimizer,
            OptimizationSummary,
        )

        optimizer = BrowserOptimizer()
        summary = optimizer.reset_all(dry_run=True)

        assert isinstance(summary, OptimizationSummary)
        assert summary.profile == "reset"
        assert summary.dry_run is True

    def test_optimize_all_with_string_profile(self):
        """optimize_all should accept string profile name."""
        from optimize_browsers.core.optimizer import BrowserOptimizer

        optimizer = BrowserOptimizer()
        summary = optimizer.optimize_all("highest_performance", dry_run=True)

        assert summary.profile == "highest_performance"

    def test_optimize_all_detects_all_browsers(self):
        """optimize_all should apply to all detected browsers."""
        from optimize_browsers.core.optimizer import BrowserOptimizer

        optimizer = BrowserOptimizer()
        browsers = optimizer.detect_browsers()
        summary = optimizer.optimize_all("balanced", dry_run=True)

        # Should process all detected browsers
        assert summary.total_browsers == len(browsers)

    def test_reset_all_processes_all_browsers(self):
        """reset_all should process all detected browsers."""
        from optimize_browsers.core.optimizer import BrowserOptimizer

        optimizer = BrowserOptimizer()
        browsers = optimizer.detect_browsers()
        summary = optimizer.reset_all(dry_run=True)

        # Should process all detected browsers
        assert summary.total_browsers == len(browsers)
