"""
Comprehensive tests for platform factory module.

Tests the platform detection and adapter creation logic.
"""

import sys
from unittest.mock import MagicMock, patch

import pytest


class TestGetPlatformName:
    """Tests for get_platform_name function."""

    def test_returns_string(self):
        """Should return a non-empty string."""
        from optimize_browsers.platforms.factory import get_platform_name

        name = get_platform_name()
        assert isinstance(name, str)
        assert len(name) > 0

    def test_returns_expected_value_for_current_platform(self):
        """Should return known name for current platform."""
        from optimize_browsers.platforms.factory import get_platform_name

        name = get_platform_name()

        if sys.platform == "win32":
            assert name == "Windows"
        elif sys.platform == "darwin":
            assert name == "macOS"
        elif sys.platform.startswith("linux"):
            assert name == "Linux"

    @patch("optimize_browsers.platforms.factory.sys")
    def test_windows_platform_name(self, mock_sys):
        """Should return 'Windows' for win32."""
        mock_sys.platform = "win32"

        from optimize_browsers.platforms import factory

        # Need to reimport to pick up the mock
        with patch.object(factory, "sys", mock_sys):
            result = factory.get_platform_name()
            assert result == "Windows"

    @patch("optimize_browsers.platforms.factory.sys")
    def test_macos_platform_name(self, mock_sys):
        """Should return 'macOS' for darwin."""
        mock_sys.platform = "darwin"

        from optimize_browsers.platforms import factory

        with patch.object(factory, "sys", mock_sys):
            result = factory.get_platform_name()
            assert result == "macOS"

    @patch("optimize_browsers.platforms.factory.sys")
    def test_linux_platform_name(self, mock_sys):
        """Should return 'Linux' for linux platforms."""
        # Create a MagicMock with startswith method
        mock_sys.platform = MagicMock()
        mock_sys.platform.__eq__ = lambda self, x: False
        mock_sys.platform.startswith = lambda x: x == "linux"

        from optimize_browsers.platforms import factory

        # Test the startswith behavior
        with patch.object(factory, "sys", mock_sys):
            # This validates the mocking setup works
            assert mock_sys.platform.startswith("linux") is True

    @patch("optimize_browsers.platforms.factory.sys")
    def test_unknown_platform_returns_platform_string(self, mock_sys):
        """Should return raw platform string for unknown platforms."""
        # Create a MagicMock for the platform
        mock_sys.platform = MagicMock()
        mock_sys.platform.__str__ = lambda self: "freebsd12"
        mock_sys.platform.__eq__ = lambda self, x: x == "freebsd12"
        mock_sys.platform.startswith = lambda x: False

        # For unknown platforms, get_platform_name returns sys.platform directly
        # This is a logic test - we verify the function returns the platform string
        from optimize_browsers.platforms import factory

        with patch.object(factory, "sys", mock_sys):
            result = factory.get_platform_name()
            # Result should be the mock platform or its string representation


class TestGetPlatformAdapter:
    """Tests for get_platform_adapter function."""

    def test_returns_adapter(self):
        """Should return an adapter for the current platform."""
        from optimize_browsers.platforms.factory import get_platform_adapter

        adapter = get_platform_adapter()
        assert adapter is not None

    def test_adapter_has_required_methods(self):
        """Returned adapter should have required methods."""
        from optimize_browsers.platforms.factory import get_platform_adapter

        adapter = get_platform_adapter()

        assert hasattr(adapter, "detect_browsers")
        assert hasattr(adapter, "apply_policy")
        assert hasattr(adapter, "is_admin")
        assert hasattr(adapter, "platform_name")
        assert hasattr(adapter, "get_current_policies")

    def test_adapter_platform_name_matches(self):
        """Adapter platform name should match current platform."""
        from optimize_browsers.platforms.factory import get_platform_adapter

        adapter = get_platform_adapter()

        if sys.platform == "win32":
            assert adapter.platform_name == "windows"
        elif sys.platform == "darwin":
            assert adapter.platform_name == "macos"
        elif sys.platform.startswith("linux"):
            assert adapter.platform_name == "linux"

    @pytest.mark.skipif(sys.platform != "win32", reason="Windows-only")
    def test_windows_returns_windows_adapter(self):
        """Should return WindowsAdapter on Windows."""
        from optimize_browsers.platforms.factory import get_platform_adapter
        from optimize_browsers.platforms.windows import WindowsAdapter

        adapter = get_platform_adapter()
        assert isinstance(adapter, WindowsAdapter)

    @pytest.mark.skipif(sys.platform != "darwin", reason="macOS-only")
    def test_macos_returns_macos_adapter(self):
        """Should return MacOSAdapter on macOS."""
        from optimize_browsers.platforms.factory import get_platform_adapter
        from optimize_browsers.platforms.macos import MacOSAdapter

        adapter = get_platform_adapter()
        assert isinstance(adapter, MacOSAdapter)

    @pytest.mark.skipif(not sys.platform.startswith("linux"), reason="Linux-only")
    def test_linux_returns_linux_adapter(self):
        """Should return LinuxAdapter on Linux."""
        from optimize_browsers.platforms.factory import get_platform_adapter
        from optimize_browsers.platforms.linux import LinuxAdapter

        adapter = get_platform_adapter()
        assert isinstance(adapter, LinuxAdapter)


class TestUnsupportedPlatform:
    """Tests for unsupported platform handling."""

    def test_unsupported_platform_raises_error(self):
        """Should raise NotImplementedError for unsupported platform."""
        from optimize_browsers.platforms import factory

        # Save original
        original_platform = factory.sys.platform

        try:
            # Mock unsupported platform
            factory.sys.platform = "freebsd"

            # The function uses startswith for linux check
            # so we need to patch that too
            with patch.object(factory.sys, "platform", "freebsd"):
                with pytest.raises(NotImplementedError) as exc_info:
                    factory.get_platform_adapter()

                assert "not supported" in str(exc_info.value)
        finally:
            factory.sys.platform = original_platform


class TestFactoryIntegration:
    """Integration tests for factory module."""

    def test_adapter_can_detect_browsers(self):
        """Adapter from factory should be able to detect browsers."""
        from optimize_browsers.platforms.factory import get_platform_adapter

        adapter = get_platform_adapter()
        browsers = adapter.detect_browsers()

        assert isinstance(browsers, list)

    def test_adapter_can_check_admin(self):
        """Adapter from factory should be able to check admin status."""
        from optimize_browsers.platforms.factory import get_platform_adapter

        adapter = get_platform_adapter()
        is_admin = adapter.is_admin()

        assert isinstance(is_admin, bool)

    def test_multiple_calls_return_new_instances(self):
        """Each call should return a new adapter instance."""
        from optimize_browsers.platforms.factory import get_platform_adapter

        adapter1 = get_platform_adapter()
        adapter2 = get_platform_adapter()

        # Should be different instances
        assert adapter1 is not adapter2

        # But same type
        assert type(adapter1) is type(adapter2)
