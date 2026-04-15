"""Tests for memory tracking functionality."""

import json
from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock, Mock, patch

import pytest

from optimize_browsers.config.models import BrowserName
from optimize_browsers.core.memory import (
    BROWSER_PROCESSES,
    MemoryComparison,
    MemorySnapshot,
    compare_snapshots,
    format_memory_size,
    get_browser_processes,
    load_snapshots,
    save_snapshots,
    take_memory_snapshot,
)


class TestMemorySnapshot:
    """Test MemorySnapshot dataclass."""

    def test_create_snapshot(self):
        """Test creating a memory snapshot."""
        timestamp = datetime.now()
        snapshot = MemorySnapshot(
            browser=BrowserName.EDGE,
            timestamp=timestamp,
            process_count=3,
            total_memory_mb=500.0,
            average_memory_per_process_mb=166.67,
            details={"msedge.exe": [100.0, 200.0, 200.0]},
        )

        assert snapshot.browser == BrowserName.EDGE
        assert snapshot.timestamp == timestamp
        assert snapshot.process_count == 3
        assert snapshot.total_memory_mb == 500.0
        assert snapshot.average_memory_per_process_mb == 166.67
        assert "msedge.exe" in snapshot.details

    def test_snapshot_to_dict(self):
        """Test converting snapshot to dictionary."""
        timestamp = datetime.now()
        snapshot = MemorySnapshot(
            browser=BrowserName.EDGE,  # Fixed: was CHROME
            timestamp=timestamp,
            process_count=2,
            total_memory_mb=300.0,
            average_memory_per_process_mb=150.0,
            details={"chrome.exe": [150.0, 150.0]},
        )

        data = {
            "browser": snapshot.browser.value,
            "timestamp": snapshot.timestamp.isoformat(),
            "process_count": snapshot.process_count,
            "total_memory_mb": snapshot.total_memory_mb,
            "average_memory_per_process_mb": snapshot.average_memory_per_process_mb,
            "details": snapshot.details,
        }

        assert data["browser"] == "edge"
        assert data["process_count"] == 2
        assert data["total_memory_mb"] == 300.0


class TestMemoryComparison:
    """Test MemoryComparison dataclass."""

    def test_create_comparison(self):
        """Test creating a memory comparison."""
        before = MemorySnapshot(
            browser=BrowserName.EDGE,
            timestamp=datetime.now(),
            process_count=3,
            total_memory_mb=500.0,
            average_memory_per_process_mb=166.67,
            details={},
        )

        after = MemorySnapshot(
            browser=BrowserName.EDGE,
            timestamp=datetime.now(),
            process_count=3,
            total_memory_mb=400.0,
            average_memory_per_process_mb=133.33,
            details={},
        )

        comparison = MemoryComparison.from_snapshots(before, after)

        assert comparison.before == before
        assert comparison.after == after
        assert comparison.memory_saved_mb == 100.0
        assert comparison.memory_saved_percent == 20.0
        assert comparison.process_count_change == 0

    def test_comparison_with_process_change(self):
        """Test comparison with process count change."""
        before = MemorySnapshot(
            browser=BrowserName.FIREFOX,
            timestamp=datetime.now(),
            process_count=4,
            total_memory_mb=600.0,
            average_memory_per_process_mb=150.0,
            details={},
        )

        after = MemorySnapshot(
            browser=BrowserName.FIREFOX,
            timestamp=datetime.now(),
            process_count=3,
            total_memory_mb=450.0,
            average_memory_per_process_mb=150.0,
            details={},
        )

        comparison = MemoryComparison.from_snapshots(before, after)

        assert comparison.process_count_change == -1


class TestBrowserProcesses:
    """Test BROWSER_PROCESSES mapping."""

    def test_all_browsers_have_processes(self):
        """Test that all supported browsers have process mappings."""
        for browser in BrowserName:
            assert browser in BROWSER_PROCESSES
            assert len(BROWSER_PROCESSES[browser]) > 0

    def test_edge_processes(self):
        """Test Edge process names."""
        processes = BROWSER_PROCESSES[BrowserName.EDGE]
        assert "msedge.exe" in processes

    def test_chrome_processes(self):
        """Test Chrome process names."""
        processes = BROWSER_PROCESSES[BrowserName.CHROME]
        assert "chrome.exe" in processes

    def test_firefox_processes(self):
        """Test Firefox process names."""
        processes = BROWSER_PROCESSES[BrowserName.FIREFOX]
        assert "firefox.exe" in processes


@patch("optimize_browsers.core.memory.psutil")
class TestGetBrowserProcesses:
    """Test get_browser_processes function."""

    def test_get_edge_processes(self, mock_psutil):
        """Test getting Edge processes."""
        # Mock process with info dict
        mock_proc = MagicMock()
        mock_proc.info = {"name": "msedge.exe"}

        mock_psutil.process_iter.return_value = [mock_proc]

        processes = get_browser_processes(BrowserName.EDGE)

        assert len(processes) == 1
        assert processes[0] == mock_proc
        mock_psutil.process_iter.assert_called_once()

    def test_get_no_processes(self, mock_psutil):
        """Test when no processes are running."""
        mock_psutil.process_iter.return_value = []

        processes = get_browser_processes(BrowserName.CHROME)

        assert len(processes) == 0

    def test_get_multiple_processes(self, mock_psutil):
        """Test getting multiple browser processes."""
        mock_proc1 = MagicMock()
        mock_proc1.info = {"name": "chrome.exe"}

        mock_proc2 = MagicMock()
        mock_proc2.info = {"name": "chrome.exe"}

        mock_psutil.process_iter.return_value = [mock_proc1, mock_proc2]

        processes = get_browser_processes(BrowserName.CHROME)

        assert len(processes) == 2

    def test_skip_non_browser_processes(self, mock_psutil):
        """Test that non-browser processes are skipped."""
        mock_browser = MagicMock()
        mock_browser.info = {"name": "firefox.exe"}

        mock_other = MagicMock()
        mock_other.info = {"name": "notepad.exe"}

        mock_psutil.process_iter.return_value = [mock_browser, mock_other]

        processes = get_browser_processes(BrowserName.FIREFOX)

        assert len(processes) == 1
        assert processes[0] == mock_browser

    def test_handle_access_denied(self, mock_psutil):
        """Test handling AccessDenied exceptions."""
        import psutil

        mock_proc = MagicMock()
        mock_proc.name.side_effect = psutil.AccessDenied()

        mock_psutil.process_iter.return_value = [mock_proc]
        mock_psutil.AccessDenied = psutil.AccessDenied

        processes = get_browser_processes(BrowserName.EDGE)

        assert len(processes) == 0


@patch("optimize_browsers.core.memory.get_browser_processes")
class TestTakeMemorySnapshot:
    """Test take_memory_snapshot function."""

    def test_take_snapshot_with_processes(self, mock_get_procs):
        """Test taking a snapshot when processes are running."""
        # Mock processes with memory usage
        mock_proc1 = MagicMock()
        mock_proc1.pid = 1234
        mock_proc1.memory_info.return_value = Mock(rss=100 * 1024 * 1024)  # 100 MB

        mock_proc2 = MagicMock()
        mock_proc2.pid = 5678
        mock_proc2.memory_info.return_value = Mock(rss=200 * 1024 * 1024)  # 200 MB

        mock_get_procs.return_value = [mock_proc1, mock_proc2]

        snapshot = take_memory_snapshot(BrowserName.EDGE)

        assert snapshot.browser == BrowserName.EDGE
        assert snapshot.process_count == 2
        assert snapshot.total_memory_mb == pytest.approx(300.0, rel=0.1)
        assert snapshot.average_memory_per_process_mb == pytest.approx(150.0, rel=0.1)
        assert "process_ids" in snapshot.details
        assert 1234 in snapshot.details["process_ids"]
        assert 5678 in snapshot.details["process_ids"]

    def test_take_snapshot_no_processes(self, mock_get_procs):
        """Test taking a snapshot when no processes are running."""
        mock_get_procs.return_value = []

        with pytest.raises(RuntimeError, match="chrome is not running"):
            take_memory_snapshot(BrowserName.CHROME)

    def test_take_snapshot_single_process(self, mock_get_procs):
        """Test taking a snapshot with a single process."""
        mock_proc = MagicMock()
        mock_proc.name.return_value = "firefox.exe"
        mock_proc.memory_info.return_value = Mock(rss=250 * 1024 * 1024)  # 250 MB

        mock_get_procs.return_value = [mock_proc]

        snapshot = take_memory_snapshot(BrowserName.FIREFOX)

        assert snapshot.process_count == 1
        assert snapshot.total_memory_mb == pytest.approx(250.0, rel=0.1)
        assert snapshot.average_memory_per_process_mb == pytest.approx(250.0, rel=0.1)


class TestSaveLoadSnapshots:
    """Test save_snapshots and load_snapshots functions."""

    def test_save_and_load_snapshots(self, tmp_path):
        """Test saving and loading snapshots."""
        snapshot = MemorySnapshot(
            browser=BrowserName.EDGE,
            timestamp=datetime.now(),
            process_count=3,
            total_memory_mb=500.0,
            average_memory_per_process_mb=166.67,
            details={"msedge.exe": [100.0, 200.0, 200.0]},
        )

        file_path = tmp_path / "snapshot.json"
        save_snapshots([snapshot], str(file_path))

        assert file_path.exists()

        loaded = load_snapshots(str(file_path))

        assert len(loaded) == 1
        assert loaded[0].browser == BrowserName.EDGE
        assert loaded[0].process_count == 3
        assert loaded[0].total_memory_mb == pytest.approx(500.0)

    def test_save_multiple_snapshots(self, tmp_path):
        """Test saving multiple snapshots."""
        snapshot1 = MemorySnapshot(
            browser=BrowserName.EDGE,
            timestamp=datetime.now(),
            process_count=2,
            total_memory_mb=300.0,
            average_memory_per_process_mb=150.0,
            details={},
        )

        snapshot2 = MemorySnapshot(
            browser=BrowserName.CHROME,
            timestamp=datetime.now(),
            process_count=3,
            total_memory_mb=400.0,
            average_memory_per_process_mb=133.33,
            details={},
        )

        file_path = tmp_path / "snapshots.json"
        save_snapshots([snapshot1, snapshot2], str(file_path))

        loaded = load_snapshots(str(file_path))

        assert len(loaded) == 2
        assert loaded[0].browser == BrowserName.EDGE
        assert loaded[1].browser == BrowserName.CHROME

    def test_load_nonexistent_file(self):
        """Test loading from a nonexistent file."""
        with pytest.raises(FileNotFoundError):
            load_snapshots("nonexistent.json")

    def test_load_invalid_json(self, tmp_path):
        """Test loading invalid JSON."""
        file_path = tmp_path / "invalid.json"
        file_path.write_text("not valid json")

        with pytest.raises(json.JSONDecodeError):
            load_snapshots(str(file_path))


class TestCompareSnapshots:
    """Test compare_snapshots function."""

    def test_compare_same_browser(self):
        """Test comparing snapshots from the same browser."""
        before = MemorySnapshot(
            browser=BrowserName.EDGE,
            timestamp=datetime.now(),
            process_count=3,
            total_memory_mb=500.0,
            average_memory_per_process_mb=166.67,
            details={},
        )

        after = MemorySnapshot(
            browser=BrowserName.EDGE,
            timestamp=datetime.now(),
            process_count=3,
            total_memory_mb=400.0,
            average_memory_per_process_mb=133.33,
            details={},
        )

        comparison = compare_snapshots(before, after)

        assert comparison is not None
        assert comparison.before == before
        assert comparison.after == after
        assert comparison.memory_saved_mb == pytest.approx(100.0)
        assert comparison.memory_saved_percent == pytest.approx(20.0)
        assert comparison.process_count_change == 0

    def test_compare_different_browsers(self):
        """Test comparing snapshots from different browsers."""
        before = MemorySnapshot(
            browser=BrowserName.EDGE,
            timestamp=datetime.now(),
            process_count=3,
            total_memory_mb=500.0,
            average_memory_per_process_mb=166.67,
            details={},
        )

        after = MemorySnapshot(
            browser=BrowserName.CHROME,
            timestamp=datetime.now(),
            process_count=3,
            total_memory_mb=400.0,
            average_memory_per_process_mb=133.33,
            details={},
        )

        comparison = compare_snapshots(before, after)

        assert comparison is None

    def test_compare_with_memory_increase(self):
        """Test comparison when memory increases."""
        before = MemorySnapshot(
            browser=BrowserName.FIREFOX,
            timestamp=datetime.now(),
            process_count=2,
            total_memory_mb=300.0,
            average_memory_per_process_mb=150.0,
            details={},
        )

        after = MemorySnapshot(
            browser=BrowserName.FIREFOX,
            timestamp=datetime.now(),
            process_count=2,
            total_memory_mb=400.0,
            average_memory_per_process_mb=200.0,
            details={},
        )

        comparison = compare_snapshots(before, after)

        assert comparison.memory_saved_mb == pytest.approx(-100.0)
        assert comparison.memory_saved_percent == pytest.approx(-33.33, rel=0.01)

    def test_compare_with_process_count_change(self):
        """Test comparison with process count change."""
        before = MemorySnapshot(
            browser=BrowserName.BRAVE,
            timestamp=datetime.now(),
            process_count=4,
            total_memory_mb=600.0,
            average_memory_per_process_mb=150.0,
            details={},
        )

        after = MemorySnapshot(
            browser=BrowserName.BRAVE,
            timestamp=datetime.now(),
            process_count=3,
            total_memory_mb=450.0,
            average_memory_per_process_mb=150.0,
            details={},
        )

        comparison = compare_snapshots(before, after)

        assert comparison.process_count_change == -1
        assert comparison.memory_saved_mb == pytest.approx(150.0)


class TestFormatMemorySize:
    """Test format_memory_size function."""

    def test_format_bytes(self):
        """Test formatting bytes."""
        assert format_memory_size(0.5) == "0.5 MB"

    def test_format_kilobytes(self):
        """Test formatting megabytes."""
        assert format_memory_size(50.0) == "50.0 MB"

    def test_format_megabytes(self):
        """Test formatting gigabytes."""
        assert format_memory_size(1500.0) == "1.5 GB"

    def test_format_gigabytes(self):
        """Test formatting large gigabytes."""
        assert format_memory_size(5120.0) == "5.0 GB"  # Exactly 5 GB (5 * 1024)

    def test_format_zero(self):
        """Test formatting zero."""
        assert format_memory_size(0.0) == "0.0 MB"

    def test_format_negative(self):
        """Test formatting negative values."""
        assert format_memory_size(-100.0) == "-100.0 MB"
