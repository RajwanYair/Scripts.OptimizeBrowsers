"""
Tests for backup and restore functionality.

Tests cover:
- Creating backups with metadata
- Restoring from backups
- Listing available backups
- Deleting backups
- Backup/restore workflows
"""

import json
from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from optimize_browsers.config.models import BrowserName
from optimize_browsers.core.optimizer import BrowserOptimizer, OptimizationSummary
from optimize_browsers.platforms import (
    DetectedBrowser,
    PolicyChange,
    PolicyLevel,
    PolicyType,
)


@pytest.fixture
def temp_backup_dir(tmp_path):
    """Create a temporary backup directory."""
    backup_dir = tmp_path / ".optimize-browsers" / "backups"
    backup_dir.mkdir(parents=True)
    return backup_dir


@pytest.fixture
def mock_optimizer(temp_backup_dir):
    """Create a BrowserOptimizer with mocked platform adapter."""
    with patch("optimize_browsers.core.optimizer.get_platform_adapter") as mock_factory:
        mock_adapter = MagicMock()
        # Mock home directory to use temp path
        mock_adapter.get_home_dir.return_value = temp_backup_dir.parent.parent
        mock_adapter.privilege_level = PolicyLevel.USER
        mock_adapter.platform_name = "Windows"
        mock_adapter.detect_browsers.return_value = []
        mock_adapter.get_current_policies.return_value = {}
        mock_factory.return_value = mock_adapter

        with patch("pathlib.Path.home", return_value=temp_backup_dir.parent.parent):
            optimizer = BrowserOptimizer()
            optimizer.adapter = mock_adapter
            yield optimizer


@pytest.fixture
def sample_detected_browser():
    """Sample detected browser."""
    return DetectedBrowser(
        name=BrowserName.EDGE,
        display_name="Microsoft Edge",
        version="120.0.0.0",
        executable_path="C:/Program Files/Microsoft/Edge/msedge.exe",
        is_running=False,
        has_policies=True,
        engine="chromium",
        admin_policy_path="HKLM:/SOFTWARE/Policies/Microsoft/Edge",
        user_policy_path="HKCU:/SOFTWARE/Policies/Microsoft/Edge",
    )


@pytest.fixture
def sample_backup_data():
    """Sample backup data structure."""
    return {
        "name": "test-backup",
        "created_at": datetime.now().isoformat(),
        "platform": "Windows",
        "privilege_level": "user",
        "browsers": [
            {
                "browser": "edge",
                "display_name": "Microsoft Edge",
                "version": "120.0.0.0",
                "policy_count": 2,
                "policies": {
                    "HardwareAccelerationModeEnabled": {
                        "value": 1,
                        "level": "user",
                    },
                    "BackgroundModeEnabled": {
                        "value": 0,
                        "level": "user",
                    },
                },
                "admin_policy_path": "HKLM:\\SOFTWARE\\Policies\\Microsoft\\Edge",
                "user_policy_path": "HKCU:\\SOFTWARE\\Policies\\Microsoft\\Edge",
            }
        ],
    }


class TestBackupCreation:
    """Test backup creation functionality."""

    def test_create_backup_default_name(self, mock_optimizer, sample_detected_browser):
        """Test creating a backup with default auto-generated name."""
        mock_optimizer.adapter.detect_browsers.return_value = [sample_detected_browser]
        mock_optimizer.adapter.get_current_policies.return_value = {
            "HardwareAccelerationModeEnabled": {"value": 1, "level": "user"}
        }

        backup_file = mock_optimizer.create_backup()

        assert backup_file.exists()
        assert backup_file.suffix == ".json"
        assert "backup_" in backup_file.name

        with open(backup_file) as f:
            data = json.load(f)

        assert "created_at" in data
        assert data["platform"] == "Windows"
        assert data["privilege_level"] == "user"
        assert len(data["browsers"]) == 1

    def test_create_backup_custom_name(self, mock_optimizer):
        """Test creating a backup with custom name."""
        mock_optimizer.adapter.detect_browsers.return_value = []

        backup_file = mock_optimizer.create_backup(name="my-custom-backup")

        assert backup_file.exists()
        assert backup_file.stem == "my-custom-backup"

    def test_create_backup_specific_browsers(
        self, mock_optimizer, sample_detected_browser
    ):
        """Test creating a backup for specific browsers only."""
        chrome_browser = DetectedBrowser(
            name=BrowserName.CHROME,
            display_name="Google Chrome",
            version="120.0.0.0",
            executable_path="C:/Program Files/Google/Chrome/chrome.exe",
            is_running=False,
            has_policies=False,
            engine="chromium",
        )

        mock_optimizer.adapter.detect_browsers.return_value = [
            sample_detected_browser,
            chrome_browser,
        ]
        mock_optimizer.adapter.get_current_policies.return_value = {}

        backup_file = mock_optimizer.create_backup(browsers=[BrowserName.EDGE])

        with open(backup_file) as f:
            data = json.load(f)

        assert len(data["browsers"]) == 1
        assert data["browsers"][0]["browser"] == "edge"

    def test_create_backup_empty_no_browsers(self, mock_optimizer):
        """Test creating a backup when no browsers are detected."""
        mock_optimizer.adapter.detect_browsers.return_value = []

        backup_file = mock_optimizer.create_backup()

        with open(backup_file) as f:
            data = json.load(f)

        assert len(data["browsers"]) == 0

    def test_create_backup_unique_filenames(self, mock_optimizer):
        """Test that backup creates unique filenames when collision occurs."""
        mock_optimizer.adapter.detect_browsers.return_value = []

        backup1 = mock_optimizer.create_backup(name="same-name")
        backup2 = mock_optimizer.create_backup(name="same-name")

        assert backup1.exists()
        assert backup2.exists()
        assert backup1 != backup2


class TestBackupRestore:
    """Test backup restore functionality."""

    def test_restore_backup_basic(
        self,
        mock_optimizer,
        sample_detected_browser,
        sample_backup_data,
        temp_backup_dir,
    ):
        """Test basic backup restore."""
        backup_file = temp_backup_dir / "test-backup.json"
        with open(backup_file, "w") as f:
            json.dump(sample_backup_data, f)

        mock_optimizer.adapter.detect_browsers.return_value = [sample_detected_browser]
        mock_optimizer.adapter.apply_policy.return_value = PolicyChange(
            browser=BrowserName.EDGE,
            key="HardwareAccelerationModeEnabled",
            value=1,
            value_type=PolicyType.DWORD,
            path="HKCU:/SOFTWARE/Policies/Microsoft/Edge",
            applied=True,
        )

        summary = mock_optimizer.restore_backup(backup_file)

        assert isinstance(summary, OptimizationSummary)

    def test_restore_backup_dry_run(
        self,
        mock_optimizer,
        sample_detected_browser,
        sample_backup_data,
        temp_backup_dir,
    ):
        """Test restore with dry-run mode."""
        backup_file = temp_backup_dir / "test-backup.json"
        with open(backup_file, "w") as f:
            json.dump(sample_backup_data, f)

        mock_optimizer.adapter.detect_browsers.return_value = [sample_detected_browser]

        summary = mock_optimizer.restore_backup(backup_file, dry_run=True)

        # In dry-run mode, apply_policy IS called but with dry_run=True flag
        assert isinstance(summary, OptimizationSummary)
        assert summary.dry_run is True

    def test_restore_backup_file_not_found(self, mock_optimizer):
        """Test restore with non-existent backup file."""
        with pytest.raises(FileNotFoundError):
            mock_optimizer.restore_backup("nonexistent.json")

    def test_restore_backup_invalid_json(self, mock_optimizer, temp_backup_dir):
        """Test restore with invalid JSON file."""
        backup_file = temp_backup_dir / "invalid.json"
        backup_file.write_text("invalid json content")

        with pytest.raises(json.JSONDecodeError):
            mock_optimizer.restore_backup(backup_file)


class TestBackupListing:
    """Test backup listing functionality."""

    def test_list_backups_empty(self, mock_optimizer):
        """Test listing backups when none exist."""
        backups = mock_optimizer.list_backups()
        assert backups == []

    def test_list_backups_single(
        self, mock_optimizer, temp_backup_dir, sample_backup_data
    ):
        """Test listing single backup."""
        backup_file = temp_backup_dir / "test-backup.json"
        with open(backup_file, "w") as f:
            json.dump(sample_backup_data, f)

        backups = mock_optimizer.list_backups()

        assert len(backups) == 1
        assert backups[0]["name"] == "test-backup"
        assert "created_at" in backups[0]
        assert "size_bytes" in backups[0]

    def test_list_backups_multiple(
        self, mock_optimizer, temp_backup_dir, sample_backup_data
    ):
        """Test listing multiple backups."""
        for i in range(3):
            backup_file = temp_backup_dir / f"backup-{i}.json"
            data = sample_backup_data.copy()
            data["name"] = f"backup-{i}"
            with open(backup_file, "w") as f:
                json.dump(data, f)

        backups = mock_optimizer.list_backups()

        assert len(backups) == 3
        names = [b["name"] for b in backups]
        assert "backup-0" in names
        assert "backup-1" in names
        assert "backup-2" in names


class TestBackupDeletion:
    """Test backup deletion functionality."""

    def test_delete_backup_success(
        self, mock_optimizer, temp_backup_dir, sample_backup_data
    ):
        """Test successful backup deletion."""
        backup_file = temp_backup_dir / "delete-me.json"
        with open(backup_file, "w") as f:
            json.dump(sample_backup_data, f)

        assert backup_file.exists()

        result = mock_optimizer.delete_backup(backup_file)

        assert result is True
        assert not backup_file.exists()

    def test_delete_backup_not_found(self, mock_optimizer, temp_backup_dir):
        """Test deleting non-existent backup."""
        backup_file = temp_backup_dir / "nonexistent.json"

        result = mock_optimizer.delete_backup(backup_file)

        assert result is False


class TestBackupMetadata:
    """Test backup metadata loading."""

    def test_load_backup_metadata(
        self, mock_optimizer, temp_backup_dir, sample_backup_data
    ):
        """Test loading backup metadata without restoring."""
        backup_file = temp_backup_dir / "test-backup.json"
        with open(backup_file, "w") as f:
            json.dump(sample_backup_data, f)

        metadata = mock_optimizer.load_backup_metadata(backup_file)

        assert metadata["name"] == "test-backup"
        assert metadata["platform"] == "Windows"
        assert len(metadata["browsers"]) == 1


class TestBackupWorkflows:
    """Test complete backup/restore workflows."""

    def test_backup_restore_roundtrip(self, mock_optimizer, sample_detected_browser):
        """Test creating a backup and then restoring it."""
        mock_optimizer.adapter.detect_browsers.return_value = [sample_detected_browser]
        mock_optimizer.adapter.get_current_policies.return_value = {
            "TestPolicy": {"value": 1, "level": "user"}
        }

        # Create backup
        backup_file = mock_optimizer.create_backup(name="roundtrip-test")
        assert backup_file.exists()

        # Verify backup content
        with open(backup_file) as f:
            data = json.load(f)
        assert len(data["browsers"]) == 1

        # Mock policy application for restore
        mock_optimizer.adapter.apply_policy.return_value = PolicyChange(
            browser=BrowserName.EDGE,
            key="TestPolicy",
            value=1,
            value_type=PolicyType.DWORD,
            path="HKCU:/SOFTWARE/Policies/Microsoft/Edge",
            applied=True,
        )

        # Restore backup
        summary = mock_optimizer.restore_backup(backup_file)
        assert isinstance(summary, OptimizationSummary)

    def test_multiple_backup_lifecycle(self, mock_optimizer):
        """Test creating, listing, and deleting multiple backups."""
        mock_optimizer.adapter.detect_browsers.return_value = []

        # Create multiple backups
        backup1 = mock_optimizer.create_backup(name="backup-1")
        backup2 = mock_optimizer.create_backup(name="backup-2")
        backup3 = mock_optimizer.create_backup(name="backup-3")

        # List backups
        backups = mock_optimizer.list_backups()
        assert len(backups) == 3

        # Delete one backup
        result = mock_optimizer.delete_backup(backup2)
        assert result is True

        # Verify only 2 remain
        backups = mock_optimizer.list_backups()
        assert len(backups) == 2

        # Clean up
        mock_optimizer.delete_backup(backup1)
        mock_optimizer.delete_backup(backup3)

        backups = mock_optimizer.list_backups()
        assert len(backups) == 0
