"""
Tests for custom configuration file loading and profile inheritance.
"""

from pathlib import Path
from textwrap import dedent

import pytest
import yaml


class TestCustomConfigLoading:
    """Tests for loading custom configuration files."""

    def test_load_custom_config_file_exists(self, tmp_path):
        """Should load a valid custom config file."""
        from optimize_browsers.config.loader import load_custom_config

        config_file = tmp_path / "custom.yaml"
        config_data = {
            "profiles": {
                "my_profile": {
                    "extends": "balanced",
                    "description": "My custom profile",
                    "overrides": {"chromium": {"SleepingTabsTimeout": 1800}},
                }
            }
        }

        with open(config_file, "w") as f:
            yaml.dump(config_data, f)

        result = load_custom_config(config_file)

        assert "profiles" in result
        assert "my_profile" in result["profiles"]
        assert result["profiles"]["my_profile"]["extends"] == "balanced"

    def test_load_custom_config_file_not_found(self):
        """Should raise FileNotFoundError for missing config."""
        from optimize_browsers.config.loader import load_custom_config

        with pytest.raises(FileNotFoundError):
            load_custom_config(Path("/nonexistent/config.yaml"))

    def test_load_custom_config_with_settings(self, tmp_path):
        """Should load custom config with global settings."""
        from optimize_browsers.config.loader import load_custom_config

        config_file = tmp_path / "custom.yaml"
        config_data = {
            "settings": {
                "keep_awake_urls": ["localhost:*", "*.example.com"],
                "extensions": {"block_all_extensions": False},
            }
        }

        with open(config_file, "w") as f:
            yaml.dump(config_data, f)

        result = load_custom_config(config_file)

        assert "settings" in result
        assert result["settings"]["keep_awake_urls"] == ["localhost:*", "*.example.com"]


class TestProfileInheritance:
    """Tests for profile inheritance resolution."""

    def test_resolve_simple_inheritance(self, tmp_path):
        """Should resolve profile extending built-in profile."""
        from optimize_browsers.config.loader import resolve_profile_inheritance

        profiles = {
            "my_profile": {
                "extends": "balanced",
                "description": "Custom balanced profile",
                "overrides": {"chromium": {"SleepingTabsTimeout": 1800}},
            }
        }

        result = resolve_profile_inheritance(profiles)

        assert "my_profile" in result
        assert result["my_profile"]["extends"] == "balanced"
        assert "overrides" in result["my_profile"]

    def test_resolve_no_inheritance(self, tmp_path):
        """Should handle profile without inheritance."""
        from optimize_browsers.config.loader import resolve_profile_inheritance

        profiles = {
            "standalone": {
                "description": "Standalone profile",
                "overrides": {"chromium": {"HardwareAccelerationModeEnabled": 1}},
            }
        }

        result = resolve_profile_inheritance(profiles)

        assert "standalone" in result
        assert "extends" not in result["standalone"]

    def test_resolve_chain_inheritance(self, tmp_path):
        """Should resolve inheritance chain (custom extends custom)."""
        from optimize_browsers.config.loader import resolve_profile_inheritance

        profiles = {
            "base_custom": {
                "extends": "balanced",
                "description": "Base custom",
                "overrides": {"chromium": {"SleepingTabsTimeout": 1800}},
            },
            "extended_custom": {
                "extends": "base_custom",
                "description": "Extended custom",
                "overrides": {"chromium": {"NetworkPredictionOptions": 2}},
            },
        }

        result = resolve_profile_inheritance(profiles)

        assert "extended_custom" in result
        # Should have both base and extended overrides merged
        assert "chromium" in result["extended_custom"]["overrides"]

    def test_resolve_inheritance_base_not_found(self, tmp_path):
        """Should handle missing base profile gracefully."""
        from optimize_browsers.config.loader import resolve_profile_inheritance

        profiles = {
            "my_profile": {
                "extends": "nonexistent",
                "description": "Profile with bad base",
            }
        }

        result = resolve_profile_inheritance(profiles)

        # Should return profile as-is when base not found
        assert "my_profile" in result

    def test_resolve_inheritance_with_exceptions(self, tmp_path):
        """Should merge exceptions from base profile."""
        from optimize_browsers.config.loader import resolve_profile_inheritance

        profiles = {
            "base": {
                "extends": "balanced",
                "description": "Base",
                "exceptions": {"all": {"keep_awake": ["localhost:*"]}},
            },
            "extended": {
                "extends": "base",
                "description": "Extended",
                "exceptions": {"edge": {"keep_awake": ["teams.microsoft.com"]}},
            },
        }

        result = resolve_profile_inheritance(profiles)

        assert "extended" in result
        assert "exceptions" in result["extended"]


class TestConfigModels:
    """Tests for configuration data models."""

    def test_custom_profile_model(self):
        """Should create CustomProfile instance."""
        from optimize_browsers.config.models import CustomProfile

        profile = CustomProfile(
            name="my_profile",
            extends="balanced",
            description="My custom profile",
            overrides={"chromium": {"SleepingTabsTimeout": 1800}},
        )

        assert profile.name == "my_profile"
        assert profile.extends == "balanced"
        assert "chromium" in profile.overrides

    def test_extension_settings_model(self):
        """Should create ExtensionSettings instance."""
        from optimize_browsers.config.models import ExtensionSettings

        settings = ExtensionSettings(
            block_all_extensions=False,
            force_install=["ext-id-1", "ext-id-2"],
            blocked=["bad-ext-id"],
        )

        assert settings.block_all_extensions is False
        assert len(settings.force_install) == 2
        assert "bad-ext-id" in settings.blocked

    def test_download_settings_model(self):
        """Should create DownloadSettings instance."""
        from optimize_browsers.config.models import DownloadSettings

        settings = DownloadSettings(
            allowed_types=["pdf", "docx"],
            default_location=Path("~/Downloads"),
            prompt_for_download=True,
        )

        assert "pdf" in settings.allowed_types
        assert settings.prompt_for_download is True

    def test_deployment_settings_model(self):
        """Should create DeploymentSettings instance."""
        from optimize_browsers.config.models import DeploymentSettings

        settings = DeploymentSettings(
            prefer_admin=True,
            skip_on_error=True,
            backup_before_apply=True,
        )

        assert settings.prefer_admin is True
        assert settings.skip_on_error is True
        assert settings.backup_before_apply is True

    def test_app_config_with_custom_profiles(self):
        """Should create AppConfig with custom profiles."""
        from optimize_browsers.config.models import AppConfig, CustomProfile

        custom = CustomProfile(
            name="my_profile",
            extends="balanced",
            description="Custom",
        )

        config = AppConfig(
            default_profile="my_profile",
            custom_profiles={"my_profile": custom},
        )

        assert config.default_profile == "my_profile"
        assert "my_profile" in config.custom_profiles


class TestConfigIntegration:
    """Integration tests for custom configuration."""

    def test_load_and_apply_custom_config(self, tmp_path):
        """Should load custom config and apply to optimizer."""
        from optimize_browsers.config.loader import (
            apply_custom_config_to_optimizer,
            load_custom_config,
        )
        from optimize_browsers.core.optimizer import BrowserOptimizer

        config_file = tmp_path / "custom.yaml"
        config_data = {
            "settings": {
                "keep_awake_urls": ["localhost:3000", "localhost:8080"],
            }
        }

        with open(config_file, "w") as f:
            yaml.dump(config_data, f)

        optimizer = BrowserOptimizer()
        custom_config = load_custom_config(config_file)
        apply_custom_config_to_optimizer(optimizer, custom_config)

        assert "localhost:3000" in optimizer.keep_awake_urls
        assert "localhost:8080" in optimizer.keep_awake_urls

    def test_custom_config_example_file_valid(self):
        """Should validate the example custom config file."""
        example_file = Path("config/custom-example.yaml")

        if not example_file.exists():
            pytest.skip("Example config file not found")

        with open(example_file, "r") as f:
            data = yaml.safe_load(f)

        # Should have profiles section
        assert "profiles" in data

        # Should have example profiles
        assert any(
            profile_name in data["profiles"]
            for profile_name in ["my_custom", "developer", "gaming"]
        )

    def test_merge_keep_awake_urls(self, tmp_path):
        """Should merge keep-awake URLs from config and CLI."""
        from optimize_browsers.config.loader import (
            apply_custom_config_to_optimizer,
            load_custom_config,
        )
        from optimize_browsers.core.optimizer import BrowserOptimizer

        config_file = tmp_path / "custom.yaml"
        config_data = {
            "settings": {"keep_awake_urls": ["localhost:*"]},
            "keep_awake_urls": ["*.example.com"],
        }

        with open(config_file, "w") as f:
            yaml.dump(config_data, f)

        # CLI keep-awake URLs
        optimizer = BrowserOptimizer(keep_awake_urls=["github.com"])

        custom_config = load_custom_config(config_file)
        apply_custom_config_to_optimizer(optimizer, custom_config)

        # Should have all three sources
        assert "github.com" in optimizer.keep_awake_urls  # CLI
        assert "localhost:*" in optimizer.keep_awake_urls  # Config settings
        assert "*.example.com" in optimizer.keep_awake_urls  # Config root


class TestYAMLExamples:
    """Tests for YAML configuration examples."""

    def test_gaming_profile_example(self, tmp_path):
        """Should parse gaming profile example."""
        config_file = tmp_path / "gaming.yaml"
        config_yaml = dedent(
            """
            profiles:
              gaming_ultra:
                extends: highest_performance
                description: "Maximum performance for gaming"
                overrides:
                  chromium:
                    HardwareAccelerationModeEnabled: 1
                    AutoDiscardSleepingTabsEnabled: 0
                exceptions:
                  all:
                    keep_awake:
                      - "*.twitch.tv"
                      - "*.youtube.com"
        """
        )

        with open(config_file, "w") as f:
            f.write(config_yaml)

        from optimize_browsers.config.loader import load_custom_config

        config = load_custom_config(config_file)

        assert "profiles" in config
        assert "gaming_ultra" in config["profiles"]
        assert config["profiles"]["gaming_ultra"]["extends"] == "highest_performance"

    def test_developer_profile_example(self, tmp_path):
        """Should parse developer profile example."""
        config_file = tmp_path / "dev.yaml"
        config_yaml = dedent(
            """
            profiles:
              developer:
                extends: highest_performance
                description: "Optimized for development"
                overrides:
                  chromium:
                    SleepingTabsEnabled: 0
                exceptions:
                  all:
                    keep_awake:
                      - "localhost:*"
                      - "127.0.0.1:*"
                      - "github.com"
        """
        )

        with open(config_file, "w") as f:
            f.write(config_yaml)

        from optimize_browsers.config.loader import load_custom_config

        config = load_custom_config(config_file)

        assert "profiles" in config
        assert "developer" in config["profiles"]
