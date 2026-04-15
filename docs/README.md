# Documentation Index

Welcome to the Optimize-Browsers documentation.

## Guides

| Document | Description |
|----------|-------------|
| [Quick Start](QUICK_START.md) | Get started in 5 minutes |
| [Configuration](CONFIGURATION.md) | Full configuration reference |
| [Troubleshooting](TROUBLESHOOTING.md) | Solve common problems |

## Reference

| Document | Description |
|----------|-------------|
| [Universal Project Spec](UNIVERSAL_PROJECT_SPEC.md) | Framework for building professional projects |

## Overview

Optimize-Browsers applies performance-optimized settings to Microsoft Edge and Google Chrome browsers through Windows Group Policy registry settings.

## Features

- **Multiple Profiles**: HighestPerformance, Balanced, ResourceMin
- **Keep-Awake URLs**: Prevent critical sites from sleeping
- **Extension Control**: Block extensions if needed
- **Dry-Run Mode**: Preview before applying
- **YAML Configuration**: Easy to read and modify

## Quick Reference

```powershell
# Apply settings
.\optimize-browsers.ps1 apply -Profile HighestPerformance

# Check status
.\optimize-browsers.ps1 status

# Preview changes
.\optimize-browsers.ps1 apply -DryRun

# Reset policies
.\optimize-browsers.ps1 reset

# Show help
.\optimize-browsers.ps1 help
```

## Support

For issues, see [Troubleshooting](TROUBLESHOOTING.md).
