"""Tests for extension management functionality."""

import pytest

from optimize_browsers.config.models import BrowserName
from optimize_browsers.core import extensions
from optimize_browsers.platforms.base import PolicyScope, PolicyType


class TestExtensionPolicies:
    """Test extension policy generation."""

    def test_force_install_chromium(self):
        """Test force-install policy for Chromium browsers."""
        ext_ids = ["ext1", "ext2"]
        policies = extensions.get_extension_policies(
            browser=BrowserName.CHROME,
            force_install=ext_ids,
        )

        assert "ExtensionInstallForcelist" in policies
        forcelist, policy_type, scope = policies["ExtensionInstallForcelist"]

        assert policy_type == PolicyType.LIST
        assert scope == PolicyScope.BOTH
        assert len(forcelist) == 2
        assert all(ext_id in item for ext_id, item in zip(ext_ids, forcelist))

    def test_force_install_firefox(self):
        """Test force-install policy for Firefox."""
        ext_ids = ["ext@mozilla.org"]
        policies = extensions.get_extension_policies(
            browser=BrowserName.FIREFOX,
            force_install=ext_ids,
        )

        assert "ExtensionSettings" in policies
        settings, policy_type, scope = policies["ExtensionSettings"]

        assert policy_type == PolicyType.DICT
        assert scope == PolicyScope.BOTH
        assert "ext@mozilla.org" in settings
        assert settings["ext@mozilla.org"]["installation_mode"] == "force_installed"

    def test_block_specific_extensions_chromium(self):
        """Test blocking specific extensions on Chromium."""
        blocked = ["bad_ext1", "bad_ext2"]
        policies = extensions.get_extension_policies(
            browser=BrowserName.EDGE,
            blocked=blocked,
        )

        assert "ExtensionInstallBlocklist" in policies
        blocklist, policy_type, scope = policies["ExtensionInstallBlocklist"]

        assert policy_type == PolicyType.LIST
        assert scope == PolicyScope.BOTH
        assert set(blocklist) == set(blocked)

    def test_block_specific_extensions_firefox(self):
        """Test blocking specific extensions on Firefox."""
        blocked = ["ext1@mozilla.org", "ext2@mozilla.org"]
        policies = extensions.get_extension_policies(
            browser=BrowserName.FIREFOX,
            blocked=blocked,
        )

        assert "ExtensionSettings" in policies
        settings, _, _ = policies["ExtensionSettings"]

        for ext_id in blocked:
            assert ext_id in settings
            assert settings[ext_id]["installation_mode"] == "blocked"

    def test_allowlist_extensions_chromium(self):
        """Test allowlist (implicit blocklist) on Chromium."""
        allowed = ["good_ext1", "good_ext2"]
        policies = extensions.get_extension_policies(
            browser=BrowserName.CHROME,
            allowed=allowed,
        )

        assert "ExtensionInstallAllowlist" in policies
        allowlist, policy_type, scope = policies["ExtensionInstallAllowlist"]

        assert policy_type == PolicyType.LIST
        assert scope == PolicyScope.BOTH
        assert set(allowlist) == set(allowed)

    def test_block_all_extensions_chromium(self):
        """Test blocking all extensions on Chromium."""
        policies = extensions.get_extension_policies(
            browser=BrowserName.BRAVE,
            block_all_extensions=True,
        )

        assert "ExtensionInstallBlocklist" in policies
        blocklist, _, _ = policies["ExtensionInstallBlocklist"]

        assert blocklist == ["*"]

        # Should also have ExtensionSettings
        assert "ExtensionSettings" in policies
        settings, _, _ = policies["ExtensionSettings"]
        assert settings["*"]["installation_mode"] == "blocked"

    def test_block_all_extensions_firefox(self):
        """Test blocking all extensions on Firefox."""
        policies = extensions.get_extension_policies(
            browser=BrowserName.WATERFOX,
            block_all_extensions=True,
        )

        assert "ExtensionSettings" in policies
        settings, _, _ = policies["ExtensionSettings"]

        assert "*" in settings
        assert settings["*"]["installation_mode"] == "blocked"

        # Should also disable system add-on updates
        assert "DisableSystemAddonUpdate" in policies

    def test_combined_policies_chromium(self):
        """Test combining multiple extension policies."""
        policies = extensions.get_extension_policies(
            browser=BrowserName.OPERA,
            force_install=["forced_ext"],
            blocked=["blocked_ext"],
            allowed=["allowed_ext1", "allowed_ext2"],
        )

        assert "ExtensionInstallForcelist" in policies
        assert "ExtensionInstallBlocklist" in policies
        assert "ExtensionInstallAllowlist" in policies
        assert "ExtensionSettings" in policies


class TestHelperFunctions:
    """Test extension policy helper functions."""

    def test_create_extension_allowlist_policy(self):
        """Test allowlist policy creator."""
        allowed = ["ext1", "ext2", "ext3"]
        policies = extensions.create_extension_allowlist_policy(
            browser=BrowserName.CHROME,
            allowed_extensions=allowed,
        )

        assert "ExtensionInstallAllowlist" in policies
        allowlist, _, _ = policies["ExtensionInstallAllowlist"]
        assert set(allowlist) == set(allowed)

    def test_create_extension_blocklist_policy(self):
        """Test blocklist policy creator."""
        blocked = ["bad1", "bad2"]
        policies = extensions.create_extension_blocklist_policy(
            browser=BrowserName.EDGE,
            blocked_extensions=blocked,
        )

        assert "ExtensionInstallBlocklist" in policies
        blocklist, _, _ = policies["ExtensionInstallBlocklist"]
        assert set(blocklist) == set(blocked)

    def test_create_force_install_policy(self):
        """Test force-install policy creator."""
        force_ids = ["important_ext"]
        policies = extensions.create_force_install_policy(
            browser=BrowserName.VIVALDI,
            extension_ids=force_ids,
        )

        assert "ExtensionInstallForcelist" in policies
        forcelist, _, _ = policies["ExtensionInstallForcelist"]
        assert len(forcelist) == 1
        assert "important_ext" in forcelist[0]


class TestCommonExtensions:
    """Test common extension IDs dictionary."""

    def test_common_extensions_exist(self):
        """Test that common extension IDs are defined."""
        assert "ublock_origin" in extensions.COMMON_EXTENSIONS
        assert "privacy_badger" in extensions.COMMON_EXTENSIONS
        assert "https_everywhere" in extensions.COMMON_EXTENSIONS
        assert "lastpass" in extensions.COMMON_EXTENSIONS

    def test_extension_ids_format(self):
        """Test that extension IDs have correct format."""
        for name, ext_id in extensions.COMMON_EXTENSIONS.items():
            # Chromium extension IDs are 32 characters
            assert len(ext_id) == 32
            # Only lowercase letters
            assert ext_id.islower()
            assert ext_id.isalpha()


class TestExtensionSecurityProfile:
    """Test extension_security profile."""

    def test_extension_security_profile_exists(self):
        """Test that extension_security profile is defined."""
        from optimize_browsers.core.profiles import ProfileName, get_profile

        profile = get_profile(ProfileName.EXTENSION_SECURITY)
        assert profile.name == ProfileName.EXTENSION_SECURITY

    def test_extension_security_has_settings(self):
        """Test that extension_security profile has settings for all browsers."""
        from optimize_browsers.core.profiles import ProfileName, get_profile

        profile = get_profile(ProfileName.EXTENSION_SECURITY)

        # Check major browsers have settings
        assert BrowserName.CHROME in profile.settings
        assert BrowserName.EDGE in profile.settings
        assert BrowserName.FIREFOX in profile.settings
        assert BrowserName.BRAVE in profile.settings

    def test_chrome_extension_security_policies(self):
        """Test Chrome extension_security policies."""
        from optimize_browsers.core.profiles import ProfileName, get_profile

        profile = get_profile(ProfileName.EXTENSION_SECURITY)
        chrome_settings = profile.get_settings(BrowserName.CHROME)

        # Should have extension management policies
        assert any("Extension" in key for key in chrome_settings.keys())

    def test_firefox_extension_security_policies(self):
        """Test Firefox extension_security policies."""
        from optimize_browsers.core.profiles import ProfileName, get_profile

        profile = get_profile(ProfileName.EXTENSION_SECURITY)
        firefox_settings = profile.get_settings(BrowserName.FIREFOX)

        # Should have ExtensionSettings
        assert "ExtensionSettings" in firefox_settings


class TestCLIIntegration:
    """Test CLI extension management options."""

    def test_profile_choice_includes_extension_security(self):
        """Test that CLI includes extension_security profile."""
        from optimize_browsers.cli import main

        # Get the apply command
        apply_cmd = None
        for cmd in main.commands.values():
            if cmd.name == "apply":
                apply_cmd = cmd
                break

        assert apply_cmd is not None

        # Find profile option
        profile_opt = None
        for param in apply_cmd.params:
            if param.name == "profile":
                profile_opt = param
                break

        assert profile_opt is not None
        assert "extension_security" in profile_opt.type.choices

    def test_extension_flags_exist(self):
        """Test that extension management flags exist."""
        from optimize_browsers.cli import main

        apply_cmd = None
        for cmd in main.commands.values():
            if cmd.name == "apply":
                apply_cmd = cmd
                break

        param_names = [p.name for p in apply_cmd.params]

        assert "force_install" in param_names
        assert "block_extensions" in param_names
        assert "allow_extensions" in param_names
        assert "block_all_extensions" in param_names
