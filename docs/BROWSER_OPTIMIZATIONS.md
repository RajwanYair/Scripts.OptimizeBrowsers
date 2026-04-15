# Browser Optimizations Feature Matrix

This document provides a comprehensive overview of all browser optimizations supported by `optimize-browsers`, including which browsers support each feature and equivalent settings across browser engines.

## Quick Reference

| Feature Category | Edge | Chrome | Firefox | Brave | Opera | Vivaldi | Arc |
|-----------------|------|--------|---------|-------|-------|---------|-----|
| Hardware Acceleration | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Tab Sleeping/Discarding | ✅ | ✅ | ⚠️ | ✅ | ✅ | ✅ | ✅ |
| Memory Saver/Efficiency | ✅ | ✅ | ⚠️ | ✅ | ✅ | ✅ | ✅ |
| Network Prediction | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Startup Boost | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| DNS over HTTPS | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Tracking Protection | ✅ | ⚠️ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Ad Blocking (Native) | ❌ | ❌ | ⚠️ | ✅ | ✅ | ⚠️ | ❌ |
| Background Mode | ✅ | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| Renderer Integrity | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| WebRTC IP Protection | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

**Legend**: ✅ Supported | ⚠️ Partial/Alternative | ❌ Not Available

---

## Detailed Feature Breakdown

### 1. Hardware Acceleration

Enables GPU-based rendering for improved performance.

| Browser | Policy Name | Type | Values |
|---------|-------------|------|--------|
| Edge | `HardwareAccelerationModeEnabled` | DWORD | 0=Off, 1=On |
| Chrome | `HardwareAccelerationModeEnabled` | DWORD | 0=Off, 1=On |
| Firefox | `HardwareAcceleration` | Boolean | true/false |
| Brave | `HardwareAccelerationModeEnabled` | DWORD | 0=Off, 1=On |
| Opera | `HardwareAccelerationModeEnabled` | DWORD | 0=Off, 1=On |
| Vivaldi | `HardwareAccelerationModeEnabled` | DWORD | 0=Off, 1=On |

**Recommendation**: Enable for maximum performance, disable for resource-constrained systems.

---

### 2. Tab Sleeping / Memory Saver

Reduces memory usage by hibernating inactive tabs.

| Browser | Policy Name | Type | Notes |
|---------|-------------|------|-------|
| Edge | `SleepingTabsEnabled` | DWORD | Native sleeping tabs |
| Edge | `AutoDiscardSleepingTabsEnabled` | DWORD | Auto-discard after timeout |
| Edge | `SleepingTabsTimeout` | DWORD | Seconds (300-86400) |
| Chrome | `HighEfficiencyModeEnabled` | DWORD | Memory Saver feature |
| Chrome | `TabDiscardingEnabled` | DWORD | Allow tab discarding |
| Firefox | N/A | - | Uses about:config `browser.tabs.unloadOnLowMemory` |
| Brave | `TabDiscardingEnabled` | DWORD | Chromium-based |
| Opera | `TabDiscardingEnabled` | DWORD | Chromium-based |
| Vivaldi | `TabDiscardingEnabled` | DWORD | Chromium-based + native hibernation |

**Edge-Specific**: Edge has the most comprehensive tab sleeping with multiple controls.

**Timeout Values** (Edge):
- 300 = 5 minutes (aggressive)
- 900 = 15 minutes (highest performance)
- 1800 = 30 minutes (balanced)
- 3600 = 1 hour (conservative)

---

### 3. Efficiency Mode / Power Savings

Controls browser resource usage for battery life.

| Browser | Policy Name | Type | Values |
|---------|-------------|------|--------|
| Edge | `EfficiencyModeEnabled` | DWORD | 0=Off, 1=On |
| Edge | `EfficiencyMode` | DWORD | See table below |
| Chrome | `BatterySaverModeAvailability` | DWORD | 0=Disabled, 1=Enabled |
| Firefox | N/A | - | No policy equivalent |

**Edge Efficiency Mode Values**:
| Value | Mode | Description |
|-------|------|-------------|
| 0 | Always Active | Maximum performance |
| 1 | Never | Disabled |
| 2 | Unplugged, Low Battery | Conservative savings |
| 3 | Unplugged | Medium savings |
| 4 | Balanced Savings | Recommended for performance |
| 5 | Maximum Savings | Most aggressive battery saving |

---

### 4. Network Prediction / Preloading

Pre-connects and prefetches resources for faster page loads.

| Browser | Policy Name | Type | Values |
|---------|-------------|------|--------|
| Edge | `NetworkPredictionOptions` | DWORD | 0=Always, 1=WiFi only, 2=Never |
| Chrome | `NetworkPredictionOptions` | DWORD | 0=Always, 1=WiFi only, 2=Never |
| Firefox | `NetworkPrediction` | Boolean | true/false |
| Brave | `NetworkPredictionOptions` | DWORD | 0=Always, 1=WiFi only, 2=Never |

**Recommendation**: 
- Performance: 0 (Always predict)
- Balanced: 1 (WiFi only)
- Privacy/Resource min: 2 (Never)

---

### 5. Startup Boost (Edge-Exclusive)

Pre-launches Edge processes for faster startup.

| Browser | Policy Name | Type | Notes |
|---------|-------------|------|-------|
| Edge | `StartupBoostEnabled` | DWORD | 0=Off, 1=On |
| Others | N/A | - | No equivalent policy |

**Edge-Only Feature**: Other browsers don't have an equivalent policy-controlled startup boost.

**Workaround for Other Browsers**: Configure browser to launch at startup via:
- Windows Task Scheduler
- Startup folder shortcuts
- Registry Run keys (admin level)

---

### 6. DNS over HTTPS (DoH)

Encrypts DNS queries for privacy and potentially faster resolution.

| Browser | Policy Name | Type | Values |
|---------|-------------|------|--------|
| Edge | `DnsOverHttpsMode` | String | off, automatic, secure |
| Chrome | `DnsOverHttpsMode` | String | off, automatic, secure |
| Firefox | `DNSOverHTTPS` | Dict | {"Enabled": true, "ProviderURL": "..."} |
| Brave | `DnsOverHttpsMode` | String | off, automatic, secure |

**Recommended Values**:
- `automatic` - Uses DoH if available (best for performance)
- `secure` - Forces DoH (best for privacy, may fail with some networks)

---

### 7. Background Mode

Keeps browser running in background for faster re-launch and notifications.

| Browser | Policy Name | Type | Values |
|---------|-------------|------|--------|
| Edge | `BackgroundModeEnabled` | DWORD | 0=Off, 1=On |
| Chrome | `BackgroundModeEnabled` | DWORD | 0=Off, 1=On |
| Firefox | N/A | - | No policy equivalent |
| Brave | `BackgroundModeEnabled` | DWORD | 0=Off, 1=On |

**Trade-off**: 
- On: Faster startup, instant notifications, uses memory when "closed"
- Off: Clean shutdown, no background resource usage

---

### 8. Renderer Code Integrity (Edge-Exclusive)

Security feature that validates renderer process code.

| Browser | Policy Name | Type | Notes |
|---------|-------------|------|-------|
| Edge | `RendererCodeIntegrityEnabled` | DWORD | 0=Off, 1=On |
| Others | N/A | - | No equivalent |

**Performance Note**: Disabling (0) may improve performance but reduces security.
**Recommendation**: 
- Performance profile: Off (0)
- Enterprise/Security profile: On (1)

---

### 9. Tracking Protection

Blocks trackers for privacy and potential performance gains.

| Browser | Policy Name | Type | Notes |
|---------|-------------|------|-------|
| Edge | `TrackingPrevention` | DWORD | 0=Off, 1=Basic, 2=Balanced, 3=Strict |
| Chrome | N/A | - | Uses Safe Browsing |
| Firefox | `EnableTrackingProtection` | Dict | {"Value": true} |
| Brave | Native | - | Brave Shields (always on by default) |

---

### 10. Native Ad Blocking

Built-in ad blocking capabilities.

| Browser | Support | Policy Control |
|---------|---------|----------------|
| Edge | ❌ | N/A |
| Chrome | ❌ | N/A |
| Firefox | ⚠️ | Enhanced Tracking Protection blocks some ads |
| Brave | ✅ | `BraveShieldsEnabled` |
| Opera | ✅ | Built-in ad blocker |
| Vivaldi | ⚠️ | Tracking protection, no native ad block |

---

### 11. WebRTC IP Leak Prevention

Controls WebRTC to prevent IP address exposure for privacy.

| Browser | Policy Name | Type | Values |
|---------|-------------|------|--------|
| Edge | `WebRtcIPHandling` | String | See table below |
| Chrome | `WebRtcIPHandling` | String | See table below |
| Firefox | Preferences | Dict | `media.peerconnection.ice.*` settings |
| Brave | `WebRtcIPHandling` | String | See table below |
| Opera | `WebRtcIPHandling` | String | See table below |
| Vivaldi | `WebRtcIPHandling` | String | See table below |

**WebRtcIPHandling Values**:
| Value | Description |
|-------|-------------|
| `default` | No restrictions (exposes all IPs) |
| `default_public_and_private_interfaces` | Exposes public and private IPs |
| `default_public_interface_only` | Only exposes public IP |
| `disable_non_proxied_udp` | **Most private** - Forces proxy for all WebRTC |

**Firefox Preferences for WebRTC**:
```json
{
  "media.peerconnection.ice.default_address_only": true,
  "media.peerconnection.ice.no_host": true,
  "media.peerconnection.ice.proxy_only_if_behind_proxy": true
}
```

**Additional Chromium Policies**:
| Policy | Type | Description |
|--------|------|-------------|
| `WebRtcLocalIpsAllowedUrls` | List | URLs allowed to see local IPs (empty = none) |
| `WebRtcEventLogCollectionAllowed` | DWORD | 0=Disable WebRTC logging |

**Recommendation**:
- Privacy profile: `disable_non_proxied_udp` (maximum protection)
- Enterprise: `default_public_interface_only` (balanced)
- Performance: `default` (no restrictions)

---

## Additional Chromium Policies

### Cache and Storage

| Policy | Type | Description |
|--------|------|-------------|
| `DiskCacheSize` | DWORD | Disk cache size in bytes (0 = default) |
| `DiskCacheDir` | String | Custom cache directory path |
| `MediaCacheSize` | DWORD | Media cache size in bytes |

### JavaScript and Rendering

| Policy | Type | Description |
|--------|------|-------------|
| `JavaScriptJitEnabled` | DWORD | Enable JIT compilation (1=on) |
| `DefaultJavaScriptSetting` | DWORD | 1=Allow, 2=Block |
| `DefaultImagesSetting` | DWORD | 1=Allow, 2=Block |
| `DefaultWebBluetoothGuardSetting` | DWORD | 2=Block (saves resources) |
| `DefaultWebUsbGuardSetting` | DWORD | 2=Block (saves resources) |

### Process Management

| Policy | Type | Description |
|--------|------|-------------|
| `SitePerProcess` | DWORD | Site isolation (1=on, security vs memory) |
| `TotalMemoryLimitMb` | DWORD | Maximum memory usage limit |
| `RendererProcessLimit` | DWORD | Max renderer processes |

---

## Firefox-Specific Policies

### Performance

| Policy | Type | Description |
|--------|------|-------------|
| `DisableTelemetry` | Boolean | Reduce background data collection |
| `DisablePocket` | Boolean | Remove Pocket integration |
| `DisableFirefoxStudies` | Boolean | Prevent experimental features |
| `DisableFirefoxAccounts` | Boolean | Remove sync prompts |
| `OverrideFirstRunPage` | String | Skip first-run experience |

### about:config Preferences (via Preferences policy)

```json
{
  "Preferences": {
    "browser.cache.disk.capacity": 1048576,
    "browser.cache.memory.capacity": 262144,
    "network.http.max-connections": 256,
    "network.http.max-persistent-connections-per-server": 8,
    "browser.tabs.unloadOnLowMemory": true,
    "gfx.webrender.all": true,
    "layers.acceleration.force-enabled": true
  }
}
```

---

## Optimization Profiles Summary

### Highest Performance
| Setting | Edge | Chrome | Firefox | Brave |
|---------|------|--------|---------|-------|
| Hardware Accel | ✅ On | ✅ On | ✅ On | ✅ On |
| Tab Sleep Timeout | 15 min | N/A | N/A | N/A |
| Memory Saver | ✅ | ✅ | - | ✅ |
| Network Predict | Always | Always | ✅ | Always |
| Startup Boost | ✅ | - | - | - |
| Background Mode | ✅ | ✅ | - | ✅ |
| Efficiency Mode | Balanced | - | - | - |

### Resource Minimum
| Setting | Edge | Chrome | Firefox | Brave |
|---------|------|--------|---------|-------|
| Hardware Accel | ❌ Off | ❌ Off | ❌ Off | ❌ Off |
| Tab Sleep Timeout | 5 min | N/A | N/A | N/A |
| Memory Saver | ✅ | ✅ | - | ✅ |
| Network Predict | Never | Never | ❌ | Never |
| Startup Boost | ❌ | - | - | - |
| Background Mode | ❌ | ❌ | - | ❌ |
| Efficiency Mode | Max Savings | - | - | - |

### Privacy
| Setting | Edge | Chrome | Firefox | Brave |
|---------|------|--------|---------|-------|
| WebRTC IP Handling | disable_non_proxied_udp | disable_non_proxied_udp | Preferences | disable_non_proxied_udp |
| WebRTC Logging | ❌ Off | ❌ Off | - | ❌ Off |
| Network Predict | Never | Never | ❌ | Never |
| Tracking Protection | Strict | - | ✅ | ✅ Shields |
| Safe Browsing | ❌ Off | ❌ Off | - | ❌ Off |
| Telemetry | ❌ Off | ❌ Off | ❌ Off | ❌ Off |
| Autofill | ❌ Off | ❌ Off | ❌ Off | ❌ Off |
| Password Manager | ❌ Off | ❌ Off | ❌ Off | ❌ Off |

---

## Gap Analysis & Workarounds

### Firefox Lacks Tab Sleeping Policy
**Issue**: Firefox doesn't have policy-controlled tab sleeping.
**Workaround**: Use `Preferences` policy to set:
```json
{
  "browser.tabs.unloadOnLowMemory": true,
  "browser.sessionstore.interval": 300000
}
```

### Chrome Lacks Startup Boost
**Issue**: Chrome doesn't have Edge's startup boost feature.
**Workaround**: 
1. Enable background mode to keep Chrome warm
2. Add Chrome to Windows startup

### Firefox Lacks Background Mode Policy
**Issue**: Firefox doesn't support background mode via policy.
**Workaround**: Not possible - Firefox by design closes fully.

### Brave Shields Not in Standard Chromium Policies
**Issue**: Brave's ad blocking is proprietary.
**Solution**: We added `BraveShieldsEnabled` policy support.

---

## Future Enhancements

1. ~~**WebRTC IP Leak Prevention**~~ ✅ *Completed in v2.3.0*
2. **Extension Management** - Allowlist/blocklist extension controls
3. **Proxy Configuration** - Enterprise proxy settings
4. **Certificate Pinning** - Security-focused certificate policies
5. **Download Restrictions** - Control download types and locations
6. **Print Prevention** - Disable printing for sensitive environments

---

## References

- [Microsoft Edge Enterprise Policies](https://learn.microsoft.com/en-us/deployedge/microsoft-edge-policies)
- [Chrome Enterprise Policies](https://chromeenterprise.google/policies/)
- [Firefox Enterprise Policies](https://mozilla.github.io/policy-templates/)
- [Brave Browser Policies](https://support.brave.com/hc/en-us/articles/360039248271)

---

*Last Updated: January 2026*
*Version: 2.4.0*
