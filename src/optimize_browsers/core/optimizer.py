"""
Browser Optimizer - Core optimization engine.

Coordinates browser detection, profile application, and policy management
across all supported platforms. Supports dual-level policy deployment
(admin and user) with graceful degradation and detailed reporting.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from optimize_browsers.config.models import BrowserName
from optimize_browsers.core.profiles import (
    Profile,
    ProfileName,
    get_profile,
    list_profiles,
)
from optimize_browsers.platforms import (
    DetectedBrowser,
    PlatformAdapter,
    PolicyChange,
    PolicyLevel,
    PolicyScope,
    PolicySummary,
    get_platform_adapter,
)


@dataclass
class BrowserResult:
    """Result of optimization for a single browser."""

    browser: BrowserName
    display_name: str
    summary: PolicySummary = field(default_factory=PolicySummary)
    success: bool = True
    error: str | None = None

    @property
    def applied_count(self) -> int:
        """Number of successfully applied changes."""
        return self.summary.total_applied()

    @property
    def skipped_count(self) -> int:
        """Number of skipped changes."""
        return self.summary.total_skipped()

    @property
    def failed_count(self) -> int:
        """Number of failed changes."""
        return self.summary.total_failed()

    @property
    def new_settings(self) -> list[PolicyChange]:
        """Settings that were newly applied."""
        return self.summary.new_settings

    @property
    def updated_settings(self) -> list[PolicyChange]:
        """Settings that were updated from previous values."""
        return self.summary.updated_settings

    @property
    def admin_only_skipped(self) -> list[PolicyChange]:
        """Settings skipped because admin is required."""
        return self.summary.admin_only_skipped


@dataclass
class OptimizationSummary:
    """Summary of all optimization operations with detailed tracking."""

    profile: str
    platform: str
    privilege_level: PolicyLevel
    dry_run: bool
    results: list[BrowserResult] = field(default_factory=list)

    @property
    def total_browsers(self) -> int:
        return len(self.results)

    @property
    def successful_browsers(self) -> int:
        return sum(1 for r in self.results if r.success)

    @property
    def total_applied(self) -> int:
        return sum(r.applied_count for r in self.results)

    @property
    def total_skipped(self) -> int:
        return sum(r.skipped_count for r in self.results)

    @property
    def total_failed(self) -> int:
        return sum(r.failed_count for r in self.results)

    @property
    def total_new(self) -> int:
        return sum(len(r.new_settings) for r in self.results)

    @property
    def total_updated(self) -> int:
        return sum(len(r.updated_settings) for r in self.results)

    @property
    def total_admin_only_skipped(self) -> int:
        return sum(len(r.admin_only_skipped) for r in self.results)

    @property
    def all_successful(self) -> bool:
        return all(r.success for r in self.results)

    @property
    def is_user_level(self) -> bool:
        return self.privilege_level == PolicyLevel.USER

    @property
    def has_admin_only_skipped(self) -> bool:
        return self.total_admin_only_skipped > 0


# Keep backward compatibility alias
OptimizationResult = BrowserResult


class BrowserOptimizer:
    """
    Main browser optimization engine.

    Handles browser detection, policy application, and status reporting
    across all supported platforms. Supports dual-level deployment:
    - Admin level: System-wide policies (HKLM, /etc/opt)
    - User level: User-specific policies (HKCU, ~/.config)
    """

    def __init__(
        self,
        adapter: PlatformAdapter | None = None,
        keep_awake_urls: list[str] | None = None,
    ):
        """
        Initialize the optimizer.

        Args:
            adapter: Platform adapter (auto-detected if not provided)
            keep_awake_urls: URLs to exempt from sleeping tabs
        """
        self.adapter = adapter or get_platform_adapter()
        self.keep_awake_urls = keep_awake_urls or []

    @property
    def platform(self) -> str:
        """Get the current platform name."""
        return self.adapter.platform_name

    @property
    def privilege_level(self) -> PolicyLevel:
        """Get the current privilege level."""
        return self.adapter.privilege_level

    def is_admin(self) -> bool:
        """Check if running with admin/root privileges."""
        return self.adapter.is_admin()

    def detect_browsers(self) -> list[DetectedBrowser]:
        """Detect all installed browsers."""
        return self.adapter.detect_browsers()

    def get_browser_status(
        self,
        browser: BrowserName | None = None,
    ) -> dict[BrowserName, dict[str, Any]]:
        """
        Get current policy status for browser(s).

        Args:
            browser: Specific browser to check, or None for all

        Returns:
            Dictionary of browser -> policies
        """
        status = {}
        browsers = self.detect_browsers()

        for detected in browsers:
            if browser and detected.name != browser:
                continue

            policies = self.adapter.get_current_policies(detected.name)
            status[detected.name] = {
                "display_name": detected.display_name,
                "version": detected.version,
                "is_running": detected.is_running,
                "has_policies": detected.has_policies,
                "admin_policy_path": detected.admin_policy_path,
                "user_policy_path": detected.user_policy_path,
                "current_level": self.privilege_level.value,
                "policies": policies,
            }

        return status

    def apply_profile(
        self,
        profile: str | ProfileName | Profile,
        browsers: list[BrowserName] | None = None,
        dry_run: bool = False,
    ) -> OptimizationSummary:
        """
        Apply an optimization profile to detected browsers.

        Automatically uses admin or user level based on current privileges.
        Admin-only policies are skipped when running without elevation,
        with clear indication of what additional benefits admin would provide.

        Args:
            profile: Profile name or Profile instance
            browsers: Specific browsers to optimize, or None for all detected
            dry_run: If True, show what would change without applying

        Returns:
            OptimizationSummary with detailed results for each browser
        """
        # Get profile
        if isinstance(profile, str):
            profile_obj = get_profile(profile)
        elif isinstance(profile, ProfileName):
            profile_obj = get_profile(profile)
        else:
            profile_obj = profile

        # Detect browsers
        detected = self.detect_browsers()
        if browsers:
            detected = [b for b in detected if b.name in browsers]

        # Apply optimizations
        results = []
        for browser in detected:
            result = self._apply_to_browser(browser, profile_obj, dry_run)
            results.append(result)

        return OptimizationSummary(
            profile=profile_obj.name.value,
            platform=self.platform,
            privilege_level=self.privilege_level,
            dry_run=dry_run,
            results=results,
        )

    def _apply_to_browser(
        self,
        browser: DetectedBrowser,
        profile: Profile,
        dry_run: bool,
    ) -> BrowserResult:
        """Apply profile settings to a single browser."""
        result = BrowserResult(
            browser=browser.name,
            display_name=browser.display_name,
        )

        try:
            settings = profile.get_settings(browser.name)

            if not settings:
                result.error = f"No settings defined for {browser.display_name}"
                result.success = False
                return result

            # Apply keep-awake URLs if specified
            if self.keep_awake_urls:
                settings = self._add_keep_awake_urls(browser.name, settings)

            # Use the adapter's apply_policies method for detailed tracking
            result.summary = self.adapter.apply_policies(
                browser.name, settings, dry_run
            )

            # Check if any failures
            if result.summary.total_failed() > 0:
                result.success = False

        except Exception as e:
            result.error = str(e)
            result.success = False

        return result

    def _add_keep_awake_urls(
        self,
        browser: BrowserName,
        settings: dict[str, tuple[Any, Any, PolicyScope]],
    ) -> dict[str, tuple[Any, Any, PolicyScope]]:
        """Add keep-awake URL exceptions to settings."""
        from optimize_browsers.platforms.base import PolicyType

        # Chromium-based browsers use SleepingTabsBlockedForUrls
        if browser in (
            BrowserName.EDGE,
            BrowserName.CHROME,
            BrowserName.BRAVE,
            BrowserName.OPERA,
            BrowserName.OPERA_GX,
            BrowserName.VIVALDI,
            BrowserName.ARC,
            BrowserName.CHROMIUM,
        ):
            key = "SleepingTabsBlockedForUrls"
            # Format as JSON array string for registry
            import json

            value = json.dumps(self.keep_awake_urls)
            settings[key] = (value, PolicyType.STRING, PolicyScope.BOTH)

        # Firefox uses TabUnloader exceptions
        elif browser in (BrowserName.FIREFOX, BrowserName.WATERFOX):
            # Firefox doesn't have direct policy for this
            pass

        return settings

    def reset_policies(
        self,
        browsers: list[BrowserName] | None = None,
        dry_run: bool = False,
    ) -> OptimizationSummary:
        """
        Remove all applied policies from browsers.

        Args:
            browsers: Specific browsers to reset, or None for all
            dry_run: If True, show what would change without applying

        Returns:
            OptimizationSummary with reset results
        """
        detected = self.detect_browsers()
        if browsers:
            detected = [b for b in detected if b.name in browsers]

        results = []
        for browser in detected:
            result = BrowserResult(
                browser=browser.name,
                display_name=browser.display_name,
            )

            try:
                changes = self.adapter.remove_all_policies(browser.name, None, dry_run)
                # Convert to PolicySummary format
                for change in changes:
                    if change.applied or change.dry_run:
                        result.summary.applied.append(change)
                    elif change.error:
                        result.summary.failed.append(change)
            except Exception as e:
                result.error = str(e)
                result.success = False

            results.append(result)

        return OptimizationSummary(
            profile="reset",
            platform=self.platform,
            privilege_level=self.privilege_level,
            dry_run=dry_run,
            results=results,
        )

    def optimize_all(
        self,
        profile: str | ProfileName | Profile,
        dry_run: bool = False,
    ) -> OptimizationSummary:
        """
        Apply an optimization profile to all detected browsers.

        Convenience alias for apply_profile() without specifying browsers.

        Args:
            profile: Profile name or Profile instance
            dry_run: If True, show what would change without applying

        Returns:
            OptimizationSummary with detailed results for each browser
        """
        return self.apply_profile(profile=profile, browsers=None, dry_run=dry_run)

    def reset_all(self, dry_run: bool = False) -> OptimizationSummary:
        """
        Remove all applied policies from all detected browsers.

        Convenience alias for reset_policies() without specifying browsers.

        Args:
            dry_run: If True, show what would change without applying

        Returns:
            OptimizationSummary with reset results
        """
        return self.reset_policies(browsers=None, dry_run=dry_run)

    @staticmethod
    def list_profiles() -> list[Profile]:
        """Get all available optimization profiles."""
        return list_profiles()

    def get_settings_preview(
        self,
        profile: str | ProfileName | Profile,
        browser: BrowserName,
    ) -> dict[str, Any]:
        """
        Preview what settings will change for a profile without applying.

        Args:
            profile: Profile to preview
            browser: Browser to check

        Returns:
            Dictionary with current settings, proposed settings, and changes
        """
        # Get profile
        if isinstance(profile, str):
            profile_obj = get_profile(profile)
        elif isinstance(profile, ProfileName):
            profile_obj = get_profile(profile)
        else:
            profile_obj = profile

        # Get current policies
        current_policies = self.adapter.get_current_policies(browser)

        # Get profile settings for this browser
        browser_settings = profile_obj.get_browser_settings(browser)
        if not browser_settings:
            return {
                "browser": browser.value,
                "profile": profile_obj.name.value,
                "changes": [],
                "total_changes": 0,
                "message": f"No settings defined for {browser.value} in {profile_obj.name.value} profile",
            }

        # Calculate changes
        changes = []
        for key, value in browser_settings.items():
            current_value = current_policies.get(key)
            if current_value != value:
                changes.append(
                    {
                        "key": key,
                        "current_value": current_value,
                        "new_value": value,
                        "is_new": current_value is None,
                        "is_update": current_value is not None,
                    }
                )

        return {
            "browser": browser.value,
            "profile": profile_obj.name.value,
            "profile_display_name": profile_obj.display_name,
            "profile_description": profile_obj.description,
            "current_privilege": self.privilege_level.value,
            "changes": changes,
            "total_changes": len(changes),
            "unchanged_count": len(browser_settings) - len(changes),
        }

    def get_all_settings_preview(
        self,
        profile: str | ProfileName | Profile,
    ) -> dict[BrowserName, dict[str, Any]]:
        """
        Preview settings changes for all detected browsers.

        Args:
            profile: Profile to preview

        Returns:
            Dictionary of browser -> preview data
        """
        detected = self.detect_browsers()
        previews = {}

        for browser in detected:
            previews[browser.name] = self.get_settings_preview(profile, browser.name)

        return previews

    def save_change_history(
        self,
        summary: OptimizationSummary,
        output_file: str | Path | None = None,
    ) -> Path:
        """
        Save optimization changes to history file for later review.

        Args:
            summary: Optimization summary to save
            output_file: Custom output path, or None for default

        Returns:
            Path to saved history file
        """
        if output_file is None:
            # Use default history location
            history_dir = Path.home() / ".optimize-browsers" / "history"
            history_dir.mkdir(parents=True, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = history_dir / f"changes_{timestamp}.json"
        else:
            output_file = Path(output_file)
            output_file.parent.mkdir(parents=True, exist_ok=True)

        # Build history data
        history = {
            "timestamp": datetime.now().isoformat(),
            "profile": summary.profile,
            "platform": summary.platform,
            "privilege_level": summary.privilege_level.value,
            "dry_run": summary.dry_run,
            "browsers": [],
        }

        for result in summary.results:
            browser_data = {
                "browser": result.browser.value,
                "display_name": result.display_name,
                "success": result.success,
                "error": result.error,
                "applied_count": result.applied_count,
                "skipped_count": result.skipped_count,
                "failed_count": result.failed_count,
                "new_settings": [
                    {
                        "key": change.key,
                        "value": change.value,
                        "previous_value": change.previous_value,
                        "level": change.level.value if change.level else None,
                        "scope": change.scope.value if change.scope else None,
                    }
                    for change in result.new_settings
                ],
                "updated_settings": [
                    {
                        "key": change.key,
                        "value": change.value,
                        "previous_value": change.previous_value,
                        "level": change.level.value if change.level else None,
                        "scope": change.scope.value if change.scope else None,
                    }
                    for change in result.updated_settings
                ],
                "admin_only_skipped": [
                    {
                        "key": change.key,
                        "value": change.value,
                        "reason": change.reason_skipped,
                    }
                    for change in result.admin_only_skipped
                ],
            }
            history["browsers"].append(browser_data)

        # Save to file
        with open(output_file, "w") as f:
            json.dump(history, f, indent=2)

        return output_file

    def load_change_history(
        self,
        history_file: str | Path,
    ) -> dict[str, Any]:
        """
        Load previously saved change history.

        Args:
            history_file: Path to history JSON file

        Returns:
            History data dictionary
        """
        with open(history_file, "r") as f:
            return json.load(f)

    def get_recent_history(
        self,
        limit: int = 10,
    ) -> list[dict[str, Any]]:
        """
        Get recent change history entries.

        Args:
            limit: Maximum number of entries to return

        Returns:
            List of history entries, most recent first
        """
        history_dir = Path.home() / ".optimize-browsers" / "history"
        if not history_dir.exists():
            return []

        # Get all history files
        history_files = sorted(
            history_dir.glob("changes_*.json"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )

        # Load recent entries
        entries = []
        for file_path in history_files[:limit]:
            try:
                entry = self.load_change_history(file_path)
                entry["file_path"] = str(file_path)
                entries.append(entry)
            except Exception:
                continue

        return entries

    def create_backup(
        self,
        name: str | None = None,
        browsers: list[BrowserName] | None = None,
    ) -> Path:
        """
        Create a backup of current browser policies.

        Args:
            name: Optional custom backup name
            browsers: Specific browsers to backup, or None for all detected

        Returns:
            Path to created backup file
        """
        # Detect browsers if not specified
        detected = self.detect_browsers()
        if browsers:
            detected = [b for b in detected if b.name in browsers]

        # Create backup data
        timestamp = datetime.now()
        backup_data = {
            "created_at": timestamp.isoformat(),
            "name": name or f"backup_{timestamp.strftime('%Y%m%d_%H%M%S')}",
            "platform": self.platform,
            "privilege_level": self.privilege_level.value,
            "browsers": [],
        }

        # Collect current policies for each browser
        for browser in detected:
            policies = self.adapter.get_current_policies(browser.name)
            backup_data["browsers"].append(
                {
                    "browser": browser.name.value,
                    "display_name": browser.display_name,
                    "version": browser.version,
                    "policy_count": len(policies),
                    "policies": policies,
                    "admin_policy_path": browser.admin_policy_path,
                    "user_policy_path": browser.user_policy_path,
                }
            )

        # Save to backups directory
        backup_dir = Path.home() / ".optimize-browsers" / "backups"
        backup_dir.mkdir(parents=True, exist_ok=True)

        backup_name = backup_data["name"]
        backup_file = backup_dir / f"{backup_name}.json"

        # Ensure unique filename
        counter = 1
        while backup_file.exists():
            backup_file = backup_dir / f"{backup_name}_{counter}.json"
            counter += 1

        with open(backup_file, "w") as f:
            json.dump(backup_data, f, indent=2)

        return backup_file

    def restore_backup(
        self,
        backup_file: str | Path,
        browsers: list[BrowserName] | None = None,
        dry_run: bool = False,
    ) -> OptimizationSummary:
        """
        Restore browser policies from a backup file.

        Args:
            backup_file: Path to backup file
            browsers: Specific browsers to restore, or None for all in backup
            dry_run: If True, show what would change without applying

        Returns:
            OptimizationSummary with restore results
        """
        # Load backup
        backup_file = Path(backup_file)
        with open(backup_file, "r") as f:
            backup_data = json.load(f)

        # Filter browsers if specified
        browsers_to_restore = backup_data["browsers"]
        if browsers:
            browser_names = [b.value for b in browsers]
            browsers_to_restore = [
                b for b in browsers_to_restore if b["browser"] in browser_names
            ]

        # Restore each browser
        results = []
        for browser_data in browsers_to_restore:
            browser_name = BrowserName(browser_data["browser"])
            policies = browser_data["policies"]

            # Detect if browser is currently installed
            detected = [b for b in self.detect_browsers() if b.name == browser_name]
            if not detected:
                results.append(
                    BrowserResult(
                        browser=browser_name,
                        display_name=browser_data["display_name"],
                        success=False,
                        error=f"{browser_data['display_name']} is not currently installed",
                    )
                )
                continue

            browser = detected[0]

            # Apply each policy from backup
            summary = PolicySummary()
            for key, value in policies.items():
                change = self.adapter.apply_policy(
                    browser=browser_name,
                    key=key,
                    value=value,
                    dry_run=dry_run,
                )

                if change.applied or dry_run:
                    if change.previous_value is None:
                        summary.new_settings.append(change)
                    else:
                        summary.updated_settings.append(change)
                elif change.reason_skipped:
                    if "admin" in change.reason_skipped.lower():
                        summary.admin_only_skipped.append(change)
                    else:
                        summary.errors.append(change)
                else:
                    summary.errors.append(change)

            results.append(
                BrowserResult(
                    browser=browser_name,
                    display_name=browser.display_name,
                    summary=summary,
                    success=True,
                )
            )

        return OptimizationSummary(
            profile=f"restore:{backup_data['name']}",
            platform=self.platform,
            privilege_level=self.privilege_level,
            dry_run=dry_run,
            results=results,
        )

    def list_backups(self) -> list[dict[str, Any]]:
        """
        List all available backups.

        Returns:
            List of backup metadata
        """
        backup_dir = Path.home() / ".optimize-browsers" / "backups"
        if not backup_dir.exists():
            return []

        backups = []
        for backup_file in sorted(
            backup_dir.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True
        ):
            try:
                with open(backup_file, "r") as f:
                    data = json.load(f)

                backups.append(
                    {
                        "file_path": str(backup_file),
                        "name": data.get("name", backup_file.stem),
                        "created_at": data.get("created_at"),
                        "platform": data.get("platform"),
                        "browsers": [b["browser"] for b in data.get("browsers", [])],
                        "total_policies": sum(
                            b.get("policy_count", 0) for b in data.get("browsers", [])
                        ),
                        "size_bytes": backup_file.stat().st_size,
                    }
                )
            except Exception:
                continue

        return backups

    def delete_backup(self, backup_file: str | Path) -> bool:
        """
        Delete a backup file.

        Args:
            backup_file: Path to backup file

        Returns:
            True if deleted successfully, False otherwise
        """
        try:
            backup_path = Path(backup_file)
            if backup_path.exists():
                backup_path.unlink()
                return True
            return False
        except Exception:
            return False

    def load_backup_metadata(self, backup_file: str | Path) -> dict[str, Any]:
        """
        Load metadata from a backup file without restoring.

        Args:
            backup_file: Path to backup file

        Returns:
            Backup metadata
        """
        with open(backup_file, "r") as f:
            return json.load(f)
