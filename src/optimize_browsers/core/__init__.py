"""Core module for browser optimization."""

from optimize_browsers.core.optimizer import BrowserOptimizer
from optimize_browsers.core.profiles import Profile, ProfileName, get_profile

__all__ = [
    "BrowserOptimizer",
    "Profile",
    "ProfileName",
    "get_profile",
]
