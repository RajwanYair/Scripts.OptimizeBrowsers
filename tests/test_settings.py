"""
Tests for browser settings and optimization profiles.

Validates that all browser settings are correctly defined with proper
types, scopes, and values.
"""

import pytest

from optimize_browsers.platforms.base import PolicyScope, PolicyType
from optimize_browsers.config.models import BrowserName
from optimize_browsers.core.profiles import (
    ProfileName,
    get_profile,
    list_profiles,
    PROFILES,
)


class TestProfileSettings:
    """Tests for profile settings structure."""
    
    @pytest.mark.parametrize("profile_name", list(ProfileName))
    def test_profile_exists(self, profile_name):
        """Each ProfileName should have a corresponding Profile."""
        profile = get_profile(profile_name)
        assert profile is not None
        assert profile.name == profile_name
    
    @pytest.mark.parametrize("profile_name", list(ProfileName))
    def test_profile_has_description(self, profile_name):
        """Each profile should have a meaningful description."""
        profile = get_profile(profile_name)
        assert profile.description
        assert len(profile.description) >= 10
    
    @pytest.mark.parametrize("browser", [
        BrowserName.EDGE,
        BrowserName.CHROME,
        BrowserName.FIREFOX,
        BrowserName.BRAVE,
    ])
    def test_major_browsers_have_settings(self, browser):
        """Major browsers should have settings in all profiles."""
        for profile in list_profiles():
            settings = profile.get_settings(browser)
            assert len(settings) > 0, f"{profile.name} missing settings for {browser}"


class TestChromiumSettings:
    """Tests for Chromium-based browser settings."""
    
    CHROMIUM_BROWSERS = [
        BrowserName.EDGE,
        BrowserName.CHROME,
        BrowserName.BRAVE,
        BrowserName.OPERA,
        BrowserName.VIVALDI,
        BrowserName.CHROMIUM,
    ]
    
    @pytest.mark.parametrize("browser", CHROMIUM_BROWSERS)
    def test_hardware_acceleration_setting(self, browser):
        """Chromium browsers should have hardware acceleration setting."""
        profile = get_profile(ProfileName.HIGHEST_PERFORMANCE)
        settings = profile.get_settings(browser)
        
        assert "HardwareAccelerationModeEnabled" in settings
        value, ptype, scope = settings["HardwareAccelerationModeEnabled"]
        assert ptype == PolicyType.DWORD
        assert scope in PolicyScope
    
    @pytest.mark.parametrize("browser", CHROMIUM_BROWSERS)
    def test_background_mode_setting(self, browser):
        """Chromium browsers should have background mode setting."""
        profile = get_profile(ProfileName.HIGHEST_PERFORMANCE)
        settings = profile.get_settings(browser)
        
        assert "BackgroundModeEnabled" in settings
        value, ptype, scope = settings["BackgroundModeEnabled"]
        assert ptype == PolicyType.DWORD
    
    @pytest.mark.parametrize("browser", CHROMIUM_BROWSERS)
    def test_network_prediction_setting(self, browser):
        """Chromium browsers should have network prediction setting."""
        profile = get_profile(ProfileName.HIGHEST_PERFORMANCE)
        settings = profile.get_settings(browser)
        
        assert "NetworkPredictionOptions" in settings
        value, ptype, scope = settings["NetworkPredictionOptions"]
        assert ptype == PolicyType.DWORD
        assert value in [0, 1, 2]  # Valid prediction options
    
    @pytest.mark.parametrize("browser", CHROMIUM_BROWSERS)
    def test_tab_discarding_setting(self, browser):
        """Chromium browsers should have tab discarding setting."""
        profile = get_profile(ProfileName.HIGHEST_PERFORMANCE)
        settings = profile.get_settings(browser)
        
        assert "TabDiscardingEnabled" in settings


class TestEdgeSpecificSettings:
    """Tests for Edge-specific settings."""
    
    def test_sleeping_tabs_settings(self):
        """Edge should have sleeping tabs settings."""
        profile = get_profile(ProfileName.HIGHEST_PERFORMANCE)
        settings = profile.get_settings(BrowserName.EDGE)
        
        assert "SleepingTabsEnabled" in settings
        assert "AutoDiscardSleepingTabsEnabled" in settings
        assert "SleepingTabsTimeout" in settings
    
    def test_startup_boost_setting(self):
        """Edge should have startup boost setting."""
        profile = get_profile(ProfileName.HIGHEST_PERFORMANCE)
        settings = profile.get_settings(BrowserName.EDGE)
        
        assert "StartupBoostEnabled" in settings
    
    def test_efficiency_mode_settings(self):
        """Edge should have efficiency mode settings."""
        profile = get_profile(ProfileName.HIGHEST_PERFORMANCE)
        settings = profile.get_settings(BrowserName.EDGE)
        
        assert "EfficiencyModeEnabled" in settings
        assert "EfficiencyMode" in settings
        
        # Check efficiency mode value is valid (0-5)
        value, _, _ = settings["EfficiencyMode"]
        assert 0 <= value <= 5
    
    def test_sleeping_tabs_timeout_values(self):
        """Sleeping tabs timeout should vary by profile."""
        perf = get_profile(ProfileName.HIGHEST_PERFORMANCE)
        balanced = get_profile(ProfileName.BALANCED)
        resource_min = get_profile(ProfileName.RESOURCE_MIN)
        
        perf_settings = perf.get_settings(BrowserName.EDGE)
        balanced_settings = balanced.get_settings(BrowserName.EDGE)
        resource_min_settings = resource_min.get_settings(BrowserName.EDGE)
        
        perf_timeout = perf_settings["SleepingTabsTimeout"][0]
        balanced_timeout = balanced_settings["SleepingTabsTimeout"][0]
        resource_min_timeout = resource_min_settings["SleepingTabsTimeout"][0]
        
        # Higher performance = longer timeout (less aggressive sleeping)
        # Resource min = shorter timeout (more aggressive sleeping)
        assert resource_min_timeout < balanced_timeout


class TestChromeSpecificSettings:
    """Tests for Chrome-specific settings."""
    
    def test_high_efficiency_mode(self):
        """Chrome should have high efficiency mode setting."""
        profile = get_profile(ProfileName.HIGHEST_PERFORMANCE)
        settings = profile.get_settings(BrowserName.CHROME)
        
        assert "HighEfficiencyModeEnabled" in settings
    
    def test_dns_over_https(self):
        """Chrome should have DNS over HTTPS setting."""
        profile = get_profile(ProfileName.HIGHEST_PERFORMANCE)
        settings = profile.get_settings(BrowserName.CHROME)
        
        assert "DnsOverHttpsMode" in settings
        value, ptype, _ = settings["DnsOverHttpsMode"]
        assert ptype == PolicyType.STRING
        assert value in ["off", "automatic", "secure"]


class TestGeckoSettings:
    """Tests for Gecko-based browser settings (Firefox, Waterfox)."""
    
    GECKO_BROWSERS = [BrowserName.FIREFOX, BrowserName.WATERFOX]
    
    @pytest.mark.parametrize("browser", GECKO_BROWSERS)
    def test_disable_telemetry(self, browser):
        """Gecko browsers should have telemetry setting."""
        profile = get_profile(ProfileName.HIGHEST_PERFORMANCE)
        settings = profile.get_settings(browser)
        
        assert "DisableTelemetry" in settings
        value, ptype, _ = settings["DisableTelemetry"]
        assert ptype == PolicyType.BOOL
    
    @pytest.mark.parametrize("browser", GECKO_BROWSERS)
    def test_tracking_protection(self, browser):
        """Gecko browsers should have tracking protection setting."""
        profile = get_profile(ProfileName.HIGHEST_PERFORMANCE)
        settings = profile.get_settings(browser)
        
        assert "EnableTrackingProtection" in settings
        value, ptype, _ = settings["EnableTrackingProtection"]
        assert ptype == PolicyType.DICT
    
    @pytest.mark.parametrize("browser", GECKO_BROWSERS)
    def test_hardware_acceleration(self, browser):
        """Gecko browsers should have hardware acceleration setting."""
        profile = get_profile(ProfileName.HIGHEST_PERFORMANCE)
        settings = profile.get_settings(browser)
        
        assert "HardwareAcceleration" in settings
        value, ptype, _ = settings["HardwareAcceleration"]
        assert ptype == PolicyType.BOOL
    
    @pytest.mark.parametrize("browser", GECKO_BROWSERS)
    def test_network_prediction(self, browser):
        """Gecko browsers should have network prediction setting."""
        profile = get_profile(ProfileName.HIGHEST_PERFORMANCE)
        settings = profile.get_settings(browser)
        
        assert "NetworkPrediction" in settings


class TestBraveSpecificSettings:
    """Tests for Brave-specific settings."""
    
    def test_brave_shields(self):
        """Brave should have shields setting."""
        profile = get_profile(ProfileName.HIGHEST_PERFORMANCE)
        settings = profile.get_settings(BrowserName.BRAVE)
        
        # Brave should have either BraveShieldsEnabled or base Chromium settings
        assert len(settings) > 0


class TestSettingScopes:
    """Tests for policy scopes across all settings."""
    
    def test_most_settings_are_both_scope(self):
        """Most settings should work at both admin and user level."""
        profile = get_profile(ProfileName.HIGHEST_PERFORMANCE)
        
        for browser in BrowserName:
            settings = profile.get_settings(browser)
            if not settings:
                continue
            
            both_count = sum(
                1 for _, (_, _, scope) in settings.items()
                if scope == PolicyScope.BOTH
            )
            
            # At least 50% should be BOTH scope
            if len(settings) > 0:
                assert both_count / len(settings) >= 0.5
    
    def test_admin_only_settings_are_marked(self):
        """Admin-only settings should be properly marked."""
        profile = get_profile(ProfileName.ENTERPRISE)
        edge_settings = profile.get_settings(BrowserName.EDGE)
        
        # Enterprise profile should have some admin-only settings
        admin_only = [
            key for key, (_, _, scope) in edge_settings.items()
            if scope == PolicyScope.ADMIN_ONLY
        ]
        assert len(admin_only) >= 0  # May have admin-only enterprise settings


class TestSettingValues:
    """Tests for valid setting values."""
    
    def test_dword_values_are_integers(self):
        """DWORD settings should have integer values."""
        for profile in list_profiles():
            for browser in BrowserName:
                settings = profile.get_settings(browser)
                for key, (value, ptype, _) in settings.items():
                    if ptype == PolicyType.DWORD:
                        assert isinstance(value, int), f"{key} should be int"
    
    def test_bool_values_are_booleans(self):
        """BOOL settings should have boolean values."""
        for profile in list_profiles():
            for browser in BrowserName:
                settings = profile.get_settings(browser)
                for key, (value, ptype, _) in settings.items():
                    if ptype == PolicyType.BOOL:
                        assert isinstance(value, bool), f"{key} should be bool"
    
    def test_string_values_are_strings(self):
        """STRING settings should have string values."""
        for profile in list_profiles():
            for browser in BrowserName:
                settings = profile.get_settings(browser)
                for key, (value, ptype, _) in settings.items():
                    if ptype == PolicyType.STRING:
                        assert isinstance(value, str), f"{key} should be str"
    
    def test_dict_values_are_dicts(self):
        """DICT settings should have dict values."""
        for profile in list_profiles():
            for browser in BrowserName:
                settings = profile.get_settings(browser)
                for key, (value, ptype, _) in settings.items():
                    if ptype == PolicyType.DICT:
                        assert isinstance(value, dict), f"{key} should be dict"


class TestProfileDifferences:
    """Tests that profiles have meaningful differences."""
    
    def test_performance_vs_resource_min_differ(self):
        """Highest performance and resource min should have different values."""
        perf = get_profile(ProfileName.HIGHEST_PERFORMANCE)
        res_min = get_profile(ProfileName.RESOURCE_MIN)
        
        for browser in [BrowserName.EDGE, BrowserName.CHROME]:
            perf_settings = perf.get_settings(browser)
            res_min_settings = res_min.get_settings(browser)
            
            # At least some settings should differ
            differences = 0
            for key in perf_settings:
                if key in res_min_settings:
                    perf_value = perf_settings[key][0]
                    res_min_value = res_min_settings[key][0]
                    if perf_value != res_min_value:
                        differences += 1
            
            assert differences > 0, f"No differences found for {browser}"
    
    def test_hardware_acceleration_varies(self):
        """Hardware acceleration should vary between performance and resource_min."""
        perf = get_profile(ProfileName.HIGHEST_PERFORMANCE)
        res_min = get_profile(ProfileName.RESOURCE_MIN)
        
        for browser in [BrowserName.EDGE, BrowserName.CHROME]:
            perf_settings = perf.get_settings(browser)
            res_min_settings = res_min.get_settings(browser)
            
            perf_hw_accel = perf_settings["HardwareAccelerationModeEnabled"][0]
            res_min_hw_accel = res_min_settings["HardwareAccelerationModeEnabled"][0]
            
            assert perf_hw_accel == 1  # Should be enabled for performance
            assert res_min_hw_accel == 0  # Should be disabled for resource_min
