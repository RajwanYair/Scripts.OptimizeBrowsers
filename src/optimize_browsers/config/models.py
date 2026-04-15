"""
Pydantic configuration models for Optimize-Browsers.

Provides type-safe, validated configuration with sensible defaults.
"""

from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class BrowserEngine(str, Enum):
    """Browser rendering engine types."""

    CHROMIUM = "chromium"
    GECKO = "gecko"


class BrowserName(str, Enum):
    """Supported browser names."""

    EDGE = "edge"
    CHROME = "chrome"
    FIREFOX = "firefox"
    BRAVE = "brave"
    OPERA = "opera"
    OPERA_GX = "opera_gx"
    VIVALDI = "vivaldi"
    ARC = "arc"
    WATERFOX = "waterfox"
    CHROMIUM = "chromium"


class BrowserDefinition(BaseModel):
    """Definition of a browser for detection and optimization."""

    model_config = ConfigDict(frozen=True)

    name: BrowserName
    display_name: str
    engine: BrowserEngine
    process_name: str

    # Platform-specific paths (resolved at runtime)
    executable_paths: list[str] = Field(default_factory=list)
    policy_path: str | None = None
    profile_path: str | None = None


class ProfileSettings(BaseModel):
    """Settings for a single browser within a profile."""

    # Common Chromium settings
    hardware_acceleration: bool = True
    background_mode: bool = True
    network_prediction: int = 0  # 0=always, 1=wifi-only, 2=never
    tab_discarding: bool = True

    # Edge-specific
    sleeping_tabs: bool = True
    sleeping_tabs_timeout: int = 900  # seconds
    startup_boost: bool = True
    efficiency_mode: int = 4  # 0-4, 4=balanced savings

    # Firefox/Gecko-specific
    disable_telemetry: bool = True
    tracking_protection: bool = True
    hardware_acceleration_gecko: bool = True

    # Additional settings as key-value pairs
    extra_settings: dict[str, Any] = Field(default_factory=dict)


class ProfileConfig(BaseModel):
    """Configuration for an optimization profile."""

    name: str
    description: str
    extends: str | None = None  # Inherit from another profile
    settings: dict[BrowserName, ProfileSettings] = Field(default_factory=dict)

    # Override settings for specific browsers
    overrides: dict[str, dict[str, Any]] = Field(default_factory=dict)

    # Exceptions (keep-awake URLs per browser)
    exceptions: dict[str, dict[str, list[str]]] = Field(default_factory=dict)

    # Global settings that apply to all browsers
    global_settings: ProfileSettings = Field(default_factory=ProfileSettings)


class CustomProfile(BaseModel):
    """Custom user-defined profile with inheritance support."""

    name: str
    extends: str  # Base profile to inherit from
    description: str

    # Overrides for specific settings
    overrides: dict[str, dict[str, Any]] = Field(default_factory=dict)

    # Browser-specific exceptions
    exceptions: dict[str, dict[str, list[str]]] = Field(default_factory=dict)


class ExtensionSettings(BaseModel):
    """Extension management configuration."""

    block_all_extensions: bool = False
    force_install: list[str] = Field(default_factory=list)
    blocked: list[str] = Field(default_factory=list)


class DownloadSettings(BaseModel):
    """Download restriction configuration."""

    allowed_types: list[str] = Field(default_factory=list)
    default_location: Path | None = None
    prompt_for_download: bool = True


class DeploymentSettings(BaseModel):
    """Policy deployment configuration."""

    prefer_admin: bool = True
    skip_on_error: bool = True
    backup_before_apply: bool = True
    backup_location: Path = Field(default=Path("~/.config/optimize-browsers/backups"))


class AppConfig(BaseModel):
    """Main application configuration."""

    model_config = ConfigDict(extra="ignore")

    # General settings
    dry_run: bool = False
    verbose: bool = False
    log_file: Path | None = None

    # Browser settings
    enabled_browsers: list[BrowserName] = Field(
        default_factory=lambda: list(BrowserName)
    )
    disabled_browsers: list[BrowserName] = Field(default_factory=list)

    # Keep-awake URLs (exempt from sleeping tabs)
    keep_awake_urls: list[str] = Field(default_factory=list)

    # Extension management
    extensions: ExtensionSettings = Field(default_factory=ExtensionSettings)

    # Download restrictions
    downloads: DownloadSettings = Field(default_factory=DownloadSettings)

    # Deployment options
    deployment: DeploymentSettings = Field(default_factory=DeploymentSettings)

    # Profile
    default_profile: str = "highest_performance"

    # Custom profiles
    custom_profiles: dict[str, CustomProfile] = Field(default_factory=dict)
