# Configuration Guide

This guide covers all configuration options for Optimize-Browsers.

## Configuration Hierarchy

Settings are applied in this order (later overrides earlier):

1. **Default configuration** (`config/default.yaml`)
2. **Custom configuration file** (via `-ConfigFile` parameter)
3. **Environment variables**
4. **Command-line arguments** (highest priority)

## Configuration File Format

Configuration files use YAML format. Here's the complete structure:

```yaml
# Application metadata
application:
  name: Optimize-Browsers
  version: 1.0.0

# Default optimization profile
# Options: HighestPerformance, Balanced, ResourceMin
profile: HighestPerformance

# URLs to keep active (never sleep/discard)
keep_awake_urls:
  - teams.microsoft.com
  - outlook.office.com
  - portal.azure.com

# Block all browser extensions
block_all_extensions: false

# Logging configuration
logging:
  level: Info          # Debug, Info, Warning, Error, Critical
  file: null           # Path to log file, or null for console only
  max_size: 10485760   # Max log file size in bytes (10MB)
  backup_count: 5      # Number of backup logs to keep
  timestamps: true     # Include timestamps in output

# Browser-specific settings
browsers:
  edge:
    enabled: true
    policy_path: HKLM:\SOFTWARE\Policies\Microsoft\Edge
  chrome:
    enabled: true
    policy_path: HKLM:\SOFTWARE\Policies\Google\Chrome

# Backup settings
backup:
  enabled: true
  directory: backups
  keep_count: 5

# Enterprise automation settings
enterprise:
  skip_confirmations: false
  strict_exit_codes: true
```

## Using Configuration Files

### Default Configuration

The tool automatically loads `config/default.yaml` on startup.

### Custom Configuration

Specify a custom configuration file:

```powershell
.\optimize-browsers.ps1 apply -ConfigFile C:\MyConfig\browser-config.yaml
```

### Enterprise Configuration

An enterprise-ready example is provided:

```powershell
.\optimize-browsers.ps1 apply -ConfigFile .\config\enterprise.yaml
```

## Environment Variables

Override settings via environment variables:

| Variable | Description |
|----------|-------------|
| `OPTIMIZE_BROWSERS_PROFILE` | Default profile |
| `OPTIMIZE_BROWSERS_LOG_LEVEL` | Logging level |
| `OPTIMIZE_BROWSERS_KEEP_AWAKE` | Comma-separated URLs |

Example:

```powershell
$env:OPTIMIZE_BROWSERS_PROFILE = "Balanced"
$env:OPTIMIZE_BROWSERS_KEEP_AWAKE = "teams.microsoft.com,outlook.office.com"
.\optimize-browsers.ps1 apply
```

## Command-Line Arguments

Command-line arguments have the highest priority:

```powershell
.\optimize-browsers.ps1 apply `
    -Profile Balanced `
    -KeepAwakeUrls "teams.microsoft.com","outlook.office.com" `
    -BlockAllExtensions
```

## Profile Configuration

Profiles are defined in `config/profiles.yaml`. Each profile contains settings for Edge and Chrome:

```yaml
profiles:
  HighestPerformance:
    description: Maximum speed and responsiveness
    edge:
      SleepingTabsEnabled: 1
      SleepingTabsTimeout: 900
      # ... more settings
    chrome:
      HighEfficiencyModeEnabled: 1
      # ... more settings
```

### Available Settings

#### Edge Settings

| Setting | Values | Description |
|---------|--------|-------------|
| `SleepingTabsEnabled` | 0, 1 | Enable sleeping tabs |
| `SleepingTabsTimeout` | seconds | Time before tabs sleep |
| `AutoDiscardSleepingTabsEnabled` | 0, 1 | Auto-discard sleeping tabs |
| `HardwareAccelerationModeEnabled` | 0, 1 | GPU acceleration |
| `StartupBoostEnabled` | 0, 1 | Startup boost |
| `EfficiencyModeEnabled` | 0, 1 | Enable efficiency mode |
| `EfficiencyMode` | 0-5 | Efficiency mode level |
| `BackgroundModeEnabled` | 0, 1 | Background mode |
| `NetworkPredictionOptions` | 0, 1, 2 | Network prediction |

#### Chrome Settings

| Setting | Values | Description |
|---------|--------|-------------|
| `HardwareAccelerationModeEnabled` | 0, 1 | GPU acceleration |
| `HighEfficiencyModeEnabled` | 0, 1 | Memory saver mode |
| `BackgroundModeEnabled` | 0, 1 | Background mode |
| `NetworkPredictionOptions` | 0, 1, 2 | Network prediction |

### NetworkPredictionOptions Values

| Value | Description |
|-------|-------------|
| 0 | Predict on any network connection |
| 1 | Predict on non-cellular connections |
| 2 | Don't predict (disabled) |

### EfficiencyMode Values (Edge)

| Value | Description |
|-------|-------------|
| 0 | AlwaysActive |
| 1 | NeverActive |
| 2 | ActiveWhenUnplugged |
| 3 | ActiveWhenUnpluggedBatteryLow |
| 4 | BalancedSavings |
| 5 | MaximumSavings |

## Keep-Awake URLs

Sites in this list are never put to sleep or discarded. Common URLs for enterprise:

```yaml
keep_awake_urls:
  # Microsoft 365
  - teams.microsoft.com
  - outlook.office.com
  - outlook.office365.com
  
  # Azure
  - portal.azure.com
  - dev.azure.com
  
  # SSO/Identity
  - login.microsoftonline.com
  - myapps.microsoft.com
  
  # Add your organization's URLs
  - your-company.okta.com
  - sso.your-company.com
```

## Enterprise Deployment Tips

### Silent Deployment

For SCCM/Intune deployment:

```yaml
enterprise:
  skip_confirmations: true
  strict_exit_codes: true
```

### Centralized Logging

Log to a central location:

```yaml
logging:
  level: Info
  file: \\server\logs\browser-optimization\%COMPUTERNAME%.log
```

### Backup Before Changes

Enable backups for rollback capability:

```yaml
backup:
  enabled: true
  directory: \\server\backups\browser-policies
  keep_count: 10
```

## Creating Custom Profiles

To create a custom profile, add it to `config/profiles.yaml`:

```yaml
profiles:
  MyCustomProfile:
    description: My custom optimization settings
    edge:
      SleepingTabsEnabled: 1
      SleepingTabsTimeout: 600
      HardwareAccelerationModeEnabled: 1
      # Add your settings...
    chrome:
      HighEfficiencyModeEnabled: 1
      # Add your settings...
```

Then use it:

```powershell
.\optimize-browsers.ps1 apply -Profile MyCustomProfile
```

## Policy References

For complete policy documentation:

- **Edge**: [Microsoft Edge Browser Policies](https://learn.microsoft.com/en-us/deployedge/microsoft-edge-policies)
- **Chrome**: [Chrome Enterprise Policies](https://chromeenterprise.google/policies/)
