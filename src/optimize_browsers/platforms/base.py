"""
Abstract base class for platform-specific browser policy adapters.

Each platform (Windows, Linux, macOS) implements this interface
to apply browser policies using the appropriate mechanism.
Supports both admin-level and user-level policy deployment.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from optimize_browsers.config.models import BrowserName


class PolicyType(str, Enum):
    """Types of policy values."""
    DWORD = "dword"      # Integer (Windows DWORD, JSON number)
    STRING = "string"    # String value
    BOOL = "bool"        # Boolean
    LIST = "list"        # Array/list
    DICT = "dict"        # Dictionary/object


class PolicyLevel(str, Enum):
    """Policy deployment level."""
    ADMIN = "admin"   # System-wide (HKLM, /etc/opt)
    USER = "user"     # User-specific (HKCU, ~/.config)


class PolicyScope(str, Enum):
    """Which privilege level a policy applies to."""
    ADMIN_ONLY = "admin_only"     # Only applies with admin privileges
    USER_ONLY = "user_only"       # Only applies at user level
    BOTH = "both"                 # Can apply at either level


@dataclass
class PolicyChange:
    """Represents a single policy change with detailed tracking."""
    browser: BrowserName
    key: str
    value: Any
    value_type: PolicyType
    path: str
    level: PolicyLevel = PolicyLevel.ADMIN
    scope: PolicyScope = PolicyScope.BOTH
    applied: bool = False
    dry_run: bool = False
    error: str | None = None
    previous_value: Any = None
    reason_skipped: str | None = None
    
    @property
    def was_changed(self) -> bool:
        """Check if the value was actually changed (or would be in dry-run)."""
        is_applied = self.applied or self.dry_run
        return is_applied and self.previous_value != self.value and self.previous_value is not None
    
    @property
    def is_new(self) -> bool:
        """Check if this is a new policy (no previous value)."""
        is_applied = self.applied or self.dry_run
        return self.previous_value is None and is_applied


@dataclass
class PolicySummary:
    """Summary of policy changes with detailed tracking."""
    applied: list[PolicyChange] = field(default_factory=list)
    skipped: list[PolicyChange] = field(default_factory=list)
    failed: list[PolicyChange] = field(default_factory=list)
    unchanged: list[PolicyChange] = field(default_factory=list)
    
    @property
    def new_settings(self) -> list[PolicyChange]:
        """Settings that were newly applied (no previous value)."""
        return [p for p in self.applied if p.is_new]
    
    @property
    def updated_settings(self) -> list[PolicyChange]:
        """Settings that were changed from a previous value."""
        return [p for p in self.applied if p.was_changed and not p.is_new]
    
    @property
    def admin_only_skipped(self) -> list[PolicyChange]:
        """Settings skipped because admin access is required."""
        return [p for p in self.skipped if p.scope == PolicyScope.ADMIN_ONLY]
    
    def total_applied(self) -> int:
        return len(self.applied)
    
    def total_skipped(self) -> int:
        return len(self.skipped)
    
    def total_failed(self) -> int:
        return len(self.failed)


@dataclass
class DetectedBrowser:
    """Information about a detected browser installation."""
    name: BrowserName
    display_name: str
    version: str | None
    executable_path: str
    is_running: bool
    has_policies: bool
    engine: str
    admin_policy_path: str | None = None
    user_policy_path: str | None = None


class PlatformAdapter(ABC):
    """
    Abstract base class for platform-specific operations.
    
    Supports dual-level policy deployment:
    - Admin level: System-wide policies requiring elevated privileges
    - User level: User-specific policies that work without elevation
    """
    
    @property
    @abstractmethod
    def platform_name(self) -> str:
        """Return the platform name (e.g., 'windows', 'linux', 'macos')."""
        pass
    
    @abstractmethod
    def is_admin(self) -> bool:
        """Check if running with administrator/root privileges."""
        pass
    
    @property
    def privilege_level(self) -> PolicyLevel:
        """Get the current privilege level."""
        return PolicyLevel.ADMIN if self.is_admin() else PolicyLevel.USER
    
    @abstractmethod
    def detect_browsers(self) -> list[DetectedBrowser]:
        """Detect all installed browsers on this platform."""
        pass
    
    @abstractmethod
    def get_current_policies(
        self,
        browser: BrowserName,
        level: PolicyLevel | None = None,
    ) -> dict[str, Any]:
        """
        Get current policy settings for a browser.
        
        Args:
            browser: The browser to check
            level: Specific level to check, or None for current privilege level
            
        Returns:
            Dictionary of policy key -> value
        """
        pass
    
    @abstractmethod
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
        Apply a single policy setting.
        
        Automatically uses admin or user level based on current privileges.
        If scope is ADMIN_ONLY and not admin, the policy is skipped.
        """
        pass
    
    @abstractmethod
    def remove_policy(
        self,
        browser: BrowserName,
        key: str,
        level: PolicyLevel | None = None,
        dry_run: bool = False,
    ) -> PolicyChange:
        """Remove a single policy setting."""
        pass
    
    @abstractmethod
    def remove_all_policies(
        self,
        browser: BrowserName,
        level: PolicyLevel | None = None,
        dry_run: bool = False,
    ) -> list[PolicyChange]:
        """Remove all managed policies for a browser."""
        pass
    
    def apply_policies(
        self,
        browser: BrowserName,
        policies: dict[str, tuple[Any, PolicyType, PolicyScope]],
        dry_run: bool = False,
    ) -> PolicySummary:
        """
        Apply multiple policies at once with detailed tracking.
        
        Args:
            browser: Target browser
            policies: Dict of key -> (value, type, scope)
            dry_run: If True, don't actually apply
            
        Returns:
            PolicySummary with categorized results
        """
        summary = PolicySummary()
        
        for key, (value, value_type, scope) in policies.items():
            change = self.apply_policy(browser, key, value, value_type, scope, dry_run)
            
            if change.applied or change.dry_run:
                if change.was_changed or change.is_new or change.dry_run:
                    summary.applied.append(change)
                else:
                    summary.unchanged.append(change)
            elif change.reason_skipped:
                summary.skipped.append(change)
            elif change.error:
                summary.failed.append(change)
        
        return summary
    
    @abstractmethod
    def get_admin_policy_path(self, browser: BrowserName) -> str:
        """Get the admin-level policy storage path for a browser."""
        pass
    
    @abstractmethod
    def get_user_policy_path(self, browser: BrowserName) -> str:
        """Get the user-level policy storage path for a browser."""
        pass
    
    def get_policy_path(self, browser: BrowserName) -> str:
        """Get the policy path for current privilege level."""
        if self.is_admin():
            return self.get_admin_policy_path(browser)
        return self.get_user_policy_path(browser)
    
    @abstractmethod
    def is_browser_running(self, browser: BrowserName) -> bool:
        """Check if a browser is currently running."""
        pass
    
    @abstractmethod
    def get_browser_version(self, browser: BrowserName) -> str | None:
        """Get the installed version of a browser."""
        pass
