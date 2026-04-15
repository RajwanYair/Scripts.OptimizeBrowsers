"""
Optimization profiles with BKM (Best Known Methods) settings.

Each profile defines browser-specific settings for optimal performance,
resource usage, or enterprise compliance.

Settings are organized by PolicyScope:
- BOTH: Can apply at admin or user level
- ADMIN_ONLY: Requires admin/root privileges
- USER_ONLY: Only applies at user level
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from optimize_browsers.config.models import BrowserName
from optimize_browsers.core import extensions
from optimize_browsers.platforms.base import PolicyScope, PolicyType


class ProfileName(str, Enum):
    """Available optimization profile names."""

    HIGHEST_PERFORMANCE = "highest_performance"
    BALANCED = "balanced"
    RESOURCE_MIN = "resource_min"
    ENTERPRISE = "enterprise"
    PRIVACY = "privacy"  # Privacy-focused with WebRTC leak prevention
    EXTENSION_SECURITY = "extension_security"  # Extension management & security


@dataclass
class BrowserSettings:
    """
    Settings for a specific browser.

    Each policy has: (value, PolicyType, PolicyScope)
    """

    policies: dict[str, tuple[Any, PolicyType, PolicyScope]] = field(
        default_factory=dict
    )

    def add(
        self,
        key: str,
        value: Any,
        policy_type: PolicyType,
        scope: PolicyScope = PolicyScope.BOTH,
    ) -> "BrowserSettings":
        """Add a policy setting."""
        self.policies[key] = (value, policy_type, scope)
        return self

    def add_admin(
        self, key: str, value: Any, policy_type: PolicyType
    ) -> "BrowserSettings":
        """Add an admin-only policy setting."""
        return self.add(key, value, policy_type, PolicyScope.ADMIN_ONLY)

    def add_user(
        self, key: str, value: Any, policy_type: PolicyType
    ) -> "BrowserSettings":
        """Add a user-level policy setting."""
        return self.add(key, value, policy_type, PolicyScope.USER_ONLY)


@dataclass
class Profile:
    """Optimization profile with browser-specific settings."""

    name: ProfileName
    description: str
    settings: dict[BrowserName, BrowserSettings] = field(default_factory=dict)

    def get_settings(
        self, browser: BrowserName
    ) -> dict[str, tuple[Any, PolicyType, PolicyScope]]:
        """Get settings for a specific browser."""
        browser_settings = self.settings.get(browser)
        return browser_settings.policies if browser_settings else {}

    def get_admin_only_count(self, browser: BrowserName) -> int:
        """Count settings that require admin privileges."""
        settings = self.get_settings(browser)
        return sum(
            1
            for _, (_, _, scope) in settings.items()
            if scope == PolicyScope.ADMIN_ONLY
        )

    def get_user_applicable_count(self, browser: BrowserName) -> int:
        """Count settings that can apply at user level."""
        settings = self.get_settings(browser)
        return sum(
            1
            for _, (_, _, scope) in settings.items()
            if scope in (PolicyScope.BOTH, PolicyScope.USER_ONLY)
        )


# ============================================================================
# CHROMIUM-BASED BROWSER SETTINGS (Common base)
# ============================================================================


def _chromium_highest_performance() -> BrowserSettings:
    """Common Chromium settings for highest performance."""
    return BrowserSettings(
        policies={
            # These settings work at both admin and user level
            "HardwareAccelerationModeEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "BackgroundModeEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "NetworkPredictionOptions": (
                0,
                PolicyType.DWORD,
                PolicyScope.BOTH,
            ),  # Always predict
            "TabDiscardingEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            # DNS over HTTPS for faster, encrypted DNS
            "DnsOverHttpsMode": ("automatic", PolicyType.STRING, PolicyScope.BOTH),
            # JavaScript JIT for performance
            "JavaScriptJitEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
        }
    )


def _chromium_balanced() -> BrowserSettings:
    """Common Chromium settings for balanced performance."""
    return BrowserSettings(
        policies={
            "HardwareAccelerationModeEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "BackgroundModeEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "NetworkPredictionOptions": (
                1,
                PolicyType.DWORD,
                PolicyScope.BOTH,
            ),  # WiFi only
            "TabDiscardingEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "DnsOverHttpsMode": ("automatic", PolicyType.STRING, PolicyScope.BOTH),
            "JavaScriptJitEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
        }
    )


def _chromium_resource_min() -> BrowserSettings:
    """Common Chromium settings for minimum resource usage."""
    return BrowserSettings(
        policies={
            "HardwareAccelerationModeEnabled": (0, PolicyType.DWORD, PolicyScope.BOTH),
            "BackgroundModeEnabled": (0, PolicyType.DWORD, PolicyScope.BOTH),
            "NetworkPredictionOptions": (
                2,
                PolicyType.DWORD,
                PolicyScope.BOTH,
            ),  # Never predict
            "TabDiscardingEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            # Disable features to save resources
            "DefaultWebBluetoothGuardSetting": (
                2,
                PolicyType.DWORD,
                PolicyScope.BOTH,
            ),  # Block
            "DefaultWebUsbGuardSetting": (
                2,
                PolicyType.DWORD,
                PolicyScope.BOTH,
            ),  # Block
        }
    )


def _chromium_enterprise() -> BrowserSettings:
    """Common Chromium settings for enterprise use."""
    return BrowserSettings(
        policies={
            "HardwareAccelerationModeEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "BackgroundModeEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "NetworkPredictionOptions": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "TabDiscardingEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "BrowserSignin": (
                1,
                PolicyType.DWORD,
                PolicyScope.ADMIN_ONLY,
            ),  # Enterprise policy
            "SyncDisabled": (0, PolicyType.DWORD, PolicyScope.ADMIN_ONLY),
            "DnsOverHttpsMode": ("automatic", PolicyType.STRING, PolicyScope.BOTH),
            # Security settings
            "SSLVersionMin": ("tls1.2", PolicyType.STRING, PolicyScope.ADMIN_ONLY),
            # WebRTC IP Leak Prevention - prevent local IP exposure via WebRTC
            "WebRtcIPHandling": (
                "disable_non_proxied_udp",
                PolicyType.STRING,
                PolicyScope.BOTH,
            ),
            "WebRtcLocalIpsAllowedUrls": ([], PolicyType.LIST, PolicyScope.ADMIN_ONLY),
        }
    )


# ============================================================================
# GECKO-BASED BROWSER SETTINGS
# ============================================================================


def _gecko_highest_performance() -> BrowserSettings:
    """Firefox/Gecko settings for highest performance."""
    return BrowserSettings(
        policies={
            "DisableTelemetry": (True, PolicyType.BOOL, PolicyScope.BOTH),
            "EnableTrackingProtection": (
                {"Value": True},
                PolicyType.DICT,
                PolicyScope.BOTH,
            ),
            "HardwareAcceleration": (True, PolicyType.BOOL, PolicyScope.BOTH),
            "NetworkPrediction": (True, PolicyType.BOOL, PolicyScope.BOTH),
            "DisablePocket": (True, PolicyType.BOOL, PolicyScope.BOTH),
            "DisableFirefoxStudies": (True, PolicyType.BOOL, PolicyScope.BOTH),
            "OfferToSaveLogins": (False, PolicyType.BOOL, PolicyScope.BOTH),
            # DNS over HTTPS for faster DNS
            "DNSOverHTTPS": ({"Enabled": True}, PolicyType.DICT, PolicyScope.BOTH),
            # Override first run for faster startup
            "OverrideFirstRunPage": ("", PolicyType.STRING, PolicyScope.BOTH),
            # Performance preferences
            "Preferences": (
                {
                    # Cache settings - large cache for performance
                    "browser.cache.disk.capacity": 1048576,  # 1GB disk cache
                    "browser.cache.memory.capacity": 262144,  # 256MB memory cache
                    "browser.cache.disk.enable": True,
                    "browser.cache.memory.enable": True,
                    "browser.cache.disk.smart_size.enabled": False,  # Use fixed size
                    # Network connection limits - aggressive for speed
                    "network.http.max-connections": 256,
                    "network.http.max-persistent-connections-per-server": 8,
                    "network.http.max-persistent-connections-per-proxy": 32,
                    "network.http.pipelining": True,
                    "network.http.pipelining.maxrequests": 8,
                    "network.http.proxy.pipelining": True,
                    # Tab management
                    "browser.tabs.unloadOnLowMemory": True,
                    "browser.tabs.remote.autostart": True,
                    # WebRender acceleration - force enable for performance
                    "gfx.webrender.all": True,
                    "gfx.webrender.enabled": True,
                    "gfx.webrender.compositor": True,
                    "gfx.webrender.compositor.force-enabled": True,
                    # Hardware acceleration
                    "layers.acceleration.force-enabled": True,
                    "layers.offmainthreadcomposition.enabled": True,
                    "gfx.canvas.accelerated": True,
                    # Additional performance tweaks
                    "browser.sessionstore.interval": 60000,  # Save session less often
                    "dom.ipc.processCount": 8,  # More content processes
                },
                PolicyType.DICT,
                PolicyScope.BOTH,
            ),
        }
    )


def _gecko_balanced() -> BrowserSettings:
    """Firefox/Gecko settings for balanced performance."""
    return BrowserSettings(
        policies={
            "DisableTelemetry": (True, PolicyType.BOOL, PolicyScope.BOTH),
            "EnableTrackingProtection": (
                {"Value": True},
                PolicyType.DICT,
                PolicyScope.BOTH,
            ),
            "HardwareAcceleration": (True, PolicyType.BOOL, PolicyScope.BOTH),
            "NetworkPrediction": (True, PolicyType.BOOL, PolicyScope.BOTH),
            "DNSOverHTTPS": ({"Enabled": True}, PolicyType.DICT, PolicyScope.BOTH),
            "Preferences": (
                {
                    # Cache settings - moderate for balance
                    "browser.cache.disk.capacity": 524288,  # 512MB disk cache
                    "browser.cache.memory.capacity": 131072,  # 128MB memory cache
                    "browser.cache.disk.enable": True,
                    "browser.cache.memory.enable": True,
                    # Network connections - balanced
                    "network.http.max-connections": 128,
                    "network.http.max-persistent-connections-per-server": 6,
                    "network.http.max-persistent-connections-per-proxy": 16,
                    # Tab management
                    "browser.tabs.unloadOnLowMemory": True,
                    "browser.tabs.remote.autostart": True,
                    # WebRender acceleration - enabled but not forced
                    "gfx.webrender.all": True,
                    "gfx.webrender.enabled": True,
                    # Hardware acceleration
                    "layers.acceleration.force-enabled": False,  # Auto-detect
                    "gfx.canvas.accelerated": True,
                    # Session management
                    "browser.sessionstore.interval": 120000,  # 2 minutes
                    "dom.ipc.processCount": 4,  # Moderate process count
                },
                PolicyType.DICT,
                PolicyScope.BOTH,
            ),
        }
    )


def _gecko_resource_min() -> BrowserSettings:
    """Firefox/Gecko settings for minimum resource usage."""
    return BrowserSettings(
        policies={
            "DisableTelemetry": (True, PolicyType.BOOL, PolicyScope.BOTH),
            "EnableTrackingProtection": (
                {"Value": True},
                PolicyType.DICT,
                PolicyScope.BOTH,
            ),
            "HardwareAcceleration": (False, PolicyType.BOOL, PolicyScope.BOTH),
            "NetworkPrediction": (False, PolicyType.BOOL, PolicyScope.BOTH),
            "DisablePocket": (True, PolicyType.BOOL, PolicyScope.BOTH),
            "DisableFirefoxStudies": (True, PolicyType.BOOL, PolicyScope.BOTH),
            # Resource-saving preferences
            "Preferences": (
                {
                    # Cache settings - minimal for low resource usage
                    "browser.cache.disk.capacity": 131072,  # 128MB disk cache
                    "browser.cache.memory.capacity": 32768,  # 32MB memory cache
                    "browser.cache.disk.enable": True,
                    "browser.cache.memory.enable": True,
                    "browser.cache.disk.smart_size.enabled": True,  # Use smart sizing
                    # Network connections - conservative
                    "network.http.max-connections": 64,
                    "network.http.max-persistent-connections-per-server": 4,
                    "network.http.max-persistent-connections-per-proxy": 8,
                    "network.http.pipelining": False,  # Disable for stability
                    # Tab management - aggressive unloading
                    "browser.tabs.unloadOnLowMemory": True,
                    "browser.tabs.remote.autostart": False,  # Single process for low RAM
                    # WebRender - disabled for lower resource usage
                    "gfx.webrender.all": False,
                    "gfx.webrender.enabled": False,
                    # Hardware acceleration - disabled
                    "layers.acceleration.force-enabled": False,
                    "gfx.canvas.accelerated": False,
                    # Session management - less frequent
                    "browser.sessionstore.interval": 300000,  # 5 minutes
                    "dom.ipc.processCount": 1,  # Minimal processes
                    # Additional resource saving
                    "browser.tabs.animate": False,
                    "browser.sessionhistory.max_entries": 10,  # Limit history
                },
                PolicyType.DICT,
                PolicyScope.BOTH,
            ),
        }
    )


def _gecko_enterprise() -> BrowserSettings:
    """Firefox/Gecko settings for enterprise use."""
    return BrowserSettings(
        policies={
            "DisableTelemetry": (True, PolicyType.BOOL, PolicyScope.BOTH),
            "EnableTrackingProtection": (
                {"Value": True},
                PolicyType.DICT,
                PolicyScope.BOTH,
            ),
            "HardwareAcceleration": (True, PolicyType.BOOL, PolicyScope.BOTH),
            "NetworkPrediction": (True, PolicyType.BOOL, PolicyScope.BOTH),
            "DisableFirefoxStudies": (True, PolicyType.BOOL, PolicyScope.BOTH),
            "DisableFirefoxAccounts": (False, PolicyType.BOOL, PolicyScope.ADMIN_ONLY),
            "SSLVersionMin": ("tls1.2", PolicyType.STRING, PolicyScope.ADMIN_ONLY),
            "DNSOverHTTPS": ({"Enabled": True}, PolicyType.DICT, PolicyScope.BOTH),
            # Enterprise security preferences including WebRTC IP leak prevention
            "Preferences": (
                {
                    "security.ssl3.dhe_rsa_aes_128_sha": False,
                    "security.ssl3.dhe_rsa_aes_256_sha": False,
                    "browser.tabs.unloadOnLowMemory": True,
                    # WebRTC IP Leak Prevention
                    "media.peerconnection.ice.default_address_only": True,
                    "media.peerconnection.ice.no_host": True,
                    "media.peerconnection.ice.proxy_only_if_behind_proxy": True,
                    # Cache settings - moderate for balance
                    "browser.cache.disk.capacity": 524288,  # 512MB disk cache
                    "browser.cache.memory.capacity": 131072,  # 128MB memory cache
                    "browser.cache.disk.enable": True,
                    "browser.cache.memory.enable": True,
                    # Network connections - enterprise-optimized
                    "network.http.max-connections": 128,
                    "network.http.max-persistent-connections-per-server": 6,
                    "network.http.max-persistent-connections-per-proxy": 16,
                    "network.http.pipelining": False,  # Disabled for compatibility
                    # WebRender - enabled with fallback
                    "gfx.webrender.all": True,
                    "gfx.webrender.enabled": True,
                    "gfx.webrender.force-disabled": False,
                    # Hardware acceleration - enabled
                    "layers.acceleration.force-enabled": True,
                    "gfx.canvas.accelerated": True,
                    # Session management - standard
                    "browser.sessionstore.interval": 120000,  # 2 minutes
                    "dom.ipc.processCount": 4,  # Moderate processes
                    # Additional security enhancements
                    "security.ssl.require_safe_negotiation": True,
                    "security.tls.version.min": 3,  # TLS 1.2 minimum
                    "network.stricttransportsecurity.preloadlist": True,
                },
                PolicyType.DICT,
                PolicyScope.ADMIN_ONLY,
            ),
        }
    )


# ============================================================================
# EDGE-SPECIFIC SETTINGS
# ============================================================================


def _edge_highest_performance() -> BrowserSettings:
    """Edge-specific settings for highest performance."""
    base = _chromium_highest_performance()
    base.policies.update(
        {
            # User-applicable settings
            "SleepingTabsEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "AutoDiscardSleepingTabsEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "SleepingTabsTimeout": (
                900,
                PolicyType.DWORD,
                PolicyScope.BOTH,
            ),  # 15 minutes
            "StartupBoostEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "EfficiencyModeEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "EfficiencyMode": (
                4,
                PolicyType.DWORD,
                PolicyScope.BOTH,
            ),  # Balanced savings
            # Admin-only settings (system-wide impact)
            "RendererCodeIntegrityEnabled": (
                0,
                PolicyType.DWORD,
                PolicyScope.ADMIN_ONLY,
            ),
            "ResolveNavigationErrorsUseWebService": (
                1,
                PolicyType.DWORD,
                PolicyScope.BOTH,
            ),
        }
    )
    return base


def _edge_balanced() -> BrowserSettings:
    """Edge-specific settings for balanced performance."""
    base = _chromium_balanced()
    base.policies.update(
        {
            "SleepingTabsEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "AutoDiscardSleepingTabsEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "SleepingTabsTimeout": (
                1800,
                PolicyType.DWORD,
                PolicyScope.BOTH,
            ),  # 30 minutes
            "StartupBoostEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "EfficiencyModeEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "EfficiencyMode": (2, PolicyType.DWORD, PolicyScope.BOTH),  # Balanced
        }
    )
    return base


def _edge_resource_min() -> BrowserSettings:
    """Edge-specific settings for minimum resource usage."""
    base = _chromium_resource_min()
    base.policies.update(
        {
            "SleepingTabsEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "AutoDiscardSleepingTabsEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "SleepingTabsTimeout": (
                300,
                PolicyType.DWORD,
                PolicyScope.BOTH,
            ),  # 5 minutes
            "StartupBoostEnabled": (0, PolicyType.DWORD, PolicyScope.BOTH),
            "EfficiencyModeEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "EfficiencyMode": (
                5,
                PolicyType.DWORD,
                PolicyScope.BOTH,
            ),  # Maximum savings
        }
    )
    return base


def _edge_enterprise() -> BrowserSettings:
    """Edge-specific settings for enterprise use."""
    base = _chromium_enterprise()
    base.policies.update(
        {
            "SleepingTabsEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "AutoDiscardSleepingTabsEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "SleepingTabsTimeout": (1800, PolicyType.DWORD, PolicyScope.BOTH),
            "StartupBoostEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "EfficiencyModeEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "RendererCodeIntegrityEnabled": (
                1,
                PolicyType.DWORD,
                PolicyScope.ADMIN_ONLY,
            ),  # Security
            "SmartScreenEnabled": (1, PolicyType.DWORD, PolicyScope.ADMIN_ONLY),
        }
    )
    return base


# ============================================================================
# CHROME-SPECIFIC SETTINGS
# ============================================================================


def _chrome_highest_performance() -> BrowserSettings:
    """Chrome-specific settings for highest performance."""
    base = _chromium_highest_performance()
    base.policies.update(
        {
            "HighEfficiencyModeEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "DnsOverHttpsMode": ("automatic", PolicyType.STRING, PolicyScope.BOTH),
        }
    )
    return base


def _chrome_balanced() -> BrowserSettings:
    """Chrome-specific settings for balanced performance."""
    base = _chromium_balanced()
    base.policies.update(
        {
            "HighEfficiencyModeEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "DnsOverHttpsMode": ("automatic", PolicyType.STRING, PolicyScope.BOTH),
        }
    )
    return base


def _chrome_resource_min() -> BrowserSettings:
    """Chrome-specific settings for minimum resource usage."""
    base = _chromium_resource_min()
    base.policies.update(
        {
            "HighEfficiencyModeEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
        }
    )
    return base


def _chrome_enterprise() -> BrowserSettings:
    """Chrome-specific settings for enterprise use."""
    base = _chromium_enterprise()
    base.policies.update(
        {
            "HighEfficiencyModeEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "DnsOverHttpsMode": ("automatic", PolicyType.STRING, PolicyScope.BOTH),
            "SafeBrowsingEnabled": (1, PolicyType.DWORD, PolicyScope.ADMIN_ONLY),
        }
    )
    return base


# ============================================================================
# BRAVE-SPECIFIC SETTINGS
# ============================================================================


def _brave_highest_performance() -> BrowserSettings:
    """Brave-specific settings for highest performance."""
    base = _chromium_highest_performance()
    base.policies.update(
        {
            # Brave Shields - block ads/trackers for faster loads
            "BraveShieldsEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            # Additional Brave-specific settings
            "BraveRewardsDisabled": (
                1,
                PolicyType.DWORD,
                PolicyScope.BOTH,
            ),  # Disable rewards
            "BraveWalletDisabled": (
                1,
                PolicyType.DWORD,
                PolicyScope.BOTH,
            ),  # Disable crypto wallet
        }
    )
    return base


def _brave_balanced() -> BrowserSettings:
    """Brave-specific settings for balanced performance."""
    base = _chromium_balanced()
    base.policies.update(
        {
            "BraveShieldsEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
        }
    )
    return base


def _brave_resource_min() -> BrowserSettings:
    """Brave-specific settings for minimum resource usage."""
    base = _chromium_resource_min()
    base.policies.update(
        {
            "BraveShieldsEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "BraveRewardsDisabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "BraveWalletDisabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
        }
    )
    return base


def _brave_enterprise() -> BrowserSettings:
    """Brave-specific settings for enterprise use."""
    base = _chromium_enterprise()
    base.policies.update(
        {
            "BraveShieldsEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "BraveRewardsDisabled": (1, PolicyType.DWORD, PolicyScope.ADMIN_ONLY),
            "BraveWalletDisabled": (1, PolicyType.DWORD, PolicyScope.ADMIN_ONLY),
            "TorDisabled": (1, PolicyType.DWORD, PolicyScope.ADMIN_ONLY),  # Disable Tor
        }
    )
    return base


# ============================================================================
# OPERA-SPECIFIC SETTINGS
# ============================================================================


def _opera_highest_performance() -> BrowserSettings:
    """Opera-specific settings for highest performance."""
    base = _chromium_highest_performance()
    base.policies.update(
        {
            # Opera's built-in ad blocker
            "OperaAdBlockerEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
        }
    )
    return base


def _opera_balanced() -> BrowserSettings:
    """Opera-specific settings for balanced performance."""
    base = _chromium_balanced()
    base.policies.update(
        {
            "OperaAdBlockerEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
        }
    )
    return base


def _opera_resource_min() -> BrowserSettings:
    """Opera-specific settings for minimum resource usage."""
    base = _chromium_resource_min()
    base.policies.update(
        {
            "OperaAdBlockerEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
        }
    )
    return base


# ============================================================================
# VIVALDI-SPECIFIC SETTINGS
# ============================================================================


def _vivaldi_highest_performance() -> BrowserSettings:
    """Vivaldi-specific settings for highest performance."""
    base = _chromium_highest_performance()
    # Vivaldi uses standard Chromium policies plus its own preferences
    return base


def _vivaldi_balanced() -> BrowserSettings:
    """Vivaldi-specific settings for balanced performance."""
    return _chromium_balanced()


def _vivaldi_resource_min() -> BrowserSettings:
    """Vivaldi-specific settings for minimum resource usage."""
    return _chromium_resource_min()


# ============================================================================
# PRIVACY PROFILE SETTINGS (WebRTC Leak Prevention + Privacy Hardening)
# ============================================================================


def _chromium_privacy() -> BrowserSettings:
    """Chromium privacy-focused settings with WebRTC IP leak prevention."""
    return BrowserSettings(
        policies={
            # Performance basics
            "HardwareAccelerationModeEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "BackgroundModeEnabled": (
                0,
                PolicyType.DWORD,
                PolicyScope.BOTH,
            ),  # Disable for privacy
            "NetworkPredictionOptions": (
                2,
                PolicyType.DWORD,
                PolicyScope.BOTH,
            ),  # Never predict
            "TabDiscardingEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            # DNS over HTTPS for encrypted DNS
            "DnsOverHttpsMode": ("automatic", PolicyType.STRING, PolicyScope.BOTH),
            # WebRTC IP Leak Prevention - prevent local IP exposure
            "WebRtcIPHandling": (
                "disable_non_proxied_udp",
                PolicyType.STRING,
                PolicyScope.BOTH,
            ),
            "WebRtcLocalIpsAllowedUrls": ([], PolicyType.LIST, PolicyScope.ADMIN_ONLY),
            "WebRtcEventLogCollectionAllowed": (0, PolicyType.DWORD, PolicyScope.BOTH),
            # Privacy-focused settings
            "SafeBrowsingProtectionLevel": (
                1,
                PolicyType.DWORD,
                PolicyScope.BOTH,
            ),  # Standard
            "DefaultGeolocationSetting": (
                2,
                PolicyType.DWORD,
                PolicyScope.BOTH,
            ),  # Block
            "DefaultNotificationsSetting": (
                2,
                PolicyType.DWORD,
                PolicyScope.BOTH,
            ),  # Block
            "DefaultWebBluetoothGuardSetting": (
                2,
                PolicyType.DWORD,
                PolicyScope.BOTH,
            ),  # Block
            "DefaultWebUsbGuardSetting": (
                2,
                PolicyType.DWORD,
                PolicyScope.BOTH,
            ),  # Block
            "DefaultSerialGuardSetting": (
                2,
                PolicyType.DWORD,
                PolicyScope.BOTH,
            ),  # Block
            "DefaultSensorsSetting": (2, PolicyType.DWORD, PolicyScope.BOTH),  # Block
            # Disable telemetry
            "MetricsReportingEnabled": (0, PolicyType.DWORD, PolicyScope.BOTH),
            "SpellCheckServiceEnabled": (0, PolicyType.DWORD, PolicyScope.BOTH),
            "SearchSuggestEnabled": (0, PolicyType.DWORD, PolicyScope.BOTH),
        }
    )


def _gecko_privacy() -> BrowserSettings:
    """Firefox/Gecko privacy-focused settings with WebRTC IP leak prevention."""
    return BrowserSettings(
        policies={
            # Standard privacy settings
            "DisableTelemetry": (True, PolicyType.BOOL, PolicyScope.BOTH),
            "EnableTrackingProtection": (
                {"Value": True, "Cryptomining": True, "Fingerprinting": True},
                PolicyType.DICT,
                PolicyScope.BOTH,
            ),
            "HardwareAcceleration": (True, PolicyType.BOOL, PolicyScope.BOTH),
            "NetworkPrediction": (
                False,
                PolicyType.BOOL,
                PolicyScope.BOTH,
            ),  # Disable for privacy
            "DisablePocket": (True, PolicyType.BOOL, PolicyScope.BOTH),
            "DisableFirefoxStudies": (True, PolicyType.BOOL, PolicyScope.BOTH),
            "DisableFormHistory": (True, PolicyType.BOOL, PolicyScope.BOTH),
            # DNS over HTTPS
            "DNSOverHTTPS": (
                {"Enabled": True, "Fallback": False},
                PolicyType.DICT,
                PolicyScope.BOTH,
            ),
            # Privacy preferences including WebRTC IP leak prevention
            "Preferences": (
                {
                    # WebRTC IP Leak Prevention
                    "media.peerconnection.ice.default_address_only": True,
                    "media.peerconnection.ice.no_host": True,
                    "media.peerconnection.ice.proxy_only_if_behind_proxy": True,
                    "media.peerconnection.enabled": True,  # Keep WebRTC working, just limit IP exposure
                    # Additional privacy settings
                    "privacy.resistFingerprinting": False,  # Too aggressive, breaks sites
                    "privacy.trackingprotection.enabled": True,
                    "privacy.trackingprotection.cryptomining.enabled": True,
                    "privacy.trackingprotection.fingerprinting.enabled": True,
                    "network.cookie.cookieBehavior": 1,  # Block third-party
                    "network.cookie.lifetimePolicy": 0,  # Normal
                    "geo.enabled": False,
                    "dom.battery.enabled": False,
                    "dom.event.clipboardevents.enabled": False,
                    "beacon.enabled": False,
                    # Cache settings - moderate for privacy/performance balance
                    "browser.cache.disk.capacity": 262144,  # 256MB disk cache
                    "browser.cache.memory.capacity": 65536,  # 64MB memory cache
                    "browser.cache.disk.enable": True,
                    "browser.cache.memory.enable": True,
                    # Network connections - moderate
                    "network.http.max-connections": 96,
                    "network.http.max-persistent-connections-per-server": 6,
                    "network.http.max-persistent-connections-per-proxy": 12,
                    "network.http.pipelining": False,  # Disabled for privacy
                    # WebRender - enabled
                    "gfx.webrender.all": True,
                    "gfx.webrender.enabled": True,
                    # Hardware acceleration - enabled
                    "layers.acceleration.force-enabled": True,
                    "gfx.canvas.accelerated": True,
                    # Session management - balance privacy and usability
                    "browser.sessionstore.interval": 180000,  # 3 minutes
                    "dom.ipc.processCount": 4,  # Moderate processes
                },
                PolicyType.DICT,
                PolicyScope.BOTH,
            ),
        }
    )


def _edge_privacy() -> BrowserSettings:
    """Edge privacy-focused settings."""
    base = _chromium_privacy()
    base.policies.update(
        {
            # Edge-specific privacy settings
            "PersonalizationReportingEnabled": (0, PolicyType.DWORD, PolicyScope.BOTH),
            "TyposquattingCheckerEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "SmartScreenEnabled": (1, PolicyType.DWORD, PolicyScope.ADMIN_ONLY),
            "SmartScreenPuaEnabled": (1, PolicyType.DWORD, PolicyScope.ADMIN_ONLY),
            # Tab sleeping for efficiency
            "SleepingTabsEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "AutoDiscardSleepingTabsEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
        }
    )
    return base


def _chrome_privacy() -> BrowserSettings:
    """Chrome privacy-focused settings."""
    base = _chromium_privacy()
    base.policies.update(
        {
            "SafeBrowsingEnabled": (1, PolicyType.DWORD, PolicyScope.ADMIN_ONLY),
            "HighEfficiencyModeEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
        }
    )
    return base


def _brave_privacy() -> BrowserSettings:
    """Brave privacy-focused settings (Brave already has good privacy defaults)."""
    base = _chromium_privacy()
    base.policies.update(
        {
            # Brave's built-in privacy features
            "BraveShieldsEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "BraveRewardsDisabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "BraveWalletDisabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            # Disable Tor (use system Tor if needed)
            "TorDisabled": (
                0,
                PolicyType.DWORD,
                PolicyScope.ADMIN_ONLY,
            ),  # Keep Tor available
        }
    )
    return base


# ============================================================================
# EXTENSION SECURITY PROFILE SETTINGS (Extension Management)
# ============================================================================


def _chromium_extension_security() -> BrowserSettings:
    """Chromium extension security with recommended extensions only."""
    settings = BrowserSettings()

    # Start with balanced performance base
    base_policies = _chromium_balanced().policies
    settings.policies.update(base_policies)

    # Block all extensions except explicitly allowed ones (security-focused)
    # Allow only common security/productivity extensions
    allowed_extensions = [
        extensions.COMMON_EXTENSIONS["ublock_origin"],  # Ad/tracker blocker
        extensions.COMMON_EXTENSIONS["https_everywhere"],  # HTTPS enforcement
        extensions.COMMON_EXTENSIONS["lastpass"],  # Password manager
        extensions.COMMON_EXTENSIONS["onepassword"],  # Password manager alt
    ]

    # Get extension management policies
    ext_policies = extensions.get_extension_policies(
        browser=BrowserName.CHROME,  # Generic Chromium
        allowed=allowed_extensions,
    )
    settings.policies.update(ext_policies)

    return settings


def _gecko_extension_security() -> BrowserSettings:
    """Firefox/Gecko extension security settings."""
    settings = BrowserSettings()

    # Start with balanced base
    base_policies = _gecko_balanced().policies
    settings.policies.update(base_policies)

    # Firefox extension management - explicitly define allowed extensions
    # Since Firefox doesn't support allowlist like Chromium, we use ExtensionSettings
    # to force-install specific extensions
    ext_policies = extensions.get_extension_policies(
        browser=BrowserName.FIREFOX,
        force_install=[
            "uBlock0@raymondhill.net",  # uBlock Origin for Firefox
            "https-everywhere@eff.org",  # HTTPS Everywhere
        ],
    )
    settings.policies.update(ext_policies)

    return settings


def _edge_extension_security() -> BrowserSettings:
    """Edge extension security settings."""
    base = _chromium_extension_security()

    # Add Edge-specific extension controls
    base.policies.update(
        {
            # Enable Edge efficiency features
            "SleepingTabsEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "EfficiencyModeEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
        }
    )

    return base


def _chrome_extension_security() -> BrowserSettings:
    """Chrome extension security settings."""
    base = _chromium_extension_security()

    # Add Chrome-specific extension controls
    base.policies.update(
        {
            "HighEfficiencyModeEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
        }
    )

    return base


def _brave_extension_security() -> BrowserSettings:
    """Brave extension security settings."""
    base = _chromium_extension_security()

    # Brave already has strong privacy/security features
    base.policies.update(
        {
            "BraveShieldsEnabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "BraveRewardsDisabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
            "BraveWalletDisabled": (1, PolicyType.DWORD, PolicyScope.BOTH),
        }
    )

    return base


# ============================================================================
# PROFILE DEFINITIONS
# ============================================================================

PROFILES: dict[ProfileName, Profile] = {
    ProfileName.HIGHEST_PERFORMANCE: Profile(
        name=ProfileName.HIGHEST_PERFORMANCE,
        description="Maximum speed and responsiveness - uses more resources",
        settings={
            BrowserName.EDGE: _edge_highest_performance(),
            BrowserName.CHROME: _chrome_highest_performance(),
            BrowserName.FIREFOX: _gecko_highest_performance(),
            BrowserName.BRAVE: _brave_highest_performance(),
            BrowserName.OPERA: _opera_highest_performance(),
            BrowserName.OPERA_GX: _opera_highest_performance(),
            BrowserName.VIVALDI: _vivaldi_highest_performance(),
            BrowserName.ARC: _chromium_highest_performance(),
            BrowserName.WATERFOX: _gecko_highest_performance(),
            BrowserName.CHROMIUM: _chromium_highest_performance(),
        },
    ),
    ProfileName.BALANCED: Profile(
        name=ProfileName.BALANCED,
        description="Balance between performance and resource usage",
        settings={
            BrowserName.EDGE: _edge_balanced(),
            BrowserName.CHROME: _chrome_balanced(),
            BrowserName.FIREFOX: _gecko_balanced(),
            BrowserName.BRAVE: _brave_balanced(),
            BrowserName.OPERA: _opera_balanced(),
            BrowserName.OPERA_GX: _opera_balanced(),
            BrowserName.VIVALDI: _vivaldi_balanced(),
            BrowserName.ARC: _chromium_balanced(),
            BrowserName.WATERFOX: _gecko_balanced(),
            BrowserName.CHROMIUM: _chromium_balanced(),
        },
    ),
    ProfileName.RESOURCE_MIN: Profile(
        name=ProfileName.RESOURCE_MIN,
        description="Minimum resource usage - ideal for battery/low-spec machines",
        settings={
            BrowserName.EDGE: _edge_resource_min(),
            BrowserName.CHROME: _chrome_resource_min(),
            BrowserName.FIREFOX: _gecko_resource_min(),
            BrowserName.BRAVE: _brave_resource_min(),
            BrowserName.OPERA: _opera_resource_min(),
            BrowserName.OPERA_GX: _opera_resource_min(),
            BrowserName.VIVALDI: _vivaldi_resource_min(),
            BrowserName.ARC: _chromium_resource_min(),
            BrowserName.WATERFOX: _gecko_resource_min(),
            BrowserName.CHROMIUM: _chromium_resource_min(),
        },
    ),
    ProfileName.ENTERPRISE: Profile(
        name=ProfileName.ENTERPRISE,
        description="Enterprise settings - security-focused with performance",
        settings={
            BrowserName.EDGE: _edge_enterprise(),
            BrowserName.CHROME: _chrome_enterprise(),
            BrowserName.FIREFOX: _gecko_enterprise(),
            BrowserName.BRAVE: _brave_enterprise(),
            BrowserName.OPERA: _chromium_enterprise(),
            BrowserName.OPERA_GX: _chromium_enterprise(),
            BrowserName.VIVALDI: _chromium_enterprise(),
            BrowserName.ARC: _chromium_enterprise(),
            BrowserName.WATERFOX: _gecko_enterprise(),
            BrowserName.CHROMIUM: _chromium_enterprise(),
        },
    ),
    ProfileName.PRIVACY: Profile(
        name=ProfileName.PRIVACY,
        description="Privacy-focused - WebRTC leak prevention, tracking protection",
        settings={
            BrowserName.EDGE: _edge_privacy(),
            BrowserName.CHROME: _chrome_privacy(),
            BrowserName.FIREFOX: _gecko_privacy(),
            BrowserName.BRAVE: _brave_privacy(),
            BrowserName.OPERA: _chromium_privacy(),
            BrowserName.OPERA_GX: _chromium_privacy(),
            BrowserName.VIVALDI: _chromium_privacy(),
            BrowserName.ARC: _chromium_privacy(),
            BrowserName.WATERFOX: _gecko_privacy(),
            BrowserName.CHROMIUM: _chromium_privacy(),
        },
    ),
    ProfileName.EXTENSION_SECURITY: Profile(
        name=ProfileName.EXTENSION_SECURITY,
        description="Extension management - allowlist security/productivity extensions only",
        settings={
            BrowserName.EDGE: _edge_extension_security(),
            BrowserName.CHROME: _chrome_extension_security(),
            BrowserName.FIREFOX: _gecko_extension_security(),
            BrowserName.BRAVE: _brave_extension_security(),
            BrowserName.OPERA: _chromium_extension_security(),
            BrowserName.OPERA_GX: _chromium_extension_security(),
            BrowserName.VIVALDI: _chromium_extension_security(),
            BrowserName.ARC: _chromium_extension_security(),
            BrowserName.WATERFOX: _gecko_extension_security(),
            BrowserName.CHROMIUM: _chromium_extension_security(),
        },
    ),
}


def get_profile(name: str | ProfileName) -> Profile:
    """
    Get a profile by name.

    Args:
        name: Profile name (string or ProfileName enum)

    Returns:
        Profile instance

    Raises:
        ValueError: If profile name is not recognized
    """
    if isinstance(name, str):
        # Normalize name
        normalized = name.lower().replace("-", "_").replace(" ", "_")
        try:
            name = ProfileName(normalized)
        except ValueError:
            # Try matching by prefix
            for profile_name in ProfileName:
                if profile_name.value.startswith(normalized):
                    name = profile_name
                    break
            else:
                valid_names = ", ".join(p.value for p in ProfileName)
                raise ValueError(
                    f"Unknown profile: '{name}'. Valid profiles: {valid_names}"
                )

    return PROFILES[name]


def list_profiles() -> list[Profile]:
    """Get all available profiles."""
    return list(PROFILES.values())
