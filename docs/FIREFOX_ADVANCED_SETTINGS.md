# Firefox Advanced Performance Settings

This document details the advanced performance settings added to Firefox/Gecko-based browser profiles in `optimize-browsers`. These settings provide fine-grained control over GPU acceleration, caching, network connections, and process management.

## Overview

Firefox profiles now include extensive `about:config` preferences that optimize:

- **WebRender GPU Acceleration**: Hardware-accelerated rendering engine
- **Cache Management**: Disk and memory cache sizing
- **Connection Pooling**: HTTP connection limits and pipelining
- **Process Management**: Content process counts for multi-process Firefox
- **Session Management**: Save intervals and tab management

## Settings by Profile

### highest_performance

Optimized for maximum performance on powerful hardware.

#### Cache Settings

```yaml
browser.cache.disk.capacity: 1048576       # 1GB disk cache
browser.cache.memory.capacity: 262144      # 256MB memory cache
browser.cache.disk.enable: true
browser.cache.memory.enable: true
```

**Impact**: Large caches reduce server requests and speed up page loading. Requires sufficient disk space and RAM.

#### Network Connections

```yaml
network.http.max-connections: 256                              # Total connections
network.http.max-persistent-connections-per-server: 8          # Per server
network.http.max-persistent-connections-per-proxy: 32          # Via proxy
network.http.pipelining: true                                  # Pipeline requests
```

**Impact**: High connection limits maximize parallelism for faster page loads. May overwhelm slower networks.

#### WebRender Acceleration

```yaml
gfx.webrender.all: true                    # Force WebRender everywhere
gfx.webrender.enabled: true
gfx.webrender.force-disabled: false
gfx.webrender.compositor: true             # GPU compositor
```

**Impact**: Maximum GPU utilization for smoothest rendering. Requires modern GPU with OpenGL/DirectX support.

#### Hardware Acceleration

```yaml
layers.acceleration.force-enabled: true    # Force GPU layers
gfx.canvas.accelerated: true               # Accelerate canvas
```

**Impact**: Offloads rendering to GPU for better performance. May cause issues with older/incompatible GPUs.

#### Process Management

```yaml
dom.ipc.processCount: 8                    # 8 content processes
browser.sessionstore.interval: 60000       # Save every 1 minute
```

**Impact**: More processes improve parallelism but use more RAM. Faster saves prevent data loss.

---

### balanced

Balanced settings for typical use cases.

#### Cache Settings

```yaml
browser.cache.disk.capacity: 524288        # 512MB disk cache
browser.cache.memory.capacity: 131072      # 128MB memory cache
browser.cache.disk.enable: true
browser.cache.memory.enable: true
```

**Impact**: Moderate caches balance performance and resource usage.

#### Network Connections

```yaml
network.http.max-connections: 128
network.http.max-persistent-connections-per-server: 6
network.http.max-persistent-connections-per-proxy: 16
network.http.pipelining: false             # Disabled for stability
```

**Impact**: Conservative connection limits ensure stability while maintaining good performance.

#### WebRender Acceleration

```yaml
gfx.webrender.all: true                    # Enable WebRender
gfx.webrender.enabled: true
gfx.webrender.force-disabled: false
```

**Impact**: GPU acceleration enabled but not forced, allowing fallback if issues occur.

#### Process Management

```yaml
dom.ipc.processCount: 4                    # 4 content processes
browser.sessionstore.interval: 120000      # Save every 2 minutes
```

**Impact**: Moderate process count balances performance and memory usage.

---

### resource_min

Optimized for low-resource systems and battery conservation.

#### Cache Settings

```yaml
browser.cache.disk.capacity: 131072        # 128MB disk cache
browser.cache.memory.capacity: 32768       # 32MB memory cache
browser.cache.disk.enable: true
browser.cache.memory.enable: true
browser.cache.disk.smart_size.enabled: true # Auto-adjust cache
```

**Impact**: Minimal caches reduce memory/disk usage. Smart sizing adapts to available resources.

#### Network Connections

```yaml
network.http.max-connections: 64
network.http.max-persistent-connections-per-server: 4
network.http.max-persistent-connections-per-proxy: 8
network.http.pipelining: false             # Disabled for stability
```

**Impact**: Conservative limits reduce memory overhead and CPU usage.

#### Tab Management

```yaml
browser.tabs.unloadOnLowMemory: true       # Aggressive tab unloading
browser.tabs.remote.autostart: false       # Single process mode
browser.tabs.animate: false                # Disable animations
browser.sessionhistory.max_entries: 10     # Limit history
```

**Impact**: Aggressive memory saving through tab unloading and single-process mode.

#### WebRender & Acceleration

```yaml
gfx.webrender.all: false                   # Disable WebRender
gfx.webrender.enabled: false
layers.acceleration.force-enabled: false   # Disable GPU acceleration
gfx.canvas.accelerated: false
```

**Impact**: Software rendering uses less power and memory, ideal for battery life and weak GPUs.

#### Process Management

```yaml
dom.ipc.processCount: 1                    # Single content process
browser.sessionstore.interval: 300000      # Save every 5 minutes
```

**Impact**: Minimal processes and infrequent saves reduce CPU and I/O overhead.

---

### enterprise

Enterprise-focused settings balancing performance, security, and manageability.

#### Cache Settings

```yaml
browser.cache.disk.capacity: 524288        # 512MB disk cache
browser.cache.memory.capacity: 131072      # 128MB memory cache
```

**Impact**: Moderate caching suitable for managed environments.

#### Network Connections

```yaml
network.http.max-connections: 128
network.http.max-persistent-connections-per-server: 6
network.http.max-persistent-connections-per-proxy: 16
network.http.pipelining: false             # Disabled for compatibility
```

**Impact**: Enterprise-appropriate limits ensure compatibility with corporate infrastructure.

#### Security Enhancements

```yaml
security.ssl.require_safe_negotiation: true
security.tls.version.min: 3                # TLS 1.2 minimum
network.stricttransportsecurity.preloadlist: true
```

**Impact**: Enhanced security for corporate environments.

#### WebRender & Process Management

```yaml
gfx.webrender.all: true
layers.acceleration.force-enabled: true
dom.ipc.processCount: 4
browser.sessionstore.interval: 120000      # 2 minutes
```

**Impact**: Balanced performance with security and manageability.

---

### privacy

Privacy-focused settings with moderate performance.

#### Cache Settings

```yaml
browser.cache.disk.capacity: 262144        # 256MB disk cache
browser.cache.memory.capacity: 65536       # 64MB memory cache
```

**Impact**: Moderate caches balance privacy (less stored data) and performance.

#### Network Connections

```yaml
network.http.max-connections: 96
network.http.max-persistent-connections-per-server: 6
network.http.max-persistent-connections-per-proxy: 12
network.http.pipelining: false             # Disabled for privacy
```

**Impact**: Conservative limits reduce fingerprinting surface while maintaining usability.

#### WebRender & Acceleration

```yaml
gfx.webrender.all: true
layers.acceleration.force-enabled: true
```

**Impact**: GPU acceleration enabled for performance, but with privacy-focused network settings.

#### Process Management

```yaml
dom.ipc.processCount: 4
browser.sessionstore.interval: 180000      # 3 minutes
```

**Impact**: Standard process count with less frequent session saves for privacy.

---

## Understanding the Settings

### WebRender (gfx.webrender.*)

**What it is**: Firefox's modern GPU-accelerated rendering engine, replacing the older software renderer.

**Benefits**:

- Smoother scrolling and animations
- Reduced CPU usage for rendering
- Better performance on complex web pages
- Hardware-accelerated CSS effects

**Requirements**:

- Modern GPU with OpenGL 3.2+ or DirectX 11+
- Updated graphics drivers
- May not work well on older Intel integrated GPUs

**Settings**:

- `gfx.webrender.all`: Enable WebRender for all windows
- `gfx.webrender.enabled`: Enable WebRender (with auto-detection)
- `gfx.webrender.force-disabled`: Override to disable
- `gfx.webrender.compositor`: Use GPU for compositing

### Cache Management (browser.cache.*)

**What it is**: Firefox stores web content locally to avoid re-downloading.

**Settings**:

- `browser.cache.disk.capacity`: Disk cache size in KB
- `browser.cache.memory.capacity`: RAM cache size in KB  
- `browser.cache.disk.enable`: Enable disk caching
- `browser.cache.memory.enable`: Enable memory caching
- `browser.cache.disk.smart_size.enabled`: Auto-adjust based on available space

**Recommendations**:

- **High-performance**: 1GB+ disk, 256MB+ RAM cache
- **Balanced**: 512MB disk, 128MB RAM cache
- **Low-resource**: 128MB disk, 32MB RAM cache with smart sizing

### Connection Pooling (network.http.*)

**What it is**: Firefox maintains persistent HTTP connections to speed up requests.

**Settings**:

- `network.http.max-connections`: Total simultaneous connections (default: 900)
- `network.http.max-persistent-connections-per-server`: Per-server limit (default: 6)
- `network.http.max-persistent-connections-per-proxy`: Via proxy limit (default: 32)
- `network.http.pipelining`: Send multiple requests without waiting for responses

**Recommendations**:

- **High-performance**: 256 total, 8 per-server, pipelining enabled
- **Balanced**: 128 total, 6 per-server, pipelining disabled
- **Low-resource**: 64 total, 4 per-server, pipelining disabled

**Note**: Pipelining can cause issues with some servers; use cautiously.

### Process Management (dom.ipc.*)

**What it is**: Multi-process Firefox (e10s) runs content in separate processes for stability and security.

**Settings**:

- `dom.ipc.processCount`: Number of content processes
- `browser.tabs.remote.autostart`: Enable multi-process mode

**Recommendations**:

- **High-performance**: 8 processes (more parallelism)
- **Balanced**: 4 processes (good balance)
- **Low-resource**: 1 process (minimize overhead)

**Trade-offs**: More processes improve isolation and parallelism but use more RAM.

### Session Management

**Settings**:

- `browser.sessionstore.interval`: How often to save session (milliseconds)
- `browser.sessionstore.max_tabs_undo`: Number of closed tabs to remember

**Recommendations**:

- **Frequent saves**: 60000ms (1 min) - better crash recovery, more I/O
- **Balanced**: 120000ms (2 min) - good compromise
- **Infrequent**: 300000ms (5 min) - less overhead, higher data loss risk

---

## Hardware Acceleration Settings

### Canvas Acceleration (gfx.canvas.accelerated)

Offloads HTML5 Canvas operations to GPU.

**Benefits**: Faster canvas-based games, visualizations, and graphics.

**Requirements**: Modern GPU with good driver support.

### Layer Acceleration (layers.acceleration.force-enabled)

Forces GPU compositing for page layers.

**Benefits**: Smoother scrolling, CSS transforms, and animations.

**Note**: `force-enabled` overrides Firefox's auto-detection; use with caution.

---

## Platform-Specific Notes

### Windows

- WebRender uses DirectX 11 on Windows 10+
- Works best with discrete GPUs (NVIDIA/AMD)
- Intel integrated GPUs may have mixed results

### Linux

- Requires OpenGL 3.2+ support
- Works well with Mesa drivers 18.0+
- Wayland may require additional configuration

### macOS

- WebRender uses Metal on macOS 10.14+
- Generally works well on all supported Macs
- Integrated Intel GPUs perform better than on Windows

---

## Troubleshooting

### WebRender Issues

**Symptoms**: Black screens, rendering glitches, crashes

**Solutions**:

1. Update graphics drivers
2. Set `gfx.webrender.force-disabled: true`
3. Disable hardware acceleration entirely

### High Memory Usage

**Symptoms**: Firefox using excessive RAM

**Solutions**:

1. Reduce `dom.ipc.processCount`
2. Decrease cache sizes
3. Enable `browser.tabs.unloadOnLowMemory`
4. Consider `resource_min` profile

### Connection Issues

**Symptoms**: Slow loading, timeouts

**Solutions**:

1. Disable `network.http.pipelining`
2. Reduce connection limits
3. Check for proxy/VPN interference

### Session Save Performance

**Symptoms**: Lag when Firefox saves session

**Solutions**:

1. Increase `browser.sessionstore.interval`
2. Reduce `browser.sessionstore.max_tabs_undo`
3. Use SSD for profile directory

---

## Verification

After applying a profile, verify settings:

1. Open Firefox
2. Navigate to `about:config`
3. Search for preference names
4. Confirm values match profile

Example:

```
about:config → gfx.webrender.all → true
about:config → browser.cache.disk.capacity → 1048576
```

---

## References

- [Firefox Policy Templates](https://github.com/mozilla/policy-templates)
- [WebRender Documentation](https://wiki.mozilla.org/Platform/GFX/WebRender)
- [Firefox Performance Tuning](https://wiki.mozilla.org/Performance)
- [about:config Preferences](https://kb.mozillazine.org/About:config_entries)

---

## See Also

- [BROWSER_OPTIMIZATIONS.md](BROWSER_OPTIMIZATIONS.md) - All browser features
- [CONFIGURATION.md](CONFIGURATION.md) - Profile configuration
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md) - General troubleshooting
