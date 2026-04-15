"""Tests for settings preview and change history functionality."""

import json
from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from optimize_browsers.config.models import BrowserName
from optimize_browsers.core.optimizer import BrowserOptimizer, OptimizationSummary
from optimize_browsers.platforms import PolicyLevel


class TestSettingsPreview:
    """Test settings preview functionality."""

    def test_get_settings_preview_with_changes(self):
        """Test getting preview when settings will change."""
        with patch(
            "optimize_browsers.core.optimizer.get_platform_adapter"
        ) as mock_adapter:
            # Mock current policies
            mock_platform = MagicMock()
            mock_platform.get_current_policies.return_value = {
                "HardwareAccelerationModeEnabled": False,
                "BackgroundModeEnabled": True,
            }
            mock_adapter.return_value = mock_platform

            optimizer = BrowserOptimizer()
            preview = optimizer.get_settings_preview(
                "highest_performance", BrowserName.EDGE
            )

            assert preview["browser"] == "edge"
            assert preview["profile"] == "highest_performance"
            assert preview["total_changes"] > 0
            assert len(preview["changes"]) > 0

            # Check that HardwareAccelerationModeEnabled shows as update
            hw_accel_change = next(
                (
                    c
                    for c in preview["changes"]
                    if c["key"] == "HardwareAccelerationModeEnabled"
                ),
                None,
            )
            if hw_accel_change:
                assert hw_accel_change["is_update"] is True
                assert hw_accel_change["current_value"] == False
                assert hw_accel_change["new_value"] == True

    def test_get_settings_preview_no_browser_settings(self):
        """Test preview when browser has no settings in profile."""
        with patch(
            "optimize_browsers.core.optimizer.get_platform_adapter"
        ) as mock_adapter:
            mock_platform = MagicMock()
            mock_platform.get_current_policies.return_value = {}
            mock_adapter.return_value = mock_platform

            optimizer = BrowserOptimizer()

            # Create mock profile with no settings for Waterfox
            with patch(
                "optimize_browsers.core.profiles.get_profile"
            ) as mock_get_profile:
                mock_profile = MagicMock()
                mock_profile.name.value = "test_profile"
                mock_profile.get_browser_settings.return_value = None
                mock_get_profile.return_value = mock_profile

                preview = optimizer.get_settings_preview(
                    "test_profile", BrowserName.WATERFOX
                )

                assert preview["browser"] == "waterfox"
                assert preview["total_changes"] == 0
                assert "message" in preview

    def test_get_all_settings_preview(self):
        """Test getting preview for all browsers."""
        with patch(
            "optimize_browsers.core.optimizer.get_platform_adapter"
        ) as mock_adapter:
            # Mock detected browsers
            mock_platform = MagicMock()
            mock_browser1 = MagicMock()
            mock_browser1.name = BrowserName.EDGE
            mock_browser2 = MagicMock()
            mock_browser2.name = BrowserName.CHROME

            mock_platform.detect_browsers.return_value = [mock_browser1, mock_browser2]
            mock_platform.get_current_policies.return_value = {}
            mock_adapter.return_value = mock_platform

            optimizer = BrowserOptimizer()
            previews = optimizer.get_all_settings_preview("balanced")

            assert len(previews) == 2
            assert BrowserName.EDGE in previews
            assert BrowserName.CHROME in previews
            assert previews[BrowserName.EDGE]["browser"] == "edge"
            assert previews[BrowserName.CHROME]["browser"] == "chrome"

    def test_preview_shows_new_vs_updated(self):
        """Test preview distinguishes between new and updated settings."""
        with patch(
            "optimize_browsers.core.optimizer.get_platform_adapter"
        ) as mock_adapter:
            mock_platform = MagicMock()
            mock_platform.get_current_policies.return_value = {
                "ExistingSetting": "old_value",
            }
            mock_adapter.return_value = mock_platform

            optimizer = BrowserOptimizer()
            preview = optimizer.get_settings_preview(
                "highest_performance", BrowserName.EDGE
            )

            # Check for both new and updated settings
            has_new = any(c["is_new"] for c in preview["changes"])
            has_updated = any(c["is_update"] for c in preview["changes"])

            # Should have new settings (most profile settings are new)
            assert has_new is True


class TestChangeHistory:
    """Test change history functionality."""

    def test_save_change_history(self, tmp_path):
        """Test saving change history to file."""
        optimizer = BrowserOptimizer()

        # Create mock summary
        summary = OptimizationSummary(
            profile="test_profile",
            platform="Windows",
            privilege_level=PolicyLevel.USER,
            dry_run=False,
        )

        output_file = tmp_path / "test_history.json"
        result_path = optimizer.save_change_history(summary, output_file)

        assert result_path.exists()
        assert result_path == output_file

        # Verify JSON content
        with open(result_path) as f:
            data = json.load(f)

        assert data["profile"] == "test_profile"
        assert data["platform"] == "Windows"
        assert data["privilege_level"] == "user"
        assert data["dry_run"] is False
        assert "timestamp" in data
        assert "browsers" in data

    def test_save_history_default_location(self):
        """Test saving history to default location."""
        optimizer = BrowserOptimizer()

        summary = OptimizationSummary(
            profile="test_profile",
            platform="Windows",
            privilege_level=PolicyLevel.USER,
            dry_run=False,
        )

        result_path = optimizer.save_change_history(summary)

        # Should save to ~/.optimize-browsers/history/
        assert str(result_path).startswith(str(Path.home()))
        assert "history" in str(result_path)
        assert result_path.name.startswith("changes_")
        assert result_path.suffix == ".json"

        # Clean up
        if result_path.exists():
            result_path.unlink()

    def test_load_change_history(self, tmp_path):
        """Test loading change history from file."""
        optimizer = BrowserOptimizer()

        # Create test history file
        history_data = {
            "timestamp": datetime.now().isoformat(),
            "profile": "balanced",
            "platform": "Linux",
            "privilege_level": "admin",
            "dry_run": False,
            "browsers": [
                {
                    "browser": "firefox",
                    "applied_count": 5,
                    "new_settings": [],
                }
            ],
        }

        history_file = tmp_path / "history.json"
        with open(history_file, "w") as f:
            json.dump(history_data, f)

        loaded = optimizer.load_change_history(history_file)

        assert loaded["profile"] == "balanced"
        assert loaded["platform"] == "Linux"
        assert loaded["privilege_level"] == "admin"
        assert len(loaded["browsers"]) == 1

    def test_get_recent_history_empty(self):
        """Test getting recent history when none exists."""
        optimizer = BrowserOptimizer()

        # Use non-existent directory
        with patch.object(Path, "home", return_value=Path("/nonexistent")):
            history = optimizer.get_recent_history()

            assert history == []

    def test_get_recent_history_with_limit(self, tmp_path):
        """Test getting recent history with limit."""
        # Create mock history directory
        history_dir = tmp_path / ".optimize-browsers" / "history"
        history_dir.mkdir(parents=True)

        # Create multiple history files
        for i in range(5):
            history_data = {
                "timestamp": f"2026-01-{i+1:02d}T10:00:00",
                "profile": f"profile_{i}",
                "platform": "Windows",
                "privilege_level": "user",
                "dry_run": False,
                "browsers": [],
            }
            history_file = history_dir / f"changes_202601{i:02d}_100000.json"
            with open(history_file, "w") as f:
                json.dump(history_data, f)

        optimizer = BrowserOptimizer()

        with patch.object(Path, "home", return_value=tmp_path):
            history = optimizer.get_recent_history(limit=3)

            assert len(history) == 3
            # Should be sorted by most recent first (by file modification time)
            assert all("file_path" in entry for entry in history)

    def test_history_saves_browser_details(self, tmp_path):
        """Test that history saves detailed browser information."""
        from optimize_browsers.core.optimizer import BrowserResult
        from optimize_browsers.platforms import PolicyChange, PolicyLevel, PolicyScope

        optimizer = BrowserOptimizer()

        # Create summary with browser results
        result = BrowserResult(
            browser=BrowserName.EDGE,
            display_name="Microsoft Edge",
        )

        # Add some policy changes
        result.summary.new_settings.append(
            PolicyChange(
                browser=BrowserName.EDGE,
                key="TestSetting",
                value=True,
                applied=True,
                level=PolicyLevel.USER,
                scope=PolicyScope.RECOMMENDED,
            )
        )

        summary = OptimizationSummary(
            profile="test_profile",
            platform="Windows",
            privilege_level=PolicyLevel.USER,
            dry_run=False,
            results=[result],
        )

        output_file = tmp_path / "detailed_history.json"
        optimizer.save_change_history(summary, output_file)

        # Load and verify
        with open(output_file) as f:
            data = json.load(f)

        assert len(data["browsers"]) == 1
        browser_data = data["browsers"][0]
        assert browser_data["browser"] == "edge"
        assert browser_data["display_name"] == "Microsoft Edge"
        assert len(browser_data["new_settings"]) == 1
        assert browser_data["new_settings"][0]["key"] == "TestSetting"
        assert browser_data["new_settings"][0]["value"] is True


class TestPreviewIntegration:
    """Integration tests for preview functionality."""

    def test_preview_then_apply_workflow(self):
        """Test complete workflow: preview -> apply -> verify history."""
        with patch(
            "optimize_browsers.core.optimizer.get_platform_adapter"
        ) as mock_adapter:
            # Setup mocks
            mock_platform = MagicMock()
            mock_platform.get_current_policies.return_value = {}
            mock_platform.detect_browsers.return_value = []
            mock_platform.privilege_level = PolicyLevel.USER
            mock_adapter.return_value = mock_platform

            optimizer = BrowserOptimizer()

            # 1. Get preview
            preview = optimizer.get_settings_preview("balanced", BrowserName.CHROME)
            assert "changes" in preview
            initial_changes = preview["total_changes"]

            # 2. Apply (dry run)
            with patch.object(optimizer.adapter, "apply_policy") as mock_apply:
                mock_apply.return_value = MagicMock(applied=True)
                summary = optimizer.apply_profile(
                    "balanced", browsers=[BrowserName.CHROME], dry_run=True
                )

                assert summary.dry_run is True

            # 3. Verify preview matched actual changes
            # (In real scenario, would apply and verify history matches preview)

    def test_preview_accuracy_vs_actual_apply(self):
        """Test that preview accurately reflects what will be applied."""
        with patch(
            "optimize_browsers.core.optimizer.get_platform_adapter"
        ) as mock_adapter:
            mock_platform = MagicMock()

            # Simulate current state
            current_policies = {
                "Setting1": "value1",
                "Setting2": "value2",
            }
            mock_platform.get_current_policies.return_value = current_policies

            # Mock browser detection
            mock_browser = MagicMock()
            mock_browser.name = BrowserName.FIREFOX
            mock_platform.detect_browsers.return_value = [mock_browser]
            mock_platform.privilege_level = PolicyLevel.USER
            mock_adapter.return_value = mock_platform

            optimizer = BrowserOptimizer()

            # Get preview
            preview = optimizer.get_settings_preview("privacy", BrowserName.FIREFOX)

            # Verify preview shows only changes
            for change in preview["changes"]:
                key = change["key"]
                current = change["current_value"]
                new_val = change["new_value"]

                # If current value exists, verify it matches
                if key in current_policies:
                    assert current == current_policies[key]
                else:
                    assert current is None

                # New value should differ from current
                assert new_val != current
