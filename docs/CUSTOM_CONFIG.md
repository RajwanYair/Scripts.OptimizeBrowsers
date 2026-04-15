# Custom Configuration Guide

## Overview

Optimize-Browsers supports custom configuration files that allow you to:

- Create custom optimization profiles with inheritance
- Override specific browser settings
- Define browser-specific keep-awake URLs
- Manage extensions and downloads
- Configure deployment options

## Quick Start

```bash
# Apply a custom configuration
optimize-browsers apply --config my-config.yaml

# Use a specific profile from your custom config
optimize-browsers apply --profile my_custom --config my-config.yaml

# Preview changes before applying
optimize-browsers apply --config my-config.yaml --dry-run
```

## Configuration File Structure

### Basic Example

```yaml
# custom.yaml
profiles:
  my_profile:
    extends: balanced
    description: "My custom settings"
    
    overrides:
      chromium:
        SleepingTabsTimeout: 1800  # 30 minutes
    
    exceptions:
      edge:
        keep_awake:
          - "teams.microsoft.com"
```

## Profile Inheritance

Custom profiles can extend built-in profiles:

- `highest_performance` - Maximum speed
- `balanced` - Good performance with reasonable resources
- `resource_min` - Minimal resource usage
- `enterprise` - Security-focused settings
- `privacy` - Privacy protection enabled

### Example: Custom Developer Profile

```yaml
profiles:
  developer:
    extends: highest_performance
    description: "Optimized for development"
    
    overrides:
      chromium:
        # Keep dev tools always enabled
        SleepingTabsEnabled: 0
        HardwareAccelerationModeEnabled: 1
      
      firefox:
        DisableDeveloperTools: 0
    
    exceptions:
      all:
        keep_awake:
          - "localhost:*"
          - "127.0.0.1:*"
          - "*.local"
          - "github.com"
          - "stackoverflow.com"
```

## Browser-Specific Overrides

Override settings for specific browser engines:

```yaml
profiles:
  my_profile:
    extends: balanced
    
    overrides:
      # Applies to all Chromium browsers (Edge, Chrome, Brave, etc.)
      chromium:
        HardwareAccelerationModeEnabled: 1
        NetworkPredictionOptions: 2  # WiFi only
      
      # Firefox-specific
      firefox:
        HardwareAcceleration: 1
        EnableTrackingProtection_Value: 2
      
      # Browser-specific overrides (takes precedence)
      edge:
        StartupBoostEnabled: 1
      
      chrome:
        HighEfficiencyModeEnabled: 1
```

## Keep-Awake Exceptions

Prevent specific sites from being put to sleep:

```yaml
profiles:
  work_profile:
    extends: balanced
    
    exceptions:
      # Apply to all browsers
      all:
        keep_awake:
          - "*.company.com"
          - "teams.microsoft.com"
      
      # Browser-specific exceptions
      edge:
        keep_awake:
          - "outlook.office.com"
          - "portal.azure.com"
      
      chrome:
        keep_awake:
          - "mail.google.com"
          - "calendar.google.com"
```

## Global Settings

### Extension Management

```yaml
settings:
  extensions:
    # Block all extensions except allowlist
    block_all_extensions: false
    
    # Force-install extensions (by Chrome Web Store ID)
    force_install:
      - "cjpalhdlnbpafiamejdnhcphjbkeiagm"  # uBlock Origin
      - "mnjggcdmjocbbbhaepdhchncahnbgone"  # SponsorBlock
    
    # Block specific extensions
    blocked:
      - "bad-extension-id"
```

### Download Restrictions

```yaml
settings:
  downloads:
    # Allowed file types
    allowed_types:
      - "pdf"
      - "docx"
      - "xlsx"
      - "zip"
    
    # Default download location
    default_location: "~/Downloads"
    
    # Prompt for download location
    prompt_for_download: true
```

### Deployment Options

```yaml
deployment:
  # Prefer admin-level policies when available
  prefer_admin: true
  
  # Skip browsers with errors (continue with others)
  skip_on_error: true
  
  # Backup policies before applying
  backup_before_apply: true
  
  # Backup location
  backup_location: "~/.config/optimize-browsers/backups"
```

## Browser-Specific Settings

Apply global settings to specific browsers:

```yaml
browsers:
  edge:
    enabled: true
    settings:
      EdgeEnhanceImagesEnabled: 1
      StartupBoostEnabled: 1
  
  chrome:
    enabled: true
    settings:
      ChromeCleanupEnabled: 1
  
  firefox:
    enabled: true
    settings:
      DisablePocket: 1
  
  brave:
    enabled: false  # Skip Brave
```

## Complete Example

See [custom-example.yaml](../../config/custom-example.yaml) for a comprehensive example with:

- Multiple custom profiles
- Profile inheritance
- Browser-specific overrides
- Keep-awake exceptions
- Extension management
- Download restrictions

## Command-Line Usage

### Basic Usage

```bash
# Apply default profile from custom config
optimize-browsers apply --config my-config.yaml

# Use specific custom profile
optimize-browsers apply --profile developer --config my-config.yaml

# Dry run to preview changes
optimize-browsers apply --config my-config.yaml --dry-run

# Apply with verbose output
optimize-browsers apply --config my-config.yaml --verbose
```

### Combining Options

```bash
# Custom config + command-line keep-awake URLs
optimize-browsers apply --config my-config.yaml \
  --keep-awake "localhost:3000" \
  --keep-awake "localhost:8080"

# Custom config + specific browsers
optimize-browsers apply --config my-config.yaml \
  --browser edge \
  --browser chrome

# Full example
optimize-browsers apply \
  --profile developer \
  --config my-config.yaml \
  --keep-awake "localhost:*" \
  --browser edge \
  --dry-run \
  --verbose
```

## Configuration Locations

Optimize-Browsers searches for configuration files in this order:

1. Explicit file via `--config` flag (highest priority)
2. Project config: `./config/default.yaml`
3. User config: `~/.config/optimize-browsers/default.yaml`
4. System config: `/etc/opt/optimize-browsers/default.yaml` (Linux/macOS)

Settings are merged with later sources overriding earlier ones.

## Validation

The tool validates your configuration file on load:

```bash
# Test your configuration
optimize-browsers apply --config my-config.yaml --dry-run
```

Common validation errors:

- Invalid profile inheritance (base profile not found)
- Unknown browser names
- Invalid setting values
- Malformed YAML syntax

## Best Practices

1. **Start with inheritance**: Extend built-in profiles rather than defining everything from scratch
2. **Use descriptive names**: Name custom profiles clearly (e.g., `work_optimized`, `gaming_ultra`)
3. **Test with dry-run**: Always preview changes with `--dry-run` first
4. **Document overrides**: Add comments explaining why you override specific settings
5. **Keep it simple**: Only override settings you need to change
6. **Version control**: Keep your custom configs in version control (git)

## Troubleshooting

### Config file not found

```bash
Error: Configuration file not found: my-config.yaml
```

**Solution**: Use an absolute path or ensure the file exists in the current directory.

### Profile inheritance error

```yaml
Error: Base profile 'unknown_profile' not found
```

**Solution**: Use a valid built-in profile name: `highest_performance`, `balanced`, `resource_min`, `enterprise`, or `privacy`.

### Invalid setting name

```bash
Warning: Unknown setting 'InvalidSetting' for chromium browsers
```

**Solution**: Check the [Browser Optimizations Guide](BROWSER_OPTIMIZATIONS.md) for valid setting names.

### YAML syntax error

```bash
Error: YAML parsing failed
```

**Solution**: Validate your YAML syntax using an online YAML validator or `yamllint`.

## Related Documentation

- [Browser Optimizations](BROWSER_OPTIMIZATIONS.md) - Complete list of available settings
- [Configuration](CONFIGURATION.md) - Main configuration guide
- [Quick Start](QUICK_START.md) - Getting started guide
- [Roadmap](ROADMAP.md) - Future features

## Examples

### Example 1: Gaming Profile

```yaml
profiles:
  gaming_ultra:
    extends: highest_performance
    description: "Maximum performance for gaming"
    
    overrides:
      chromium:
        HardwareAccelerationModeEnabled: 1
        AutoDiscardSleepingTabsEnabled: 0  # Never discard
        NetworkPredictionOptions: 0  # Always predict
    
    exceptions:
      all:
        keep_awake:
          - "*.twitch.tv"
          - "*.youtube.com"
          - "discord.com"
```

### Example 2: Work Profile

```yaml
profiles:
  work_secure:
    extends: enterprise
    description: "Secure settings for work"
    
    overrides:
      chromium:
        # Security settings
        SSLErrorOverrideAllowed: 0
        AllowCrossOriginAuthPrompt: 0
    
    exceptions:
      all:
        keep_awake:
          - "*.company.com"
          - "teams.microsoft.com"
          - "outlook.office.com"
```

### Example 3: Privacy-Focused

```yaml
profiles:
  privacy_max:
    extends: privacy
    description: "Maximum privacy protection"
    
    overrides:
      chromium:
        # Privacy enhancements
        WebRtcIPHandlingPolicy: "default_public_interface_only"
        EnableOnlineRevocationChecks: 1
        DNSInterceptionChecksEnabled: 1
      
      firefox:
        EnableTrackingProtection_Value: 2  # Strict
        DisableTelemetry: 1
```

---

*For more information, see the [main documentation](../README.md).*
