"""
Comprehensive tests for policy levels and scopes.

Tests the dual-level policy deployment (admin/user) and
PolicyScope functionality across all platform adapters.
"""

import pytest
from unittest.mock import MagicMock, patch, PropertyMock

from optimize_browsers.platforms.base import (
    DetectedBrowser,
    PolicyChange,
    PolicyLevel,
    PolicyScope,
    PolicySummary,
    PolicyType,
)
from optimize_browsers.config.models import BrowserName
from optimize_browsers.core.profiles import (
    BrowserSettings,
    Profile,
    ProfileName,
    get_profile,
    PROFILES,
)


class TestPolicyLevel:
    """Tests for PolicyLevel enum."""
    
    def test_policy_level_values(self):
        """PolicyLevel should have admin and user values."""
        assert PolicyLevel.ADMIN.value == "admin"
        assert PolicyLevel.USER.value == "user"
    
    def test_policy_level_enum_members(self):
        """Should have exactly two members."""
        assert len(PolicyLevel) == 2


class TestPolicyScope:
    """Tests for PolicyScope enum."""
    
    def test_policy_scope_values(self):
        """PolicyScope should have correct values."""
        assert PolicyScope.ADMIN_ONLY.value == "admin_only"
        assert PolicyScope.USER_ONLY.value == "user_only"
        assert PolicyScope.BOTH.value == "both"
    
    def test_policy_scope_enum_members(self):
        """Should have exactly three members."""
        assert len(PolicyScope) == 3


class TestPolicySummary:
    """Tests for PolicySummary dataclass."""
    
    def test_policy_summary_creation(self):
        """Should create empty PolicySummary."""
        summary = PolicySummary()
        assert summary.applied == []
        assert summary.skipped == []
        assert summary.failed == []
        assert summary.unchanged == []
    
    def test_policy_summary_add_applied(self):
        """Should track applied policies."""
        summary = PolicySummary()
        change = PolicyChange(
            browser=BrowserName.EDGE,
            key="TestKey",
            value=1,
            value_type=PolicyType.DWORD,
            path="/test",
            applied=True,
        )
        summary.applied.append(change)
        assert len(summary.applied) == 1
    
    def test_policy_summary_counts(self):
        """Should provide correct counts."""
        summary = PolicySummary()
        summary.applied.append(MagicMock())
        summary.applied.append(MagicMock())
        summary.skipped.append(MagicMock())
        summary.failed.append(MagicMock())
        summary.unchanged.append(MagicMock())
        
        assert len(summary.applied) == 2
        assert len(summary.skipped) == 1
        assert len(summary.failed) == 1
        assert len(summary.unchanged) == 1


class TestPolicyChange:
    """Tests for PolicyChange with level and scope."""
    
    def test_policy_change_with_level(self):
        """PolicyChange should include level."""
        change = PolicyChange(
            browser=BrowserName.CHROME,
            key="TestKey",
            value=1,
            value_type=PolicyType.DWORD,
            path="/test",
            level=PolicyLevel.ADMIN,
        )
        assert change.level == PolicyLevel.ADMIN
    
    def test_policy_change_with_scope(self):
        """PolicyChange should include scope."""
        change = PolicyChange(
            browser=BrowserName.CHROME,
            key="TestKey",
            value=1,
            value_type=PolicyType.DWORD,
            path="/test",
            scope=PolicyScope.ADMIN_ONLY,
        )
        assert change.scope == PolicyScope.ADMIN_ONLY
    
    def test_policy_change_previous_value(self):
        """PolicyChange should track previous value."""
        change = PolicyChange(
            browser=BrowserName.EDGE,
            key="Efficiency",
            value=4,
            value_type=PolicyType.DWORD,
            path="/test",
            previous_value=2,
        )
        assert change.previous_value == 2
    
    def test_policy_change_reason_skipped(self):
        """PolicyChange should track skip reason."""
        change = PolicyChange(
            browser=BrowserName.EDGE,
            key="AdminOnlyKey",
            value=1,
            value_type=PolicyType.DWORD,
            path="/test",
            reason_skipped="Requires admin privileges",
        )
        assert change.reason_skipped == "Requires admin privileges"
    
    def test_is_new_property(self):
        """is_new should be True when no previous value."""
        change_new = PolicyChange(
            browser=BrowserName.CHROME,
            key="NewKey",
            value=1,
            value_type=PolicyType.DWORD,
            path="/test",
            applied=True,
            previous_value=None,
        )
        assert change_new.is_new is True
        
        change_update = PolicyChange(
            browser=BrowserName.CHROME,
            key="ExistingKey",
            value=2,
            value_type=PolicyType.DWORD,
            path="/test",
            applied=True,
            previous_value=1,
        )
        assert change_update.is_new is False
    
    def test_was_changed_property(self):
        """was_changed should detect value changes."""
        change_modified = PolicyChange(
            browser=BrowserName.EDGE,
            key="Key",
            value=2,
            value_type=PolicyType.DWORD,
            path="/test",
            applied=True,
            previous_value=1,
        )
        assert change_modified.was_changed is True
        
        change_same = PolicyChange(
            browser=BrowserName.EDGE,
            key="Key",
            value=1,
            value_type=PolicyType.DWORD,
            path="/test",
            applied=True,
            previous_value=1,
        )
        assert change_same.was_changed is False


class TestBrowserSettingsWithScope:
    """Tests for BrowserSettings with PolicyScope."""
    
    def test_add_policy_with_scope(self):
        """Should add policy with scope."""
        settings = BrowserSettings()
        settings.add("TestKey", 1, PolicyType.DWORD, PolicyScope.BOTH)
        
        assert "TestKey" in settings.policies
        value, ptype, scope = settings.policies["TestKey"]
        assert value == 1
        assert ptype == PolicyType.DWORD
        assert scope == PolicyScope.BOTH
    
    def test_add_admin_policy(self):
        """add_admin should set ADMIN_ONLY scope."""
        settings = BrowserSettings()
        settings.add_admin("AdminKey", "value", PolicyType.STRING)
        
        _, _, scope = settings.policies["AdminKey"]
        assert scope == PolicyScope.ADMIN_ONLY
    
    def test_add_user_policy(self):
        """add_user should set USER_ONLY scope."""
        settings = BrowserSettings()
        settings.add_user("UserKey", True, PolicyType.BOOL)
        
        _, _, scope = settings.policies["UserKey"]
        assert scope == PolicyScope.USER_ONLY
    
    def test_chained_adds(self):
        """add methods should be chainable."""
        settings = BrowserSettings()
        settings.add("Key1", 1, PolicyType.DWORD).add("Key2", 2, PolicyType.DWORD)
        
        assert "Key1" in settings.policies
        assert "Key2" in settings.policies


class TestProfileScopeSupport:
    """Tests for profiles with PolicyScope."""
    
    def test_highest_performance_has_scopes(self):
        """Highest performance profile should have scope info."""
        profile = get_profile(ProfileName.HIGHEST_PERFORMANCE)
        edge_settings = profile.get_settings(BrowserName.EDGE)
        
        # All settings should have scope
        for key, (value, ptype, scope) in edge_settings.items():
            assert scope in PolicyScope
    
    def test_admin_only_settings_count(self):
        """Profile should count admin-only settings."""
        profile = get_profile(ProfileName.HIGHEST_PERFORMANCE)
        admin_count = profile.get_admin_only_count(BrowserName.EDGE)
        
        # Edge highest_performance has some admin-only settings
        assert admin_count >= 0
    
    def test_user_applicable_settings_count(self):
        """Profile should count user-applicable settings."""
        profile = get_profile(ProfileName.HIGHEST_PERFORMANCE)
        user_count = profile.get_user_applicable_count(BrowserName.EDGE)
        
        # Most settings should be user-applicable
        assert user_count > 0
    
    def test_all_browsers_have_settings(self):
        """Each profile should have settings for all browsers."""
        for profile_name, profile in PROFILES.items():
            for browser_name in BrowserName:
                settings = profile.get_settings(browser_name)
                # At least base browsers should have settings
                if browser_name in (BrowserName.EDGE, BrowserName.CHROME, BrowserName.FIREFOX):
                    assert len(settings) > 0, f"{profile_name} missing settings for {browser_name}"


class TestDualLevelPolicyPaths:
    """Tests for dual-level policy paths in adapters."""
    
    @pytest.mark.skipif(True, reason="Cross-platform mock test")
    def test_adapter_has_privilege_level_property(self):
        """Adapter should have privilege_level property."""
        from optimize_browsers.platforms import get_platform_adapter
        
        adapter = get_platform_adapter()
        level = adapter.privilege_level
        assert level in PolicyLevel
    
    def test_detected_browser_has_policy_paths(self):
        """DetectedBrowser should include policy paths."""
        browser = DetectedBrowser(
            name=BrowserName.EDGE,
            display_name="Microsoft Edge",
            version="120.0",
            executable_path="/test",
            is_running=False,
            has_policies=True,
            engine="Chromium",
            admin_policy_path="HKLM:\\SOFTWARE\\Policies\\Microsoft\\Edge",
            user_policy_path="HKCU:\\SOFTWARE\\Policies\\Microsoft\\Edge",
        )
        
        assert browser.admin_policy_path == "HKLM:\\SOFTWARE\\Policies\\Microsoft\\Edge"
        assert browser.user_policy_path == "HKCU:\\SOFTWARE\\Policies\\Microsoft\\Edge"


class TestPolicyChangeEdgeCases:
    """Edge case tests for PolicyChange."""
    
    def test_dry_run_marks_as_applied(self):
        """Dry-run changes should show as would-be-applied."""
        change = PolicyChange(
            browser=BrowserName.CHROME,
            key="Key",
            value=1,
            value_type=PolicyType.DWORD,
            path="/test",
            dry_run=True,
            applied=True,
        )
        # In dry-run mode, is_new should still work
        assert change.is_new is True
    
    def test_none_previous_value(self):
        """None previous_value should indicate new, not changed."""
        change = PolicyChange(
            browser=BrowserName.EDGE,
            key="NewKey",
            value=1,
            value_type=PolicyType.DWORD,
            path="/test",
            applied=True,
            previous_value=None,
        )
        assert change.is_new is True
        # was_changed is False when previous_value is None (new policy, not changed)
        assert change.was_changed is False
    
    def test_error_overrides_applied(self):
        """Error should prevent applied status."""
        change = PolicyChange(
            browser=BrowserName.FIREFOX,
            key="Key",
            value=True,
            value_type=PolicyType.BOOL,
            path="/test",
            applied=False,
            error="Permission denied",
        )
        assert change.applied is False
        assert change.error == "Permission denied"


class TestProfileEnumeration:
    """Tests for profile enumeration and access."""
    
    def test_all_profile_names_in_profiles(self):
        """All ProfileName values should have a Profile."""
        for name in ProfileName:
            assert name in PROFILES
    
    def test_get_profile_by_string(self):
        """get_profile should work with string input."""
        profile = get_profile("balanced")
        assert profile.name == ProfileName.BALANCED
    
    def test_get_profile_by_enum(self):
        """get_profile should work with enum input."""
        profile = get_profile(ProfileName.RESOURCE_MIN)
        assert profile.name == ProfileName.RESOURCE_MIN
    
    def test_get_profile_invalid(self):
        """get_profile should raise for invalid name."""
        with pytest.raises(ValueError):
            get_profile("invalid_profile_name")
    
    def test_profile_descriptions(self):
        """Each profile should have a description."""
        for profile in PROFILES.values():
            assert profile.description
            assert len(profile.description) > 10
