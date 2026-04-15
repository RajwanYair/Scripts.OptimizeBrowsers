"""
Platform adapter factory.

Automatically selects the correct adapter based on the current platform.
"""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from optimize_browsers.platforms.base import PlatformAdapter


def get_platform_adapter() -> "PlatformAdapter":
    """
    Get the appropriate platform adapter for the current OS.
    
    Returns:
        PlatformAdapter: The platform-specific adapter instance
        
    Raises:
        NotImplementedError: If the current platform is not supported
    """
    if sys.platform == "win32":
        from optimize_browsers.platforms.windows import WindowsAdapter
        return WindowsAdapter()
    
    elif sys.platform == "darwin":
        from optimize_browsers.platforms.macos import MacOSAdapter
        return MacOSAdapter()
    
    elif sys.platform.startswith("linux"):
        from optimize_browsers.platforms.linux import LinuxAdapter
        return LinuxAdapter()
    
    else:
        raise NotImplementedError(
            f"Platform '{sys.platform}' is not supported. "
            "Supported platforms: Windows, Linux, macOS"
        )


def get_platform_name() -> str:
    """Get a human-readable platform name."""
    if sys.platform == "win32":
        return "Windows"
    elif sys.platform == "darwin":
        return "macOS"
    elif sys.platform.startswith("linux"):
        return "Linux"
    else:
        return sys.platform
