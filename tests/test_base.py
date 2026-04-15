"""
Comprehensive tests for platforms/base.py module.

Tests the base classes, enums, and dataclasses used by all platform adapters.
"""

import pytest

from optimize_browsers.config.models import BrowserName


class TestPolicyType:
    """Tests for PolicyType enum."""

    def test_all_types_defined(self):
        """All expected policy types should be defined."""
        from optimize_browsers.platforms.base import PolicyType

        assert PolicyType.DWORD.value == "dword"
        assert PolicyType.STRING.value == "string"
        assert PolicyType.BOOL.value == "bool"
        assert PolicyType.LIST.value == "list"
        assert PolicyType.DICT.value == "dict"

    def test_types_are_strings(self):
        """PolicyType should inherit from str."""
        from optimize_browsers.platforms.base import PolicyType

        # Each value should be usable as string
        assert isinstance(PolicyType.DWORD.value, str)
        assert str(PolicyType.STRING) == "PolicyType.STRING"


class TestPolicyLevel:
    """Tests for PolicyLevel enum."""

    def test_levels_defined(self):
        """Admin and user levels should be defined."""
        from optimize_browsers.platforms.base import PolicyLevel

        assert PolicyLevel.ADMIN.value == "admin"
        assert PolicyLevel.USER.value == "user"


class TestPolicyScope:
    """Tests for PolicyScope enum."""

    def test_scopes_defined(self):
        """All scopes should be defined."""
        from optimize_browsers.platforms.base import PolicyScope

        assert PolicyScope.ADMIN_ONLY.value == "admin_only"
        assert PolicyScope.USER_ONLY.value == "user_only"
        assert PolicyScope.BOTH.value == "both"


class TestPolicyChange:
    """Tests for PolicyChange dataclass."""

    def test_creation_minimal(self):
        """Should create with minimal required fields."""
        from optimize_browsers.platforms.base import PolicyChange, PolicyType

        change = PolicyChange(
            browser=BrowserName.EDGE,
            key="TestKey",
            value=1,
            value_type=PolicyType.DWORD,
            path="HKLM:\\Test",
        )

        assert change.browser == BrowserName.EDGE
        assert change.key == "TestKey"
        assert change.value == 1

    def test_defaults(self):
        """Should have correct default values."""
        from optimize_browsers.platforms.base import (
            PolicyChange,
            PolicyLevel,
            PolicyScope,
            PolicyType,
        )

        change = PolicyChange(
            browser=BrowserName.CHROME,
            key="Test",
            value="value",
            value_type=PolicyType.STRING,
            path="/test",
        )

        assert change.level == PolicyLevel.ADMIN
        assert change.scope == PolicyScope.BOTH
        assert change.applied is False
        assert change.dry_run is False
        assert change.error is None
        assert change.previous_value is None
        assert change.reason_skipped is None

    def test_was_changed_true(self):
        """was_changed should be True when value changed."""
        from optimize_browsers.platforms.base import PolicyChange, PolicyType

        change = PolicyChange(
            browser=BrowserName.FIREFOX,
            key="Test",
            value=2,
            value_type=PolicyType.DWORD,
            path="/test",
            applied=True,
            previous_value=1,
        )

        assert change.was_changed is True

    def test_was_changed_false_same_value(self):
        """was_changed should be False when value same."""
        from optimize_browsers.platforms.base import PolicyChange, PolicyType

        change = PolicyChange(
            browser=BrowserName.BRAVE,
            key="Test",
            value=1,
            value_type=PolicyType.DWORD,
            path="/test",
            applied=True,
            previous_value=1,
        )

        assert change.was_changed is False

    def test_was_changed_false_not_applied(self):
        """was_changed should be False when not applied."""
        from optimize_browsers.platforms.base import PolicyChange, PolicyType

        change = PolicyChange(
            browser=BrowserName.OPERA,
            key="Test",
            value=2,
            value_type=PolicyType.DWORD,
            path="/test",
            applied=False,
            previous_value=1,
        )

        assert change.was_changed is False

    def test_is_new_true(self):
        """is_new should be True when no previous value."""
        from optimize_browsers.platforms.base import PolicyChange, PolicyType

        change = PolicyChange(
            browser=BrowserName.VIVALDI,
            key="Test",
            value=1,
            value_type=PolicyType.DWORD,
            path="/test",
            applied=True,
            previous_value=None,
        )

        assert change.is_new is True

    def test_is_new_false_has_previous(self):
        """is_new should be False when has previous value."""
        from optimize_browsers.platforms.base import PolicyChange, PolicyType

        change = PolicyChange(
            browser=BrowserName.ARC,
            key="Test",
            value=1,
            value_type=PolicyType.DWORD,
            path="/test",
            applied=True,
            previous_value=0,
        )

        assert change.is_new is False

    def test_dry_run_counts_as_applied(self):
        """Dry run should count for was_changed and is_new."""
        from optimize_browsers.platforms.base import PolicyChange, PolicyType

        # is_new with dry_run
        new_change = PolicyChange(
            browser=BrowserName.CHROMIUM,
            key="Test",
            value=1,
            value_type=PolicyType.DWORD,
            path="/test",
            applied=False,
            dry_run=True,
            previous_value=None,
        )
        assert new_change.is_new is True

        # was_changed with dry_run
        changed = PolicyChange(
            browser=BrowserName.WATERFOX,
            key="Test",
            value=2,
            value_type=PolicyType.DWORD,
            path="/test",
            applied=False,
            dry_run=True,
            previous_value=1,
        )
        assert changed.was_changed is True


class TestPolicySummary:
    """Tests for PolicySummary dataclass."""

    def test_creation_empty(self):
        """Should create with empty lists by default."""
        from optimize_browsers.platforms.base import PolicySummary

        summary = PolicySummary()

        assert summary.applied == []
        assert summary.skipped == []
        assert summary.failed == []
        assert summary.unchanged == []

    def test_new_settings(self):
        """new_settings should filter applied policies without previous value."""
        from optimize_browsers.platforms.base import (
            PolicyChange,
            PolicySummary,
            PolicyType,
        )

        new_policy = PolicyChange(
            browser=BrowserName.EDGE,
            key="New",
            value=1,
            value_type=PolicyType.DWORD,
            path="/test",
            applied=True,
            previous_value=None,
        )

        updated_policy = PolicyChange(
            browser=BrowserName.EDGE,
            key="Updated",
            value=2,
            value_type=PolicyType.DWORD,
            path="/test",
            applied=True,
            previous_value=1,
        )

        summary = PolicySummary(applied=[new_policy, updated_policy])

        assert len(summary.new_settings) == 1
        assert summary.new_settings[0].key == "New"

    def test_updated_settings(self):
        """updated_settings should filter policies with changed values."""
        from optimize_browsers.platforms.base import (
            PolicyChange,
            PolicySummary,
            PolicyType,
        )

        new_policy = PolicyChange(
            browser=BrowserName.CHROME,
            key="New",
            value=1,
            value_type=PolicyType.DWORD,
            path="/test",
            applied=True,
            previous_value=None,
        )

        updated_policy = PolicyChange(
            browser=BrowserName.CHROME,
            key="Updated",
            value=2,
            value_type=PolicyType.DWORD,
            path="/test",
            applied=True,
            previous_value=1,
        )

        summary = PolicySummary(applied=[new_policy, updated_policy])

        assert len(summary.updated_settings) == 1
        assert summary.updated_settings[0].key == "Updated"

    def test_admin_only_skipped(self):
        """admin_only_skipped should filter skipped admin-only policies."""
        from optimize_browsers.platforms.base import (
            PolicyChange,
            PolicyScope,
            PolicySummary,
            PolicyType,
        )

        admin_only = PolicyChange(
            browser=BrowserName.FIREFOX,
            key="AdminOnly",
            value=1,
            value_type=PolicyType.DWORD,
            path="/test",
            scope=PolicyScope.ADMIN_ONLY,
            reason_skipped="Requires admin",
        )

        both = PolicyChange(
            browser=BrowserName.FIREFOX,
            key="Both",
            value=1,
            value_type=PolicyType.DWORD,
            path="/test",
            scope=PolicyScope.BOTH,
            reason_skipped="Other reason",
        )

        summary = PolicySummary(skipped=[admin_only, both])

        assert len(summary.admin_only_skipped) == 1
        assert summary.admin_only_skipped[0].key == "AdminOnly"

    def test_total_counts(self):
        """Total count methods should return correct values."""
        from optimize_browsers.platforms.base import (
            PolicyChange,
            PolicySummary,
            PolicyType,
        )

        policy1 = PolicyChange(
            browser=BrowserName.BRAVE,
            key="Test1",
            value=1,
            value_type=PolicyType.DWORD,
            path="/test",
        )
        policy2 = PolicyChange(
            browser=BrowserName.BRAVE,
            key="Test2",
            value=2,
            value_type=PolicyType.DWORD,
            path="/test",
        )

        summary = PolicySummary(
            applied=[policy1, policy2],
            skipped=[policy1],
            failed=[policy2],
        )

        assert summary.total_applied() == 2
        assert summary.total_skipped() == 1
        assert summary.total_failed() == 1


class TestDetectedBrowser:
    """Tests for DetectedBrowser dataclass."""

    def test_creation_minimal(self):
        """Should create with minimal required fields."""
        from optimize_browsers.platforms.base import DetectedBrowser

        browser = DetectedBrowser(
            name=BrowserName.EDGE,
            display_name="Microsoft Edge",
            version="120.0.0.0",
            executable_path="C:\\Program Files\\Edge\\msedge.exe",
            is_running=False,
            has_policies=True,
            engine="Chromium",
        )

        assert browser.name == BrowserName.EDGE
        assert browser.display_name == "Microsoft Edge"
        assert browser.version == "120.0.0.0"
        assert browser.engine == "Chromium"

    def test_optional_paths_default_none(self):
        """Policy paths should default to None."""
        from optimize_browsers.platforms.base import DetectedBrowser

        browser = DetectedBrowser(
            name=BrowserName.FIREFOX,
            display_name="Firefox",
            version="115.0",
            executable_path="/usr/bin/firefox",
            is_running=True,
            has_policies=False,
            engine="Gecko",
        )

        assert browser.admin_policy_path is None
        assert browser.user_policy_path is None

    def test_with_policy_paths(self):
        """Should store policy paths when provided."""
        from optimize_browsers.platforms.base import DetectedBrowser

        browser = DetectedBrowser(
            name=BrowserName.CHROME,
            display_name="Google Chrome",
            version="120.0",
            executable_path="/usr/bin/chrome",
            is_running=False,
            has_policies=True,
            engine="Chromium",
            admin_policy_path="/etc/opt/chrome/policies",
            user_policy_path="~/.config/chrome/policies",
        )

        assert browser.admin_policy_path == "/etc/opt/chrome/policies"
        assert browser.user_policy_path == "~/.config/chrome/policies"
