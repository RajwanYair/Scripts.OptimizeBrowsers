r"""
Windows platform adapter for browser policy management.

Uses Windows Registry to apply browser policies via:
- HKLM:\SOFTWARE\Policies\{Vendor}\{Browser} for machine-wide policies (admin)
- HKCU:\SOFTWARE\Policies\{Vendor}\{Browser} for user-specific policies

Supports dual-level deployment:
- Admin level requires administrator privileges for HKLM modifications
- User level works without elevation using HKCU
"""

from __future__ import annotations

import os
import subprocess
import winreg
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


# Browser-specific registry paths
BROWSER_POLICY_PATHS = {
    BrowserName.EDGE: r"SOFTWARE\Policies\Microsoft\Edge",
    BrowserName.CHROME: r"SOFTWARE\Policies\Google\Chrome",
    BrowserName.FIREFOX: r"SOFTWARE\Policies\Mozilla\Firefox",
    BrowserName.BRAVE: r"SOFTWARE\Policies\BraveSoftware\Brave",
    BrowserName.OPERA: r"SOFTWARE\Policies\Opera Software\Opera",
    BrowserName.OPERA_GX: r"SOFTWARE\Policies\Opera Software\Opera GX",
    BrowserName.VIVALDI: r"SOFTWARE\Policies\Vivaldi",
    BrowserName.ARC: r"SOFTWARE\Policies\Arc",
    BrowserName.WATERFOX: r"SOFTWARE\Policies\Waterfox",
    BrowserName.CHROMIUM: r"SOFTWARE\Policies\Chromium",
}

BROWSER_EXECUTABLE_PATHS = {
    BrowserName.EDGE: [
        r"{ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe",
        r"{ProgramFiles}\Microsoft\Edge\Application\msedge.exe",
        r"{LocalAppData}\Microsoft\Edge\Application\msedge.exe",
    ],
    BrowserName.CHROME: [
        r"{ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
        r"{ProgramFiles}\Google\Chrome\Application\chrome.exe",
        r"{LocalAppData}\Google\Chrome\Application\chrome.exe",
    ],
    BrowserName.FIREFOX: [
        r"{ProgramFiles}\Mozilla Firefox\firefox.exe",
        r"{ProgramFiles(x86)}\Mozilla Firefox\firefox.exe",
    ],
    BrowserName.BRAVE: [
        r"{LocalAppData}\BraveSoftware\Brave-Browser\Application\brave.exe",
        r"{ProgramFiles}\BraveSoftware\Brave-Browser\Application\brave.exe",
    ],
    BrowserName.OPERA: [
        r"{LocalAppData}\Programs\Opera\opera.exe",
        r"{ProgramFiles}\Opera\opera.exe",
    ],
    BrowserName.OPERA_GX: [
        r"{LocalAppData}\Programs\Opera GX\opera.exe",
    ],
    BrowserName.VIVALDI: [
        r"{LocalAppData}\Vivaldi\Application\vivaldi.exe",
        r"{ProgramFiles}\Vivaldi\Application\vivaldi.exe",
    ],
    BrowserName.ARC: [
        r"{LocalAppData}\Programs\Arc\Arc.exe",
    ],
    BrowserName.WATERFOX: [
        r"{ProgramFiles}\Waterfox\waterfox.exe",
        r"{ProgramFiles(x86)}\Waterfox\waterfox.exe",
    ],
    BrowserName.CHROMIUM: [
        r"{LocalAppData}\Chromium\Application\chrome.exe",
        r"{ProgramFiles}\Chromium\Application\chrome.exe",
    ],
}

BROWSER_PROCESS_NAMES = {
    BrowserName.EDGE: "msedge",
    BrowserName.CHROME: "chrome",
    BrowserName.FIREFOX: "firefox",
    BrowserName.BRAVE: "brave",
    BrowserName.OPERA: "opera",
    BrowserName.OPERA_GX: "opera",
    BrowserName.VIVALDI: "vivaldi",
    BrowserName.ARC: "Arc",
    BrowserName.WATERFOX: "waterfox",
    BrowserName.CHROMIUM: "chrome",
}

BROWSER_DISPLAY_NAMES = {
    BrowserName.EDGE: "Microsoft Edge",
    BrowserName.CHROME: "Google Chrome",
    BrowserName.FIREFOX: "Mozilla Firefox",
    BrowserName.BRAVE: "Brave Browser",
    BrowserName.OPERA: "Opera Browser",
    BrowserName.OPERA_GX: "Opera GX",
    BrowserName.VIVALDI: "Vivaldi Browser",
    BrowserName.ARC: "Arc Browser",
    BrowserName.WATERFOX: "Waterfox",
    BrowserName.CHROMIUM: "Chromium",
}


def expand_path(path: str) -> str:
    """Expand environment variables in a path."""
    # Custom variable expansion for Windows paths
    path = path.replace("{ProgramFiles(x86)}", os.environ.get("ProgramFiles(x86)", ""))
    path = path.replace("{ProgramFiles}", os.environ.get("ProgramFiles", ""))
    path = path.replace("{LocalAppData}", os.environ.get("LocalAppData", ""))
    path = path.replace("{AppData}", os.environ.get("AppData", ""))
    return path


class WindowsAdapter(PlatformAdapter):
    """
    Windows platform adapter using Registry for browser policies.
    
    Supports dual-level policy deployment:
    - Admin: HKLM (system-wide, requires elevation)
    - User: HKCU (user-specific, no elevation needed)
    """
    
    @property
    def platform_name(self) -> str:
        return "windows"
    
    def is_admin(self) -> bool:
        """Check if running with administrator privileges."""
        try:
            import ctypes
            return ctypes.windll.shell32.IsUserAnAdmin() != 0
        except Exception:
            return False
    
    def detect_browsers(self) -> list[DetectedBrowser]:
        """Detect all installed browsers on Windows."""
        browsers = []
        
        for browser_name in BrowserName:
            executable = self._find_executable(browser_name)
            if executable:
                version = self.get_browser_version(browser_name)
                is_running = self.is_browser_running(browser_name)
                has_policies = self._has_policies(browser_name)
                
                browsers.append(DetectedBrowser(
                    name=browser_name,
                    display_name=BROWSER_DISPLAY_NAMES.get(browser_name, browser_name.value),
                    version=version,
                    executable_path=executable,
                    is_running=is_running,
                    has_policies=has_policies,
                    engine="Gecko" if browser_name in (BrowserName.FIREFOX, BrowserName.WATERFOX) else "Chromium",
                    admin_policy_path=self.get_admin_policy_path(browser_name),
                    user_policy_path=self.get_user_policy_path(browser_name),
                ))
        
        return browsers
    
    def _find_executable(self, browser: BrowserName) -> str | None:
        """Find the executable path for a browser."""
        paths = BROWSER_EXECUTABLE_PATHS.get(browser, [])
        for path_template in paths:
            path = expand_path(path_template)
            if Path(path).exists():
                return path
        return None
    
    def _has_policies(self, browser: BrowserName) -> bool:
        """Check if a browser has policies applied (admin or user level)."""
        policy_path = BROWSER_POLICY_PATHS.get(browser)
        if not policy_path:
            return False
        
        # Check admin level (HKLM)
        try:
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, policy_path, 0, winreg.KEY_READ)
            winreg.CloseKey(key)
            return True
        except WindowsError:
            pass
        
        # Check user level (HKCU)
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, policy_path, 0, winreg.KEY_READ)
            winreg.CloseKey(key)
            return True
        except WindowsError:
            pass
        
        return False
    
    def get_current_policies(
        self,
        browser: BrowserName,
        level: PolicyLevel | None = None,
    ) -> dict[str, Any]:
        """
        Get current policy settings from registry.
        
        Args:
            browser: Browser to check
            level: Specific level (ADMIN/USER) or None for both merged
        """
        policies = {}
        policy_path = BROWSER_POLICY_PATHS.get(browser)
        
        if not policy_path:
            return policies
        
        # Determine which hives to check
        hives_to_check = []
        if level == PolicyLevel.ADMIN or level is None:
            hives_to_check.append((winreg.HKEY_LOCAL_MACHINE, PolicyLevel.ADMIN))
        if level == PolicyLevel.USER or level is None:
            hives_to_check.append((winreg.HKEY_CURRENT_USER, PolicyLevel.USER))
        
        for hive, _ in hives_to_check:
            try:
                key = winreg.OpenKey(hive, policy_path, 0, winreg.KEY_READ)
                
                i = 0
                while True:
                    try:
                        name, value, _ = winreg.EnumValue(key, i)
                        policies[name] = value
                        i += 1
                    except WindowsError:
                        break
                
                winreg.CloseKey(key)
            except WindowsError:
                pass
        
        return policies
    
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
        Apply a single policy to the registry.
        
        Automatically uses admin (HKLM) or user (HKCU) level based on:
        - Current privileges
        - Policy scope restrictions
        """
        policy_path = BROWSER_POLICY_PATHS.get(browser)
        is_admin = self.is_admin()
        
        # Determine which level to use
        if is_admin:
            level = PolicyLevel.ADMIN
            hive = winreg.HKEY_LOCAL_MACHINE
            full_path = f"HKLM:\\{policy_path}"
        else:
            level = PolicyLevel.USER
            hive = winreg.HKEY_CURRENT_USER
            full_path = f"HKCU:\\{policy_path}"
        
        # Get current value for comparison
        current_policies = self.get_current_policies(browser, level)
        previous_value = current_policies.get(key)
        
        change = PolicyChange(
            browser=browser,
            key=key,
            value=value,
            value_type=value_type,
            path=full_path,
            level=level,
            scope=scope,
            dry_run=dry_run,
            previous_value=previous_value,
        )
        
        # Check scope restrictions
        if scope == PolicyScope.ADMIN_ONLY and not is_admin:
            change.reason_skipped = "Requires administrator privileges (admin-only policy)"
            return change
        
        if scope == PolicyScope.USER_ONLY and is_admin:
            # For user-only policies when running as admin, apply to HKCU anyway
            hive = winreg.HKEY_CURRENT_USER
            level = PolicyLevel.USER
            full_path = f"HKCU:\\{policy_path}"
            change.path = full_path
            change.level = level
        
        if dry_run:
            change.applied = True
            return change
        
        try:
            # Ensure path exists
            try:
                reg_key = winreg.OpenKey(
                    hive, 
                    policy_path, 
                    0, 
                    winreg.KEY_WRITE
                )
            except WindowsError:
                reg_key = winreg.CreateKey(hive, policy_path)
            
            # Determine registry type
            if value_type == PolicyType.DWORD:
                reg_type = winreg.REG_DWORD
                reg_value = int(value)
            elif value_type == PolicyType.STRING:
                reg_type = winreg.REG_SZ
                reg_value = str(value)
            elif value_type == PolicyType.BOOL:
                reg_type = winreg.REG_DWORD
                reg_value = 1 if value else 0
            else:
                reg_type = winreg.REG_SZ
                reg_value = str(value)
            
            winreg.SetValueEx(reg_key, key, 0, reg_type, reg_value)
            winreg.CloseKey(reg_key)
            
            change.applied = True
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
        """Remove a single policy from the registry."""
        policy_path = BROWSER_POLICY_PATHS.get(browser)
        
        # Determine level if not specified
        if level is None:
            level = self.privilege_level
        
        if level == PolicyLevel.ADMIN:
            hive = winreg.HKEY_LOCAL_MACHINE
            full_path = f"HKLM:\\{policy_path}"
        else:
            hive = winreg.HKEY_CURRENT_USER
            full_path = f"HKCU:\\{policy_path}"
        
        change = PolicyChange(
            browser=browser,
            key=key,
            value=None,
            value_type=PolicyType.DWORD,
            path=full_path,
            level=level,
            dry_run=dry_run,
        )
        
        if dry_run:
            change.applied = True
            return change
        
        # Check privileges for admin level
        if level == PolicyLevel.ADMIN and not self.is_admin():
            change.error = "Administrator privileges required for admin-level policies"
            return change
        
        try:
            reg_key = winreg.OpenKey(
                hive,
                policy_path,
                0,
                winreg.KEY_WRITE
            )
            winreg.DeleteValue(reg_key, key)
            winreg.CloseKey(reg_key)
            change.applied = True
        except WindowsError as e:
            if e.winerror != 2:  # ERROR_FILE_NOT_FOUND is OK
                change.error = str(e)
            else:
                change.applied = True
        
        return change
    
    def remove_all_policies(
        self,
        browser: BrowserName,
        level: PolicyLevel | None = None,
        dry_run: bool = False,
    ) -> list[PolicyChange]:
        """Remove all managed policies for a browser."""
        changes = []
        
        # Determine level if not specified
        if level is None:
            level = self.privilege_level
        
        current_policies = self.get_current_policies(browser, level)
        
        for key in current_policies:
            change = self.remove_policy(browser, key, level, dry_run)
            changes.append(change)
        
        return changes
    
    def get_admin_policy_path(self, browser: BrowserName) -> str:
        """Get the admin-level (HKLM) policy path for a browser."""
        policy_path = BROWSER_POLICY_PATHS.get(browser, "")
        return f"HKLM:\\{policy_path}"
    
    def get_user_policy_path(self, browser: BrowserName) -> str:
        """Get the user-level (HKCU) policy path for a browser."""
        policy_path = BROWSER_POLICY_PATHS.get(browser, "")
        return f"HKCU:\\{policy_path}"
    
    def get_policy_path(self, browser: BrowserName) -> str:
        """Get the policy path for current privilege level."""
        if self.is_admin():
            return self.get_admin_policy_path(browser)
        return self.get_user_policy_path(browser)
    
    def is_browser_running(self, browser: BrowserName) -> bool:
        """Check if a browser process is running."""
        process_name = BROWSER_PROCESS_NAMES.get(browser)
        if not process_name:
            return False
        
        try:
            result = subprocess.run(
                ["tasklist", "/FI", f"IMAGENAME eq {process_name}.exe"],
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            return process_name.lower() in result.stdout.lower()
        except Exception:
            return False
    
    def get_browser_version(self, browser: BrowserName) -> str | None:
        """Get browser version from executable."""
        executable = self._find_executable(browser)
        if not executable:
            return None
        
        try:
            # Use PowerShell to get file version
            result = subprocess.run(
                [
                    "powershell", "-NoProfile", "-Command",
                    f"(Get-Item '{executable}').VersionInfo.ProductVersion"
                ],
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            version = result.stdout.strip()
            return version if version else None
        except Exception:
            return None
