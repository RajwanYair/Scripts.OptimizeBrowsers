# Optimize-Browsers v2.1 - Cross-Platform Guide

> Cross-platform browser performance optimization for Windows, Linux, WSL, and macOS

## What's New in v2.1

Version 2.1 introduces a complete **Python-based cross-platform rewrite** while maintaining backward compatibility with the original PowerShell version for Windows users.

### New Features

- 🌐 **True Cross-Platform**: Windows, Linux, WSL, and macOS support
- 🐍 **Python CLI**: Modern Click-based CLI with Rich terminal output
- 📦 **pip Installable**: Install via `pip install -e .`
- 🧪 **pytest Testing**: Comprehensive test suite with CI/CD
- 🎨 **Beautiful Output**: Rich tables, colors, and progress indicators

## Installation

### Python CLI (Recommended)

```bash
# From source
git clone https://github.com/yourusername/optimize-browsers.git
cd optimize-browsers
pip install -e .

# Verify installation
optimize-browsers --version
```

### Legacy PowerShell (Windows only)

```powershell
# Use the original PowerShell script
.\optimize-browsers.ps1 help
```

## Quick Start

```bash
# List detected browsers
optimize-browsers list-browsers

# Check current status
optimize-browsers status

# Preview changes (dry-run)
optimize-browsers apply --profile highest_performance --dry-run

# Apply optimizations (requires admin/root)
sudo optimize-browsers apply --profile highest_performance
```

## Supported Platforms

| Platform | Policy Mechanism | Privilege Required |
|----------|------------------|-------------------|
| **Windows** | Registry (`HKLM:\SOFTWARE\Policies\...`) | Administrator |
| **Linux/WSL** | JSON files (`/etc/opt/{browser}/policies/...`) | root (sudo) |
| **macOS** | JSON/plist files (`/Library/{vendor}/...`) | root (sudo) |

## Supported Browsers (11)

### Chromium-based
- Microsoft Edge
- Google Chrome
- Brave Browser
- Opera / Opera GX
- Vivaldi
- Arc
- Chromium

### Gecko-based
- Mozilla Firefox
- Waterfox

## Performance Profiles

| Profile | Description |
|---------|-------------|
| `highest_performance` | Maximum speed, aggressive optimizations |
| `balanced` | Good performance with moderate resources |
| `resource_min` | Minimum resources, ideal for battery |
| `enterprise` | Security-focused with corporate settings |

## Command Reference

```bash
# Core commands
optimize-browsers apply --profile <name>    # Apply optimizations
optimize-browsers status                     # Show current settings
optimize-browsers reset                      # Remove all policies

# Information commands
optimize-browsers list-browsers             # List detected browsers
optimize-browsers list-profiles             # List available profiles
optimize-browsers info                      # Show system information

# Options
--profile, -p       Optimization profile to apply
--keep-awake        URLs to keep active (repeatable)
--browser           Target specific browser(s)
--dry-run           Preview changes without applying
--verbose           Enable verbose output
```

## Examples

### Apply with Keep-Awake URLs

```bash
sudo optimize-browsers apply \
  --profile balanced \
  --keep-awake "teams.microsoft.com" \
  --keep-awake "outlook.office.com"
```

### Target Specific Browsers

```bash
sudo optimize-browsers apply \
  --profile enterprise \
  --browser chrome \
  --browser edge
```

### Windows (PowerShell as Admin)

```powershell
# Open elevated PowerShell
Start-Process pwsh -Verb RunAs

# Run optimization
optimize-browsers apply --profile highest_performance
```

### Linux/WSL

```bash
# Install and run
pip install -e .
sudo optimize-browsers apply --profile highest_performance
```

## Verifying Applied Policies

After applying optimizations, verify in your browser:

| Browser | Verification URL |
|---------|-----------------|
| Chrome | `chrome://policy` |
| Edge | `edge://policy` |
| Firefox | `about:policies` |
| Brave | `brave://policy` |
| Opera | `opera://policy` |
| Vivaldi | `vivaldi://policy` |

## Project Structure

```
optimize-browsers/
├── pyproject.toml              # Python packaging (PEP 517/518)
├── src/
│   └── optimize_browsers/      # Python package
│       ├── cli.py              # Click CLI
│       ├── core/               # Business logic
│       ├── platforms/          # Windows/Linux/macOS adapters
│       └── config/             # Pydantic models
├── scripts/
│   ├── optimize-browsers       # Unix shell wrapper
│   └── optimize-browsers-wrapper.ps1  # PowerShell wrapper
├── tests/                      # pytest test suite
├── config/                     # YAML configuration
└── optimize-browsers.ps1       # Legacy PowerShell (Windows)
```

## Development

```bash
# Install with dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Linting
ruff check src/

# Type checking
mypy src/optimize_browsers
```

## Migration from v1.x (PowerShell)

The Python CLI uses similar commands with minor differences:

| PowerShell (v1.x) | Python CLI (v2.1) |
|-------------------|-------------------|
| `.\optimize-browsers.ps1 apply -Profile HighestPerformance` | `optimize-browsers apply --profile highest_performance` |
| `.\optimize-browsers.ps1 status` | `optimize-browsers status` |
| `.\optimize-browsers.ps1 list-profiles` | `optimize-browsers list-profiles` |

Key differences:
- Profile names use `snake_case` instead of `PascalCase`
- Options use `--kebab-case` instead of `-PascalCase`
- Runs as a system command instead of script
