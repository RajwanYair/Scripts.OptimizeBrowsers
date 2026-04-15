# Optimize-Browsers

> Cross-platform browser performance optimization for Windows, Linux, and macOS

[![Python](https://img.shields.io/badge/Python-3.9+-3776ab.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20|%20Linux%20|%20macOS-blue.svg)]()

## Overview

**Optimize-Browsers** is a professional Python CLI tool that applies optimized performance settings to all major browsers through platform-native policies. It supports dual-level deployment (admin and user), works on Windows, Linux, and macOS, and provides beautiful terminal output with Rich.

### Supported Browsers

| Browser | Windows | Linux | macOS | Engine |
|---------|:-------:|:-----:|:-----:|--------|
| Microsoft Edge | ✅ | ✅ | ✅ | Chromium |
| Google Chrome | ✅ | ✅ | ✅ | Chromium |
| Mozilla Firefox | ✅ | ✅ | ✅ | Gecko |
| Brave Browser | ✅ | ✅ | ✅ | Chromium |
| Opera | ✅ | ✅ | ✅ | Chromium |
| Vivaldi | ✅ | ✅ | ✅ | Chromium |
| Arc | ✅ | - | ✅ | Chromium |
| Waterfox | ✅ | ✅ | ✅ | Gecko |
| Chromium | ✅ | ✅ | ✅ | Chromium |

### Key Features

- 🚀 **Multiple Performance Profiles**: highest_performance, balanced, resource_min, enterprise, privacy
- 🔧 **Dual-Level Policies**: Admin (system-wide) and User (per-user) deployment
- 🌍 **Cross-Platform**: Windows Registry, Linux JSON, macOS plist
- 🛡️ **Graceful Fallback**: Automatically falls back to user-level if admin unavailable
- 🖥️ **Desktop GUI**: Tkinter-based graphical interface
- 🌐 **Web GUI**: FastAPI-powered browser-based dashboard
- � **Custom Configurations**: YAML config files with profile inheritance
- �📋 **Dry-Run Mode**: Preview changes before applying
- 📊 **Detailed Reporting**: Shows new, updated, unchanged, and skipped settings
- 🔒 **Privacy Profile**: WebRTC IP leak prevention and tracking protection
- ⚙️ **Auto-Install Dependencies**: Installs missing pip packages automatically

---

## Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/optimize-browsers.git
cd optimize-browsers

# Install (no venv required)
pip install -e .

# Or install dependencies manually
pip install click>=8.0 rich>=13.0 pydantic>=2.0
```

### Basic Usage

```bash
# Show system info and detected browsers
optimize-browsers info

# Check current browser status and policies
optimize-browsers status

# Apply highest performance profile (dry-run first)
optimize-browsers apply --profile highest_performance --dry-run

# Apply with custom configuration
optimize-browsers apply --config my-config.yaml

# Apply for real
optimize-browsers apply --profile highest_performance

# Apply privacy profile (WebRTC leak prevention)
optimize-browsers apply --profile privacy

# Apply extension security profile (allowlist mode)
optimize-browsers apply --profile extension_security

# Force-install specific extensions
optimize-browsers apply --profile balanced \
  --force-install cjpalhdlnbpafiamejdnhcphjbkeiagm  # uBlock Origin

# Block all extensions
optimize-browsers apply --profile resource_min --block-all-extensions

# Show verbose output with all changes
optimize-browsers apply --profile balanced --verbose

# Reset all policies
optimize-browsers reset --yes

# List detected browsers
optimize-browsers list-browsers

# Launch desktop GUI
optimize-browsers gui

# Launch web dashboard
optimize-browsers web --port 8080

# Run benchmarks to measure performance
optimize-browsers benchmark --browser edge --before --output before.json
optimize-browsers apply --profile highest_performance
optimize-browsers benchmark --browser edge --after --compare before.json
```

---

## Performance Profiles

| Profile | Description | Best For |
|---------|-------------|----------|
| **highest_performance** | Maximum speed, aggressive optimization | Desktop workstations, power users |
| **balanced** | Balance of performance and resources | General office use |
| **resource_min** | Minimum resource usage, battery saver | Laptops, low-spec machines |
| **enterprise** | Security-focused with performance | Corporate environments |
| **privacy** | WebRTC leak prevention, tracking protection | Privacy-conscious users |
| **extension_security** | Extension allowlist, blocks unauthorized | Enterprise security, compliance |

### Profile Comparison

| Setting | highest_performance | balanced | resource_min | privacy |
|---------|:------------------:|:--------:|:------------:|:-------:|
| Hardware Acceleration | ✅ On | ✅ On | ❌ Off | ✅ On |
| Tab Sleep Timeout | 15 min | 30 min | 5 min | 30 min |
| Network Prediction | Always | WiFi only | Never | Never |
| Background Mode | ✅ On | ❌ Off | ❌ Off | ❌ Off |
| Startup Boost (Edge) | ✅ On | ✅ On | ❌ Off | ❌ Off |
| WebRTC IP Protection | ❌ | ❌ | ❌ | ✅ On |
| Tracking Protection | ❌ | ❌ | ❌ | ✅ Strict |

### Firefox/Gecko Advanced Settings

Firefox profiles now include extensive `about:config` preferences for fine-grained control:

| Setting Category | highest_performance | balanced | resource_min |
|-----------------|:-------------------:|:--------:|:------------:|
| **Disk Cache** | 1GB | 512MB | 128MB |
| **Memory Cache** | 256MB | 128MB | 32MB |
| **HTTP Connections** | 256 (8/server) | 128 (6/server) | 64 (4/server) |
| **Content Processes** | 8 | 4 | 1 |
| **WebRender GPU** | Forced | Enabled | Disabled |
| **Canvas Accel** | ✅ On | ✅ On | ❌ Off |
| **Session Save** | 1 min | 2 min | 5 min |

**New Features**:

- 🚀 **WebRender GPU Acceleration**: Hardware-accelerated rendering (gfx.webrender.*)
- 💾 **Cache Management**: Configurable disk/memory cache sizes (browser.cache.*)
- 🌐 **Connection Pooling**: HTTP connection limits and pipelining (network.http.*)
- ⚙️ **Process Management**: Multi-process Firefox (e10s) configuration (dom.ipc.*)

See [FIREFOX_ADVANCED_SETTINGS.md](docs/FIREFOX_ADVANCED_SETTINGS.md) for detailed documentation.

---

## Dual-Level Policy Deployment

### How It Works

The tool automatically detects your privilege level and deploys policies accordingly:

| Platform | Admin Level | User Level |
|----------|-------------|------------|
| Windows | `HKLM:\SOFTWARE\Policies\...` | `HKCU:\SOFTWARE\Policies\...` |
| Linux | `/etc/opt/{browser}/policies/` | `~/.config/{browser}/policies/` |
| macOS | `/Library/{browser}/policies/` | `~/Library/.../policies/` |

### Running as Admin vs User

```bash
# As Administrator/root: Applies system-wide policies
sudo optimize-browsers apply --profile highest_performance

# As regular user: Applies user-level policies only
optimize-browsers apply --profile highest_performance
# Output: "● Running as User - some admin-only settings will be skipped"
```

### Verbose Output Example

```
● Running as User (user-level policies only)

Microsoft Edge changes:
  + HardwareAccelerationModeEnabled = 1 (new)
  = SleepingTabsEnabled = 1 (unchanged)
  ~ EfficiencyMode = 4 → 5 (updated)
  - RendererCodeIntegrityEnabled (skipped: requires admin)

✓ Applied 8 changes to 2 browser(s)
  (3 new, 1 updated, 4 unchanged, 1 skipped)
```

---

## Policy Verification

After applying settings, verify in your browser:

| Browser | Verification URL |
|---------|-----------------|
| Chrome | `chrome://policy` |
| Edge | `edge://policy` |
| Firefox | `about:policies` |
| Brave | `brave://policy` |
| Opera | `opera://policy` |
| Vivaldi | `vivaldi://policy` |

---

## Project Structure

```
optimize-browsers/
├── src/optimize_browsers/   # Python package
│   ├── __init__.py          # Package exports (v2.4.0)
│   ├── __main__.py          # Entry point with auto-install
│   ├── cli.py               # Click CLI with Rich output
│   ├── config/              # Pydantic models
│   ├── core/                # Business logic
│   │   ├── optimizer.py     # Main optimization engine
│   │   └── profiles.py      # BKM profiles (5 profiles)
│   ├── gui/                 # GUI modules
│   │   ├── desktop.py       # Tkinter desktop GUI
│   │   └── web.py           # FastAPI web dashboard
│   ├── platforms/           # Platform adapters
│   │   ├── base.py          # Abstract interface
│   │   ├── factory.py       # Platform detection
│   │   ├── windows.py       # Windows Registry
│   │   ├── linux.py         # Linux JSON
│   │   └── macos.py         # macOS plist/JSON
│   └── utils/               # Utilities
│       └── theme.py         # Pastel color theme
│
├── tests/                   # pytest test suite (140 tests)
├── docs/                    # Documentation
├── config/                  # Configuration examples
├── archive/                 # Legacy PowerShell files
│
├── pyproject.toml           # Package configuration
├── README.md                # This file
└── optimize-browsers.py     # Main entry point
```

---

## Graphical User Interfaces

### Desktop GUI (Tkinter)

Launch a native desktop application for browser optimization:

```bash
optimize-browsers gui
```

Features:

- 🖥️ Cross-platform (Windows, Linux, macOS)
- 📋 Profile selection with descriptions
- 🔍 Dry-run preview mode
- 📊 Real-time progress tracking
- 🎨 Pastel color theme

### Web Dashboard (FastAPI)

Launch a browser-based dashboard for remote management:

```bash
# Start on default port 8080
optimize-browsers web

# Custom host and port
optimize-browsers web --host 0.0.0.0 --port 8888
```

Features:

- 🌐 Access from any browser
- 📱 Responsive design (desktop/mobile)
- 🔌 REST API for automation
- 📡 Real-time status updates
- 🔐 Authentication-ready

**Dependencies for Web GUI:**

```bash
pip install fastapi uvicorn
```

---

## Documentation

- [Browser Optimizations](docs/BROWSER_OPTIMIZATIONS.md) - Feature matrix and policy reference
- [Extension Management](docs/EXTENSION_MANAGEMENT.md) - Extension control and security
- [Quick Start Guide](docs/QUICK_START.md) - Getting started
- [Configuration Guide](docs/CONFIGURATION.md) - Advanced configuration
- [Custom Configuration](docs/CUSTOM_CONFIG.md) - YAML config files and profile inheritance
- [Troubleshooting](docs/TROUBLESHOOTING.md) - Common issues
- [Roadmap](docs/ROADMAP.md) - Planned features

---

## Development

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-cov

# Run all tests
pytest

# Run with coverage
pytest --cov=optimize_browsers

# Run specific test file
pytest tests/test_settings.py
```

### Project Standards

- Python 3.9+ (tested up to 3.14)
- Type hints throughout
- Pydantic models for configuration
- Click for CLI, Rich for output
- pytest for testing

---

## Enterprise Deployment

### Windows (Intune/SCCM)

```powershell
# Install Python package
pip install optimize-browsers

# Apply profile
python -m optimize_browsers apply --profile enterprise
```

### Linux (Ansible)

```yaml
- name: Apply browser optimizations
  command: optimize-browsers apply --profile enterprise
  become: yes
```

### macOS (Jamf)

```bash
#!/bin/bash
/usr/local/bin/python3 -m optimize_browsers apply --profile enterprise
```

---

## Contributing

Contributions are welcome! See [ROADMAP.md](ROADMAP.md) for planned features.

1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Submit a pull request

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## Acknowledgments

- Microsoft Edge Enterprise Documentation
- Chrome Enterprise Policies
- Mozilla Firefox Policy Templates
- Brave Browser Documentation

---

**Note**: This tool modifies browser policy settings. Always test with `--dry-run` first and verify changes in your browser's policy page.
