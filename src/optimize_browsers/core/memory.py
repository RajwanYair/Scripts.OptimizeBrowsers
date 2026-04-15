"""Memory usage tracking for browser optimization impact analysis."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

import psutil

from ..config.models import BrowserName


@dataclass
class MemorySnapshot:
    """Memory usage snapshot for a browser process."""

    browser: BrowserName
    timestamp: datetime
    process_count: int
    total_memory_mb: float
    average_memory_per_process_mb: float
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "browser": self.browser.value,
            "timestamp": self.timestamp.isoformat(),
            "process_count": self.process_count,
            "total_memory_mb": self.total_memory_mb,
            "average_memory_per_process_mb": self.average_memory_per_process_mb,
            "details": self.details,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> MemorySnapshot:
        """Create from dictionary."""
        return cls(
            browser=BrowserName(data["browser"]),
            timestamp=datetime.fromisoformat(data["timestamp"]),
            process_count=data["process_count"],
            total_memory_mb=data["total_memory_mb"],
            average_memory_per_process_mb=data["average_memory_per_process_mb"],
            details=data.get("details", {}),
        )


@dataclass
class MemoryComparison:
    """Comparison of memory usage before and after optimization."""

    browser: BrowserName
    before: MemorySnapshot
    after: MemorySnapshot
    memory_saved_mb: float
    memory_saved_percent: float
    process_count_change: int
    timestamp: datetime

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "browser": self.browser.value,
            "before": self.before.to_dict(),
            "after": self.after.to_dict(),
            "memory_saved_mb": self.memory_saved_mb,
            "memory_saved_percent": self.memory_saved_percent,
            "process_count_change": self.process_count_change,
            "timestamp": self.timestamp.isoformat(),
        }

    @classmethod
    def from_snapshots(
        cls, before: MemorySnapshot, after: MemorySnapshot
    ) -> MemoryComparison:
        """Create comparison from before/after snapshots."""
        if before.browser != after.browser:
            raise ValueError("Browser must match")

        memory_saved = before.total_memory_mb - after.total_memory_mb
        memory_saved_percent = (
            (memory_saved / before.total_memory_mb) * 100
            if before.total_memory_mb > 0
            else 0.0
        )
        process_change = after.process_count - before.process_count

        return cls(
            browser=before.browser,
            before=before,
            after=after,
            memory_saved_mb=memory_saved,
            memory_saved_percent=memory_saved_percent,
            process_count_change=process_change,
            timestamp=datetime.now(),
        )


# Browser process name mappings
BROWSER_PROCESSES = {
    BrowserName.EDGE: ["msedge.exe", "msedge"],
    BrowserName.CHROME: ["chrome.exe", "chrome", "google-chrome"],
    BrowserName.CHROMIUM: ["chromium.exe", "chromium", "chromium-browser"],
    BrowserName.FIREFOX: ["firefox.exe", "firefox"],
    BrowserName.BRAVE: ["brave.exe", "brave", "brave-browser"],
    BrowserName.OPERA: ["opera.exe", "opera"],
    BrowserName.OPERA_GX: ["opera.exe", "opera"],
    BrowserName.VIVALDI: ["vivaldi.exe", "vivaldi"],
    BrowserName.ARC: ["Arc.exe", "Arc"],
    BrowserName.WATERFOX: ["waterfox.exe", "waterfox"],
}


def get_browser_processes(browser: BrowserName) -> list[psutil.Process]:
    """Get all running processes for a browser.

    Args:
        browser: Browser to check

    Returns:
        List of psutil.Process objects
    """
    process_names = BROWSER_PROCESSES.get(browser, [])
    processes = []

    for proc in psutil.process_iter(["pid", "name", "memory_info"]):
        try:
            proc_name = proc.info["name"].lower()
            if any(name.lower() in proc_name for name in process_names):
                processes.append(proc)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    return processes


def take_memory_snapshot(browser: BrowserName) -> MemorySnapshot:
    """Take a memory usage snapshot for a browser.

    Args:
        browser: Browser to snapshot

    Returns:
        Memory snapshot

    Raises:
        RuntimeError: If browser is not running
    """
    processes = get_browser_processes(browser)

    if not processes:
        raise RuntimeError(f"{browser.value} is not running")

    total_memory_bytes = sum(proc.memory_info().rss for proc in processes)
    total_memory_mb = total_memory_bytes / (1024 * 1024)
    process_count = len(processes)
    avg_memory_mb = total_memory_mb / process_count if process_count > 0 else 0.0

    # Collect additional details
    details = {
        "process_ids": [proc.pid for proc in processes],
        "system_memory_total_mb": psutil.virtual_memory().total / (1024 * 1024),
        "system_memory_available_mb": psutil.virtual_memory().available / (1024 * 1024),
        "system_memory_percent": psutil.virtual_memory().percent,
    }

    return MemorySnapshot(
        browser=browser,
        timestamp=datetime.now(),
        process_count=process_count,
        total_memory_mb=round(total_memory_mb, 2),
        average_memory_per_process_mb=round(avg_memory_mb, 2),
        details=details,
    )


def is_browser_running(browser: BrowserName) -> bool:
    """Check if a browser is currently running.

    Args:
        browser: Browser to check

    Returns:
        True if running
    """
    return len(get_browser_processes(browser)) > 0


def save_snapshots(snapshots: list[MemorySnapshot], output_file: str | Path) -> None:
    """Save memory snapshots to JSON file.

    Args:
        snapshots: List of snapshots
        output_file: Path to output file
    """
    data = {
        "snapshots": [s.to_dict() for s in snapshots],
        "saved_at": datetime.now().isoformat(),
    }

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(data, f, indent=2)


def load_snapshots(input_file: str | Path) -> list[MemorySnapshot]:
    """Load memory snapshots from JSON file.

    Args:
        input_file: Path to input file

    Returns:
        List of snapshots
    """
    input_path = Path(input_file)
    with open(input_path, "r") as f:
        data = json.load(f)

    return [MemorySnapshot.from_dict(s) for s in data["snapshots"]]


def compare_snapshots(
    before_snapshots: MemorySnapshot | list[MemorySnapshot],
    after_snapshots: MemorySnapshot | list[MemorySnapshot],
) -> MemoryComparison | list[MemoryComparison] | None:
    """Compare before and after memory snapshots.

    Args:
        before_snapshots: Single snapshot or list of snapshots before optimization
        after_snapshots: Single snapshot or list of snapshots after optimization

    Returns:
        Single comparison, list of comparisons, or None if no matches
    """
    # Handle single snapshot case
    if isinstance(before_snapshots, MemorySnapshot) and isinstance(
        after_snapshots, MemorySnapshot
    ):
        if before_snapshots.browser != after_snapshots.browser:
            return None
        return MemoryComparison.from_snapshots(before_snapshots, after_snapshots)

    # Convert single snapshots to lists
    before_list = (
        [before_snapshots]
        if isinstance(before_snapshots, MemorySnapshot)
        else before_snapshots
    )
    after_list = (
        [after_snapshots]
        if isinstance(after_snapshots, MemorySnapshot)
        else after_snapshots
    )

    comparisons = []

    # Create lookup for after snapshots
    after_lookup = {s.browser: s for s in after_list}

    # Compare matching snapshots
    for before in before_list:
        after = after_lookup.get(before.browser)
        if after:
            comparison = MemoryComparison.from_snapshots(before, after)
            comparisons.append(comparison)

    return comparisons


def format_memory_size(mb: float) -> str:
    """Format memory size in MB to human-readable string.

    Args:
        mb: Memory in megabytes

    Returns:
        Formatted string (e.g., "1.2 GB" or "512.0 MB")
    """
    if mb >= 1024:
        return f"{mb / 1024:.1f} GB"
    return f"{mb:.1f} MB"
