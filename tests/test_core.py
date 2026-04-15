"""
Tests for core optimizer module.
"""

from unittest.mock import MagicMock, patch

import pytest

from optimize_browsers.config.models import BrowserName
from optimize_browsers.core.optimizer import (
    BrowserOptimizer,
    OptimizationResult,
    OptimizationSummary,
)
from optimize_browsers.core.profiles import (
    Profile,
    ProfileName,
    get_profile,
    list_profiles,
)


class TestProfiles:
    """Tests for profile definitions."""

    def test_get_profile_by_name(self):
        """Should get profile by string name."""
        profile = get_profile("highest_performance")
        assert profile.name == ProfileName.HIGHEST_PERFORMANCE

    def test_get_profile_by_enum(self):
        """Should get profile by enum."""
        profile = get_profile(ProfileName.BALANCED)
        assert profile.name == ProfileName.BALANCED

    def test_get_profile_invalid_raises(self):
        """Should raise ValueError for invalid profile."""
        with pytest.raises(ValueError):
            get_profile("nonexistent_profile")

    def test_list_profiles_returns_all(self):
        """Should return all defined profiles."""
        profiles = list_profiles()
        assert (
            len(profiles) == 6
        )  # 6 profiles: highest_performance, balanced, resource_min, enterprise, privacy, extension_security
        names = [p.name for p in profiles]
        assert ProfileName.HIGHEST_PERFORMANCE in names
        assert ProfileName.BALANCED in names
        assert ProfileName.RESOURCE_MIN in names
        assert ProfileName.ENTERPRISE in names
        assert ProfileName.PRIVACY in names

    def test_profile_has_settings_for_browsers(self):
        """Each profile should have settings for major browsers."""
        profile = get_profile(ProfileName.HIGHEST_PERFORMANCE)

        # Check major browsers have settings
        assert BrowserName.EDGE in profile.settings
        assert BrowserName.CHROME in profile.settings
        assert BrowserName.FIREFOX in profile.settings

    def test_profile_settings_have_hardware_acceleration(self):
        """Performance profiles should include hardware acceleration."""
        profile = get_profile(ProfileName.HIGHEST_PERFORMANCE)

        chrome_settings = profile.get_settings(BrowserName.CHROME)
        assert "HardwareAccelerationModeEnabled" in chrome_settings


class TestOptimizationResult:
    """Tests for OptimizationResult."""

    def test_applied_count(self):
        """Should count applied changes correctly."""
        from optimize_browsers.platforms.base import (
            PolicyChange,
            PolicySummary,
            PolicyType,
        )

        changes = [
            PolicyChange(
                browser=BrowserName.CHROME,
                key="Key1",
                value=1,
                value_type=PolicyType.DWORD,
                path="/test",
                applied=True,
            ),
            PolicyChange(
                browser=BrowserName.CHROME,
                key="Key2",
                value=1,
                value_type=PolicyType.DWORD,
                path="/test",
                applied=True,
            ),
            PolicyChange(
                browser=BrowserName.CHROME,
                key="Key3",
                value=1,
                value_type=PolicyType.DWORD,
                path="/test",
                applied=False,
                error="Test error",
            ),
        ]

        # Create summary with the changes
        summary = PolicySummary()
        for change in changes:
            if change.applied:
                summary.applied.append(change)
            elif change.error:
                summary.failed.append(change)

        result = OptimizationResult(
            browser=BrowserName.CHROME,
            display_name="Google Chrome",
            summary=summary,
        )

        assert result.applied_count == 2
        assert result.failed_count == 1


class TestOptimizationSummary:
    """Tests for OptimizationSummary."""

    def test_summary_properties(self):
        """Summary should compute properties correctly."""
        from optimize_browsers.platforms import PolicyLevel

        result1 = OptimizationResult(
            browser=BrowserName.CHROME,
            display_name="Chrome",
            success=True,
        )
        result2 = OptimizationResult(
            browser=BrowserName.EDGE,
            display_name="Edge",
            success=True,
        )

        summary = OptimizationSummary(
            profile="highest_performance",
            platform="windows",
            privilege_level=PolicyLevel.ADMIN,
            dry_run=False,
            results=[result1, result2],
        )

        assert summary.total_browsers == 2
        assert summary.successful_browsers == 2
        assert summary.all_successful is True


class TestBrowserOptimizer:
    """Tests for BrowserOptimizer."""

    def test_optimizer_creation(self):
        """Should create optimizer instance."""
        optimizer = BrowserOptimizer()
        assert optimizer is not None
        assert optimizer.adapter is not None

    def test_optimizer_with_keep_awake_urls(self):
        """Should accept keep-awake URLs."""
        urls = ["teams.microsoft.com", "outlook.com"]
        optimizer = BrowserOptimizer(keep_awake_urls=urls)
        assert optimizer.keep_awake_urls == urls

    def test_list_profiles_static(self):
        """Static list_profiles should work."""
        profiles = BrowserOptimizer.list_profiles()
        assert (
            len(profiles) == 6
        )  # 6 profiles: highest_performance, balanced, resource_min, enterprise, privacy, extension_security

    @patch("optimize_browsers.core.optimizer.get_platform_adapter")
    def test_detect_browsers_calls_adapter(self, mock_get_adapter):
        """detect_browsers should call adapter method."""
        mock_adapter = MagicMock()
        mock_adapter.detect_browsers.return_value = []
        mock_get_adapter.return_value = mock_adapter

        optimizer = BrowserOptimizer()
        optimizer.detect_browsers()

        mock_adapter.detect_browsers.assert_called_once()

    @patch("optimize_browsers.core.optimizer.get_platform_adapter")
    def test_apply_profile_dry_run(self, mock_get_adapter):
        """Dry run should not apply changes."""
        from optimize_browsers.platforms.base import DetectedBrowser

        mock_adapter = MagicMock()
        mock_adapter.platform_name = "test"
        mock_adapter.detect_browsers.return_value = [
            DetectedBrowser(
                name=BrowserName.CHROME,
                display_name="Chrome",
                version="120.0",
                executable_path="/test",
                is_running=False,
                has_policies=False,
                engine="Chromium",
            )
        ]
        mock_adapter.apply_policy.return_value = MagicMock(
            applied=False,
            dry_run=True,
            error=None,
        )
        mock_get_adapter.return_value = mock_adapter

        optimizer = BrowserOptimizer()
        summary = optimizer.apply_profile("balanced", dry_run=True)

        assert summary.dry_run is True
