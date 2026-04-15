"""Platform adapters for cross-platform browser policy management."""

from optimize_browsers.platforms.base import (
    DetectedBrowser,
    PlatformAdapter,
    PolicyChange,
    PolicyLevel,
    PolicyScope,
    PolicySummary,
    PolicyType,
)
from optimize_browsers.platforms.factory import get_platform_adapter

__all__ = [
    "DetectedBrowser",
    "PlatformAdapter",
    "PolicyChange",
    "PolicyLevel",
    "PolicyScope",
    "PolicySummary",
    "PolicyType",
    "get_platform_adapter",
]
