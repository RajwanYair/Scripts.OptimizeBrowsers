"""
Tests for platform adapters.
"""

import pytest
from unittest.mock import MagicMock, patch
import sys

from optimize_browsers.platforms.base import (
    DetectedBrowser,
    PolicyChange,
    PolicyType,
)
from optimize_browsers.platforms.factory import get_platform_adapter, get_platform_name
from optimize_browsers.config.models import BrowserName


class TestPlatformFactory:
    """Tests for platform adapter factory."""
    
    def test_get_platform_name_returns_string(self):
        """Platform name should be a non-empty string."""
        name = get_platform_name()
        assert isinstance(name, str)
        assert len(name) > 0
    
    def test_get_platform_adapter_returns_adapter(self):
        """Factory should return a valid adapter for current platform."""
        adapter = get_platform_adapter()
        assert adapter is not None
        assert hasattr(adapter, 'detect_browsers')
        assert hasattr(adapter, 'apply_policy')
        assert hasattr(adapter, 'is_admin')
    
    def test_adapter_platform_name(self):
        """Adapter should report correct platform."""
        adapter = get_platform_adapter()
        assert adapter.platform_name in ('windows', 'linux', 'macos')


class TestDetectedBrowser:
    """Tests for DetectedBrowser dataclass."""
    
    def test_detected_browser_creation(self):
        """Should create a DetectedBrowser instance."""
        browser = DetectedBrowser(
            name=BrowserName.CHROME,
            display_name="Google Chrome",
            version="120.0.0.0",
            executable_path="/usr/bin/chrome",
            is_running=False,
            has_policies=False,
            engine="Chromium",
        )
        
        assert browser.name == BrowserName.CHROME
        assert browser.display_name == "Google Chrome"
        assert browser.version == "120.0.0.0"
        assert browser.engine == "Chromium"


class TestPolicyChange:
    """Tests for PolicyChange dataclass."""
    
    def test_policy_change_creation(self):
        """Should create a PolicyChange instance."""
        change = PolicyChange(
            browser=BrowserName.EDGE,
            key="HardwareAccelerationModeEnabled",
            value=1,
            value_type=PolicyType.DWORD,
            path="HKLM:\\SOFTWARE\\Policies\\Microsoft\\Edge",
        )
        
        assert change.browser == BrowserName.EDGE
        assert change.key == "HardwareAccelerationModeEnabled"
        assert change.value == 1
        assert change.applied is False
        assert change.dry_run is False
    
    def test_policy_change_dry_run(self):
        """Dry run flag should be set correctly."""
        change = PolicyChange(
            browser=BrowserName.CHROME,
            key="TestKey",
            value="TestValue",
            value_type=PolicyType.STRING,
            path="/test/path",
            dry_run=True,
        )
        
        assert change.dry_run is True


class TestPolicyType:
    """Tests for PolicyType enum."""
    
    def test_policy_types_exist(self):
        """All expected policy types should exist."""
        assert PolicyType.DWORD.value == "dword"
        assert PolicyType.STRING.value == "string"
        assert PolicyType.BOOL.value == "bool"
        assert PolicyType.LIST.value == "list"
        assert PolicyType.DICT.value == "dict"


@pytest.mark.skipif(sys.platform != "win32", reason="Windows-only test")
class TestWindowsAdapter:
    """Tests for Windows platform adapter."""
    
    def test_windows_adapter_import(self):
        """Windows adapter should be importable on Windows."""
        from optimize_browsers.platforms.windows import WindowsAdapter
        adapter = WindowsAdapter()
        assert adapter.platform_name == "windows"
    
    def test_is_admin_returns_bool(self):
        """is_admin should return a boolean."""
        from optimize_browsers.platforms.windows import WindowsAdapter
        adapter = WindowsAdapter()
        result = adapter.is_admin()
        assert isinstance(result, bool)


@pytest.mark.skipif(sys.platform != "linux", reason="Linux-only test")
class TestLinuxAdapter:
    """Tests for Linux platform adapter."""
    
    def test_linux_adapter_import(self):
        """Linux adapter should be importable on Linux."""
        from optimize_browsers.platforms.linux import LinuxAdapter
        adapter = LinuxAdapter()
        assert adapter.platform_name == "linux"
    
    def test_is_admin_returns_bool(self):
        """is_admin should return a boolean."""
        from optimize_browsers.platforms.linux import LinuxAdapter
        adapter = LinuxAdapter()
        result = adapter.is_admin()
        assert isinstance(result, bool)


@pytest.mark.skipif(sys.platform != "darwin", reason="macOS-only test")
class TestMacOSAdapter:
    """Tests for macOS platform adapter."""
    
    def test_macos_adapter_import(self):
        """macOS adapter should be importable on macOS."""
        from optimize_browsers.platforms.macos import MacOSAdapter
        adapter = MacOSAdapter()
        assert adapter.platform_name == "macos"
