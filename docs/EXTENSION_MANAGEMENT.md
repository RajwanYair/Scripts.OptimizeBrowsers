# Extension Management Guide

## Overview

The Extension Management feature allows you to control browser extensions using enterprise policies. This is critical for:

- **Security**: Block malicious or untrusted extensions
- **Compliance**: Enforce approved extension lists
- **Productivity**: Force-install essential tools
- **Control**: Prevent users from installing arbitrary extensions

## Supported Browsers

- **Full Support**: Microsoft Edge, Google Chrome, Brave, Opera, Vivaldi, Arc, Chromium
- **Firefox Support**: Mozilla Firefox, Waterfox (with some limitations)

## Quick Start

### Using the Extension Security Profile

The simplest way to get started is using the built-in `extension_security` profile:

```bash
# Apply extension security profile (allowlist mode)
optimize-browsers apply --profile extension_security

# Preview what would change
optimize-browsers apply --profile extension_security --dry-run
```

This profile:

- Allows only security/productivity extensions (uBlock Origin, HTTPS Everywhere, password managers)
- Blocks all other extensions
- Maintains balanced performance settings

### Custom Extension Management

Use CLI flags for custom extension control:

```bash
# Force-install specific extensions
optimize-browsers apply --profile balanced \
  --force-install cjpalhdlnbpafiamejdnhcphjbkeiagm  # uBlock Origin

# Block specific extensions
optimize-browsers apply --profile highest_performance \
  --block-extensions badextension123

# Allow only specific extensions (implicit blocklist)
optimize-browsers apply --profile balanced \
  --allow-extensions ext1 ext2 ext3

# Block ALL extensions
optimize-browsers apply --profile resource_min \
  --block-all-extensions
```

## Extension ID Reference

### Finding Extension IDs

**Chrome Web Store / Edge Add-ons**:

1. Visit the extension page
2. Check the URL: `https://chrome.google.com/webstore/detail/[extension-name]/[ID]`
3. The ID is the 32-character string at the end

**Firefox Add-ons**:

1. Visit `about:support` in Firefox
2. Scroll to "Extensions"
3. The ID is shown (usually email-style: `name@publisher`)

### Common Extension IDs

The tool includes built-in IDs for popular extensions:

**Security & Privacy**:

- uBlock Origin: `cjpalhdlnbpafiamejdnhcphjbkeiagm`
- Privacy Badger: `pkehgijcmpdhfbdbbnkijodmdjhbjlgp`
- HTTPS Everywhere: `gcbommkclmclpchllfjekcdonpmejbdp`
- Decentraleyes: `ldpochfccmkkmhdbclfhpagapcfdljkj`

**Productivity**:

- LastPass: `hdokiejnpimakedhajhdlcegeplioahd`
- 1Password: `aeblfdkhhhdcdjpifhhbdiojplfjncoa`
- Grammarly: `kbfnbcaeplbcioakkpcpgfkobkghlhen`
- Todoist: `jldhpllghnbhlbpcmnajkpdmadaolakh`

**Development**:

- React DevTools: `fmkadmapgofadopljbjfkapdkoienihi`
- Vue DevTools: `nhdogjmejiglipccpnnnanhbledajbpd`
- JSONView: `chklaanhfefbnpoihckbnefhakgolnmc`

**Microsoft**:

- Office: `ndjpnladcallmjemlbaebfadecfhkepb`
- Teams: `eljapbgkmlngdpckoiiibecpemleclhh`
- OneNote: `gofbkogkejcjokkjlldpgmdijidmjkmn`

## Custom Configuration Files

For complex extension management, use YAML configuration files:

```yaml
# extension-policy.yaml
profiles:
  secure_development:
    extends: balanced
    browsers:
      chrome:
        # Force-install security extensions
        ExtensionInstallForcelist:
          - "cjpalhdlnbpafiamejdnhcphjbkeiagm;https://clients2.google.com/service/update2/crx"
        
        # Block specific extensions
        ExtensionInstallBlocklist:
          - "badextension123"
          - "maliciousext456"
        
        # Allow list (blocks all others)
        ExtensionInstallAllowlist:
          - "cjpalhdlnbpafiamejdnhcphjbkeiagm"  # uBlock Origin
          - "hdokiejnpimakedhajhdlcegeplioahd"  # LastPass
          - "fmkadmapgofadopljbjfkapdkoienihi"  # React DevTools
      
      firefox:
        ExtensionSettings:
          "uBlock0@raymondhill.net":
            installation_mode: "force_installed"
            install_url: "https://addons.mozilla.org/firefox/downloads/latest/ublock-origin/latest.xpi"
```

Apply custom configuration:

```bash
optimize-browsers apply --config extension-policy.yaml --profile secure_development
```

## Enterprise Scenarios

### Scenario 1: Locked-Down Corporate Environment

Block all extensions except approved security tools:

```bash
optimize-browsers apply --profile enterprise \
  --allow-extensions \
    cjpalhdlnbpafiamejdnhcphjbkeiagm \  # uBlock Origin
    gcbommkclmclpchllfjekcdonpmejbdp \  # HTTPS Everywhere
    hdokiejnpimakedhajhdlcegeplioahd     # LastPass
```

### Scenario 2: Developer Workstation

Force-install dev tools, block everything else:

```bash
optimize-browsers apply --profile balanced \
  --force-install \
    fmkadmapgofadopljbjfkapdkoienihi \  # React DevTools
    nhdogjmejiglipccpnnnanhbledajbpd \  # Vue DevTools
    chklaanhfefbnpoihckbnefhakgolnmc     # JSONView
```

### Scenario 3: Public Kiosk

Block all extensions for security:

```bash
optimize-browsers apply --profile resource_min \
  --block-all-extensions
```

## Policy Details

### Chromium-based Browsers

**ExtensionInstallForcelist**: Force-installs extensions from Chrome Web Store

- Format: `extension_id;update_url`
- Update URL: `https://clients2.google.com/service/update2/crx`
- Scope: Admin + User

**ExtensionInstallBlocklist**: Blocks specific extensions

- Format: Array of extension IDs
- Use `["*"]` to block all extensions
- Scope: Admin + User

**ExtensionInstallAllowlist**: Allows only listed extensions (implicit blocklist)

- Format: Array of extension IDs
- All unlisted extensions are blocked
- Scope: Admin + User

**ExtensionSettings**: Fine-grained control over extensions

- JSON dictionary with per-extension settings
- Controls installation mode, permissions, update URLs
- Scope: Admin + User

### Firefox/Gecko Browsers

**ExtensionSettings**: Primary policy for Firefox extension control

- JSON dictionary mapping extension IDs to settings
- Installation modes: `allowed`, `blocked`, `force_installed`, `normal_installed`
- Requires full `.xpi` URLs for force-install
- Scope: Admin + User

**DisableSystemAddonUpdate**: Disables system add-on updates

- Used with block-all-extensions mode
- Scope: Admin + User

## Platform-Specific Notes

### Windows

- Admin policies: `HKLM:\SOFTWARE\Policies\[Vendor]\[Browser]`
- User policies: `HKCU:\SOFTWARE\Policies\[Vendor]\[Browser]`
- Requires admin for force-install on some browsers

### Linux

- Admin policies: `/etc/opt/[browser]/policies/managed/`
- User policies: `~/.config/[browser]/policies/managed/`
- JSON format for policy files

### macOS

- Admin policies: `/Library/[Vendor]/[Browser]/policies/`
- User policies: `~/Library/Preferences/[bundle_id].plist`
- Plist or JSON format depending on browser

## Troubleshooting

### Extensions Still Installing

**Cause**: User-level policies may be overridden by admin policies
**Solution**: Run as administrator for system-wide enforcement

```bash
# Windows (PowerShell as Admin)
sudo optimize-browsers apply --profile extension_security

# Linux/macOS
sudo optimize-browsers apply --profile extension_security
```

### Force-Install Not Working

**Cause**: Invalid extension ID or update URL
**Solution**: Verify the extension ID from Chrome Web Store

1. Visit extension page
2. Check URL for correct ID
3. Ensure it's available on Chrome Web Store

### Firefox Extensions Not Managed

**Cause**: Firefox uses different extension IDs than Chrome
**Solution**: Find Firefox-specific extension IDs

1. Open `about:support` in Firefox
2. Check "Extensions" section for IDs
3. Use email-style IDs (e.g., `name@publisher`)

### Dry-Run Shows No Changes

**Cause**: Extensions already configured or profile not loading
**Solution**: Check current status first

```bash
optimize-browsers status
```

## Security Best Practices

1. **Use Allowlists**: Default-deny is more secure than blocklist
2. **Regular Audits**: Review approved extensions periodically
3. **Admin Enforcement**: Deploy policies at admin level
4. **Test First**: Always use `--dry-run` before applying
5. **Document Decisions**: Keep record of allowed/blocked extensions

## API Usage (Python)

For programmatic extension management:

```python
from optimize_browsers.config.models import BrowserName
from optimize_browsers.core import extensions

# Get extension policies
policies = extensions.get_extension_policies(
    browser=BrowserName.CHROME,
    force_install=["ext1", "ext2"],
    blocked=["bad_ext"],
    allowed=["good1", "good2"],
)

# Use helper functions
allowlist_policy = extensions.create_extension_allowlist_policy(
    browser=BrowserName.EDGE,
    allowed_extensions=["ext1", "ext2"],
)

blocklist_policy = extensions.create_extension_blocklist_policy(
    browser=BrowserName.FIREFOX,
    blocked_extensions=["bad_ext"],
)

# Access common extension IDs
ublock_id = extensions.COMMON_EXTENSIONS["ublock_origin"]
```

## Related Documentation

- [Configuration Guide](CONFIGURATION.md) - Custom configuration files
- [Browser Optimizations](BROWSER_OPTIMIZATIONS.md) - Other optimization settings
- [Cross-Platform Guide](CROSS_PLATFORM_GUIDE.md) - Platform-specific details

## Support

For issues or questions:

1. Check [Troubleshooting Guide](TROUBLESHOOTING.md)
2. Review browser vendor documentation
3. Open a GitHub issue with details
