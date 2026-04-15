"""Configuration module for Optimize-Browsers."""

from optimize_browsers.config.models import (
    AppConfig,
    BrowserDefinition,
    BrowserEngine,
    BrowserName,
    ProfileConfig,
    ProfileSettings,
)
from optimize_browsers.config.loader import load_config, load_profiles

__all__ = [
    "AppConfig",
    "BrowserDefinition",
    "BrowserEngine",
    "BrowserName",
    "ProfileConfig",
    "ProfileSettings",
    "load_config",
    "load_profiles",
]
