"""
macOS platform adapter for browser policy management.

Uses multiple mechanisms to apply browser policies:
- Chromium-based: /Library/Managed Preferences/com.google.Chrome.plist (MDM-style)
                  or /Library/Google/Chrome/policies/managed/*.json
- Firefox/Gecko: /Applications/Firefox.app/Contents/Resources/distribution/policies.json

Supports dual-level policy deployment:
- Admin: /Library paths (system-wide, requires root)
- User: ~/Library paths (user-specific, no elevation needed)

Requires root privileges for system-wide (admin) policies.
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from typing import Any

from optimize_browsers.config.models import BrowserName
from optimize_browsers.platforms.base import (
    DetectedBrowser,
    PlatformAdapter,
    PolicyChange,
    PolicyLevel,
    PolicyScope,
    PolicyType,
)


# Browser-specific admin policy paths on macOS (requires root)
BROWSER_ADMIN_POLICY_PATHS = {
    BrowserName.EDGE: "/Library/Microsoft/Edge/policies/managed",
    BrowserName.CHROME: "/Library/Google/Chrome/policies/managed",
    BrowserName.FIREFOX: "/Applications/Firefox.app/Contents/Resources/distribution",
    BrowserName.BRAVE: "/Library/BraveSoftware/Brave/policies/managed",
    BrowserName.OPERA: "/Library/Application Support/Opera/policies/managed",
    BrowserName.VIVALDI: "/Library/Application Support/Vivaldi/policies/managed",
    BrowserName.CHROMIUM: "/Library/Chromium/policies/managed",
    BrowserName.WATERFOX: "/Applications/Waterfox.app/Contents/Resources/distribution",
    BrowserName.ARC: "/Library/Application Support/Arc/policies/managed",
}

# Browser-specific user policy paths on macOS (no elevation needed)
BROWSER_USER_POLICY_PATHS = {
    BrowserName.EDGE: "~/Library/Application Support/Microsoft Edge/policies/managed",
    BrowserName.CHROME: "~/Library/Application Support/Google/Chrome/policies/managed",
    BrowserName.FIREFOX: "~/Library/Application Support/Firefox/distribution",
    BrowserName.BRAVE: "~/Library/Application Support/BraveSoftware/Brave-Browser/policies/managed",
    BrowserName.OPERA: "~/Library/Application Support/com.operasoftware.Opera/policies/managed",
    BrowserName.VIVALDI: "~/Library/Application Support/Vivaldi/policies/managed",
    BrowserName.CHROMIUM: "~/Library/Application Support/Chromium/policies/managed",
    BrowserName.WATERFOX: "~/Library/Application Support/Waterfox/distribution",
    BrowserName.ARC: "~/Library/Application Support/Arc/policies/managed",
}

BROWSER_APP_PATHS = {
    BrowserName.EDGE: [
        "/Applications/Microsoft Edge.app",
    ],
    BrowserName.CHROME: [
        "/Applications/Google Chrome.app",
    ],
    BrowserName.FIREFOX: [
        "/Applications/Firefox.app",
    ],
    BrowserName.BRAVE: [
        "/Applications/Brave Browser.app",
    ],
    BrowserName.OPERA: [
        "/Applications/Opera.app",
    ],
    BrowserName.VIVALDI: [
        "/Applications/Vivaldi.app",
    ],
    BrowserName.CHROMIUM: [
        "/Applications/Chromium.app",
    ],
    BrowserName.WATERFOX: [
        "/Applications/Waterfox.app",
    ],
    BrowserName.ARC: [
        "/Applications/Arc.app",
    ],
}

BROWSER_PROCESS_NAMES = {
    BrowserName.EDGE: "Microsoft Edge",
    BrowserName.CHROME: "Google Chrome",
    BrowserName.FIREFOX: "firefox",
    BrowserName.BRAVE: "Brave Browser",
    BrowserName.OPERA: "Opera",
    BrowserName.VIVALDI: "Vivaldi",
    BrowserName.CHROMIUM: "Chromium",
    BrowserName.WATERFOX: "Waterfox",
    BrowserName.ARC: "Arc",
}

BROWSER_DISPLAY_NAMES = {
    BrowserName.EDGE: "Microsoft Edge",
    BrowserName.CHROME: "Google Chrome",
    BrowserName.FIREFOX: "Mozilla Firefox",
    BrowserName.BRAVE: "Brave Browser",
    BrowserName.OPERA: "Opera Browser",
    BrowserName.VIVALDI: "Vivaldi Browser",
    BrowserName.CHROMIUM: "Chromium",
    BrowserName.WATERFOX: "Waterfox",
    BrowserName.ARC: "Arc Browser",
}

POLICY_FILENAME = "optimize-browsers.json"


class MacOSAdapter(PlatformAdapter):
    """
    macOS platform adapter using JSON files for browser policies.
    
    Supports dual-level policy deployment:
    - Admin: /Library paths (system-wide, requires root)
    - User: ~/Library paths (user-specific, no elevation needed)
    """
    
    @property
    def platform_name(self) -> str:
        return "macos"
    
    def is_admin(self) -> bool:
        """Check if running as root."""
        return os.geteuid() == 0
    
    def detect_browsers(self) -> list[DetectedBrowser]:
        """Detect all installed browsers on macOS."""
        browsers = []
        
        for browser_name in BrowserName:
            # Skip Windows-only browsers
            if browser_name == BrowserName.OPERA_GX:
                continue
            
            app_path = self._find_app(browser_name)
            if app_path:
                version = self.get_browser_version(browser_name)
                is_running = self.is_browser_running(browser_name)
                has_policies = self._has_policies(browser_name)
                
                browsers.append(DetectedBrowser(
                    name=browser_name,
                    display_name=BROWSER_DISPLAY_NAMES.get(browser_name, browser_name.value),
                    version=version,
                    executable_path=app_path,
                    is_running=is_running,
                    has_policies=has_policies,
                    engine="Gecko" if browser_name in (BrowserName.FIREFOX, BrowserName.WATERFOX) else "Chromium",
                    admin_policy_path=self.get_admin_policy_path(browser_name),
                    user_policy_path=self.get_user_policy_path(browser_name),
                ))
        
        return browsers
    
    def _find_app(self, browser: BrowserName) -> str | None:
        """Find the app bundle path for a browser."""
        paths = BROWSER_APP_PATHS.get(browser, [])
        for path in paths:
            if Path(path).exists():
                return path
        return None
    
    def _has_policies(self, browser: BrowserName) -> bool:
        """Check if a browser has policies applied (admin or user level)."""
        admin_path = self._get_policy_file_path(browser, PolicyLevel.ADMIN)
        user_path = self._get_policy_file_path(browser, PolicyLevel.USER)
        
        if admin_path and admin_path.exists():
            return True
        if user_path and user_path.exists():
            return True
        return False
    
    def _get_policy_file_path(
        self,
        browser: BrowserName,
        level: PolicyLevel | None = None,
    ) -> Path | None:
        """Get the policy file path for a browser at the specified level."""
        if level is None:
            level = self.privilege_level
        
        if level == PolicyLevel.ADMIN:
            base_path = BROWSER_ADMIN_POLICY_PATHS.get(browser)
        else:
            base_path = BROWSER_USER_POLICY_PATHS.get(browser)
            if base_path:
                base_path = os.path.expanduser(base_path)
        
        if not base_path:
            return None
        
        # Firefox/Gecko uses policies.json directly
        if browser in (BrowserName.FIREFOX, BrowserName.WATERFOX):
            return Path(base_path) / "policies.json"
        
        # Chromium-based uses managed folder with our policy file
        return Path(base_path) / POLICY_FILENAME
    
    def get_admin_policy_path(self, browser: BrowserName) -> str:
        """Get the admin-level policy path for a browser."""
        path = self._get_policy_file_path(browser, PolicyLevel.ADMIN)
        return str(path) if path else ""
    
    def get_user_policy_path(self, browser: BrowserName) -> str:
        """Get the user-level policy path for a browser."""
        path = self._get_policy_file_path(browser, PolicyLevel.USER)
        return str(path) if path else ""
        """Get the policy file path for a browser."""
        base_path = BROWSER_POLICY_PATHS.get(browser)
        if not base_path:
            return None
        
        # Firefox/Gecko uses policies.json directly
        if browser in (BrowserName.FIREFOX, BrowserName.WATERFOX):
            return Path(base_path) / "policies.json"
        
        # Chromium-based uses managed folder with our policy file
        return Path(base_path) / POLICY_FILENAME
    
    def _load_existing_policies(
        self,
        browser: BrowserName,
        level: PolicyLevel | None = None,
    ) -> dict[str, Any]:
        """Load existing policies from file at the specified level."""
        policy_file = self._get_policy_file_path(browser, level)
        if not policy_file or not policy_file.exists():
            return {}
        
        try:
            with open(policy_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                if browser in (BrowserName.FIREFOX, BrowserName.WATERFOX):
                    return data.get("policies", {})
                return data
        except (json.JSONDecodeError, IOError):
            return {}
    
    def _save_policies(
        self,
        browser: BrowserName,
        policies: dict[str, Any],
        level: PolicyLevel | None = None,
        dry_run: bool = False,
    ) -> bool:
        """Save policies to file at the specified level."""
        policy_file = self._get_policy_file_path(browser, level)
        if not policy_file:
            return False
        
        if dry_run:
            return True
        
        # Ensure directory exists
        policy_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Firefox wraps policies
        if browser in (BrowserName.FIREFOX, BrowserName.WATERFOX):
            data = {"policies": policies}
        else:
            data = policies
        
        try:
            with open(policy_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            return True
        except IOError:
            return False
    
    def get_current_policies(
        self,
        browser: BrowserName,
        level: PolicyLevel | None = None,
    ) -> dict[str, Any]:
        """Get current policy settings from JSON file at the specified level."""
        return self._load_existing_policies(browser, level)
    
    def apply_policy(
        self,
        browser: BrowserName,
        key: str,
        value: Any,
        value_type: PolicyType,
        scope: PolicyScope = PolicyScope.BOTH,
        dry_run: bool = False,
    ) -> PolicyChange:
        """
        Apply a single policy to the JSON file.
        
        Supports dual-level deployment:
        - Admin (root): Writes to /Library paths
        - User: Writes to ~/Library paths
        """
        level = self.privilege_level
        policy_path = str(self._get_policy_file_path(browser, level) or "")
        
        # Get previous value for comparison
        current_policies = self._load_existing_policies(browser, level)
        previous_value = current_policies.get(key)
        
        change = PolicyChange(
            browser=browser,
            key=key,
            value=value,
            value_type=value_type,
            path=policy_path,
            dry_run=dry_run,
            previous_value=previous_value,
            level=level,
            scope=scope,
        )
        
        # Check if this is an admin-only policy running as user
        if scope == PolicyScope.ADMIN_ONLY and not self.is_admin():
            change.reason_skipped = "Requires root privileges (admin-only policy)"
            return change
        
        if dry_run:
            change.applied = True
            return change
        
        try:
            policies = self._load_existing_policies(browser, level)
            
            if value_type == PolicyType.BOOL:
                policies[key] = bool(value)
            elif value_type == PolicyType.DWORD:
                policies[key] = int(value)
            else:
                policies[key] = value
            
            if self._save_policies(browser, policies, level):
                change.applied = True
            else:
                change.error = "Failed to save policy file"
        except PermissionError:
            if level == PolicyLevel.ADMIN:
                change.reason_skipped = "Permission denied - run with sudo for admin policies"
            else:
                change.error = "Permission denied writing to user policy file"
        except Exception as e:
            change.error = str(e)
        
        return change
    
    def remove_policy(
        self,
        browser: BrowserName,
        key: str,
        level: PolicyLevel | None = None,
        dry_run: bool = False,
    ) -> PolicyChange:
        """Remove a single policy from the JSON file at the specified level."""
        if level is None:
            level = self.privilege_level
        
        policy_path = str(self._get_policy_file_path(browser, level) or "")
        
        change = PolicyChange(
            browser=browser,
            key=key,
            value=None,
            value_type=PolicyType.DWORD,
            path=policy_path,
            dry_run=dry_run,
            level=level,
        )
        
        if dry_run:
            change.applied = True
            return change
        
        if level == PolicyLevel.ADMIN and not self.is_admin():
            change.reason_skipped = "Root privileges required for admin policies"
            return change
        
        try:
            policies = self._load_existing_policies(browser, level)
            if key in policies:
                change.previous_value = policies[key]
                del policies[key]
                if self._save_policies(browser, policies, level):
                    change.applied = True
                else:
                    change.error = "Failed to save policy file"
            else:
                change.applied = True
        except PermissionError:
            change.reason_skipped = "Permission denied"
        except Exception as e:
            change.error = str(e)
        
        return change
    
    def remove_all_policies(
        self,
        browser: BrowserName,
        level: PolicyLevel | None = None,
        dry_run: bool = False,
    ) -> list[PolicyChange]:
        """Remove all managed policies for a browser at the specified level."""
        if level is None:
            level = self.privilege_level
        
        changes = []
        policy_file = self._get_policy_file_path(browser, level)
        
        if policy_file and policy_file.exists():
            current_policies = self.get_current_policies(browser, level)
            for key in current_policies:
                change = self.remove_policy(browser, key, level, dry_run)
                changes.append(change)
            
            if not dry_run and policy_file.exists():
                try:
                    policy_file.unlink()
                except (IOError, PermissionError):
                    pass
        
        return changes
    
    def get_policy_path(self, browser: BrowserName) -> str:
        """Get the policy file path for a browser."""
        policy_file = self._get_policy_file_path(browser)
        return str(policy_file) if policy_file else ""
    
    def is_browser_running(self, browser: BrowserName) -> bool:
        """Check if a browser process is running."""
        process_name = BROWSER_PROCESS_NAMES.get(browser)
        if not process_name:
            return False
        
        try:
            result = subprocess.run(
                ["pgrep", "-x", process_name],
                capture_output=True,
            )
            return result.returncode == 0
        except Exception:
            return False
    
    def get_browser_version(self, browser: BrowserName) -> str | None:
        """Get browser version from app bundle."""
        app_path = self._find_app(browser)
        if not app_path:
            return None
        
        plist_path = Path(app_path) / "Contents" / "Info.plist"
        if not plist_path.exists():
            return None
        
        try:
            result = subprocess.run(
                ["defaults", "read", str(plist_path), "CFBundleShortVersionString"],
                capture_output=True,
                text=True,
            )
            return result.stdout.strip() if result.returncode == 0 else None
        except Exception:
            return None
