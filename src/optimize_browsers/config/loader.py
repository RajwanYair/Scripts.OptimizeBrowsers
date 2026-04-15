"""
Configuration loader for Optimize-Browsers.

Loads and merges configuration from:
1. Built-in defaults
2. System-wide config (/etc/optimize-browsers/ on Linux)
3. User config (~/.config/optimize-browsers/)
4. Project config (./config/)
5. Environment variables
6. Command-line arguments
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml
from platformdirs import site_config_dir, user_config_dir

from optimize_browsers.config.models import (
    AppConfig,
    CustomProfile,
    DeploymentSettings,
    DownloadSettings,
    ExtensionSettings,
    ProfileConfig,
)


def get_config_paths() -> list[Path]:
    """Get list of configuration paths in priority order (lowest first)."""
    paths = []

    # System-wide config (Linux/macOS)
    if os.name != "nt":
        system_config = Path(site_config_dir("optimize-browsers"))
        if system_config.exists():
            paths.append(system_config)

    # User config
    user_config = Path(user_config_dir("optimize-browsers"))
    if user_config.exists():
        paths.append(user_config)

    # Project config (current directory)
    project_config = Path.cwd() / "config"
    if project_config.exists():
        paths.append(project_config)

    return paths


def load_yaml_file(path: Path) -> dict[str, Any]:
    """Load a YAML file safely."""
    if not path.exists():
        return {}

    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
        return data if isinstance(data, dict) else {}


def merge_dicts(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """Deep merge two dictionaries."""
    result = base.copy()

    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_dicts(result[key], value)
        else:
            result[key] = value

    return result


def load_config(config_file: Path | None = None) -> AppConfig:
    """
    Load application configuration from all sources.

    Priority (highest wins):
    1. Explicit config file (if provided)
    2. Environment variables
    3. Project config
    4. User config
    5. System config
    6. Built-in defaults
    """
    config_data: dict[str, Any] = {}

    # Load from config paths
    for config_path in get_config_paths():
        default_file = config_path / "default.yaml"
        config_data = merge_dicts(config_data, load_yaml_file(default_file))

    # Load explicit config file
    if config_file and config_file.exists():
        config_data = merge_dicts(config_data, load_yaml_file(config_file))

    # Override with environment variables
    env_overrides = load_env_config()
    config_data = merge_dicts(config_data, env_overrides)

    return AppConfig(**config_data)


def load_env_config() -> dict[str, Any]:
    """Load configuration from environment variables."""
    config: dict[str, Any] = {}

    # OB_DRY_RUN
    if os.environ.get("OB_DRY_RUN", "").lower() in ("1", "true", "yes"):
        config["dry_run"] = True

    # OB_VERBOSE
    if os.environ.get("OB_VERBOSE", "").lower() in ("1", "true", "yes"):
        config["verbose"] = True

    # OB_PROFILE
    if profile := os.environ.get("OB_PROFILE"):
        config["default_profile"] = profile

    # OB_KEEP_AWAKE_URLS (comma-separated)
    if urls := os.environ.get("OB_KEEP_AWAKE_URLS"):
        config["keep_awake_urls"] = [u.strip() for u in urls.split(",")]

    return config


def load_profiles(profiles_file: Path | None = None) -> dict[str, ProfileConfig]:
    """Load optimization profiles from configuration."""
    profiles_data: dict[str, Any] = {}

    # Load from config paths
    for config_path in get_config_paths():
        profiles_path = config_path / "profiles.yaml"
        if profiles_path.exists():
            profiles_data = merge_dicts(profiles_data, load_yaml_file(profiles_path))

    # Load explicit profiles file
    if profiles_file and profiles_file.exists():
        profiles_data = merge_dicts(profiles_data, load_yaml_file(profiles_file))

    # Parse into ProfileConfig objects
    profiles = {}
    for name, data in profiles_data.get("profiles", {}).items():
        if isinstance(data, dict):
            profiles[name] = ProfileConfig(name=name, **data)

    return profiles


def load_custom_config(config_file: Path) -> dict[str, Any]:
    """
    Load a custom configuration file with profile inheritance support.

    Args:
        config_file: Path to the custom YAML configuration file

    Returns:
        Dictionary containing parsed configuration with resolved profiles
    """
    if not config_file.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_file}")

    config_data = load_yaml_file(config_file)

    # Resolve custom profiles with inheritance
    if "profiles" in config_data:
        config_data["profiles"] = resolve_profile_inheritance(config_data["profiles"])

    return config_data


def resolve_profile_inheritance(profiles: dict[str, Any]) -> dict[str, Any]:
    """
    Resolve profile inheritance chains.

    A profile can extend another profile using the 'extends' key.
    Settings from the base profile are merged with overrides.

    Args:
        profiles: Dictionary of profile definitions

    Returns:
        Dictionary of resolved profiles with inheritance applied
    """
    from optimize_browsers.core.profiles import ProfileName, get_profile

    resolved = {}

    for name, profile_data in profiles.items():
        if not isinstance(profile_data, dict):
            resolved[name] = profile_data
            continue

        # Check if this profile extends another
        extends = profile_data.get("extends")
        if not extends:
            resolved[name] = profile_data
            continue

        # Get base profile (from built-in profiles)
        try:
            base_profile = get_profile(extends)
            base_settings = {
                "description": profile_data.get(
                    "description",
                    f"Custom profile extending {extends}",
                ),
                "overrides": profile_data.get("overrides", {}),
                "exceptions": profile_data.get("exceptions", {}),
                "extends": extends,
            }
            resolved[name] = base_settings
        except (ValueError, KeyError):
            # Base profile not found, try custom profiles
            if extends in profiles:
                # Recursively resolve the base profile first
                if extends not in resolved:
                    resolved[extends] = resolve_profile_inheritance(
                        {extends: profiles[extends]}
                    )[extends]

                # Merge with base
                base_data = resolved[extends].copy()

                # Merge overrides
                if "overrides" in profile_data:
                    base_overrides = base_data.get("overrides", {})
                    base_data["overrides"] = merge_dicts(
                        base_overrides,
                        profile_data["overrides"],
                    )

                # Merge exceptions
                if "exceptions" in profile_data:
                    base_exceptions = base_data.get("exceptions", {})
                    base_data["exceptions"] = merge_dicts(
                        base_exceptions,
                        profile_data["exceptions"],
                    )

                base_data["description"] = profile_data.get(
                    "description",
                    base_data.get("description", "Custom profile"),
                )

                resolved[name] = base_data
            else:
                # Base not found, use profile as-is
                resolved[name] = profile_data

    return resolved


def apply_custom_config_to_optimizer(
    optimizer: Any,
    config_data: dict[str, Any],
) -> None:
    """
    Apply custom configuration settings to the optimizer.

    Args:
        optimizer: BrowserOptimizer instance
        config_data: Parsed configuration data
    """
    # Apply keep-awake URLs from settings section
    if "settings" in config_data:
        settings = config_data["settings"]
        if "keep_awake_urls" in settings:
            # Extend, don't replace
            for url in settings["keep_awake_urls"]:
                if url not in optimizer.keep_awake_urls:
                    optimizer.keep_awake_urls.append(url)

    # Apply global keep-awake URLs
    if "keep_awake_urls" in config_data:
        for url in config_data["keep_awake_urls"]:
            if url not in optimizer.keep_awake_urls:
                optimizer.keep_awake_urls.append(url)
