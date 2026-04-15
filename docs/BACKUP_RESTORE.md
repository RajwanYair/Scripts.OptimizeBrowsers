# Browser Policy Backup & Restore

Complete guide to backing up and restoring browser optimization policies.

## Overview

The backup and restore feature allows you to:

- **Create snapshots** of current browser policies
- **Restore** previous configurations
- **Experiment safely** knowing you can roll back
- **Transfer settings** between machines
- **Document** policy configurations

## Quick Start

### Create a Backup

```bash
# Backup all browsers
optimize-browsers backup

# Backup with custom name
optimize-browsers backup --name "before-experiment"

# Backup specific browsers
optimize-browsers backup --browser edge --browser chrome
```

### Restore from Backup

```bash
# Restore all browsers from backup
optimize-browsers restore backup_20260101_120000.json

# Preview what would be restored (dry-run)
optimize-browsers restore my-backup.json --dry-run

# Restore specific browsers only
optimize-browsers restore backup.json --browser edge
```

### List Available Backups

```bash
# List all backups
optimize-browsers list-backups

# Output as JSON
optimize-browsers list-backups --json
```

## Command Reference

### `backup`

Create a backup of current browser policies.

**Options:**

- `--name, -n TEXT`: Custom backup name (default: auto-generated timestamp)
- `--browser, -b BROWSER`: Specific browser(s) to backup (can be repeated)

**Examples:**

```bash
# Auto-generated name: backup_20260101_143022.json
optimize-browsers backup

# Custom name
optimize-browsers backup --name "production-baseline"

# Edge and Chrome only
optimize-browsers backup -b edge -b chrome --name "chromium-browsers"
```

**Backup Storage:**

- Location: `~/.optimize-browsers/backups/`
- Format: JSON
- Naming: `{name}.json` or `backup_{timestamp}.json`

### restore`

Restore browser policies from a backup file.

**Arguments:**

- `BACKUP_FILE`: Path to backup JSON file

**Options:**

- `--browser, -b BROWSER`: Specific browser(s) to restore (default: all in backup)
- `--dry-run`: Preview changes without applying

**Examples:**

```bash
# Restore everything
optimize-browsers restore backup_20260101_120000.json

# Preview restore (no changes)
optimize-browsers restore my-backup.json --dry-run

# Restore only Edge
optimize-browsers restore backup.json --browser edge

# Restore from specific path
optimize-browsers restore "C:\Backups\browser-config.json"
```

**Restore Behavior:**

- Applies each policy from backup
- Skips policies for browsers not detected
- Shows detailed summary of applied/skipped policies
- Respects current privilege level (admin/user)

### `list-backups`

List all available backups with metadata.

**Options:**

- `--json`: Output in JSON format

**Examples:**

```bash
# Human-readable table
optimize-browsers list-backups

# JSON for scripting
optimize-browsers list-backups --json | jq '.[] | .name'
```

**Output Includes:**

- Backup name
- Creation timestamp
- Browsers included
- Total policy count
- File size

## Backup File Format

Backups are stored as JSON files with the following structure:

```json
{
  "name": "my-backup",
  "created_at": "2026-01-01T12:00:00",
  "platform": "Windows",
  "privilege_level": "user",
  "browsers": [
    {
      "browser": "edge",
      "display_name": "Microsoft Edge",
      "version": "120.0.0.0",
      "policy_count": 15,
      "policies": {
        "HardwareAccelerationModeEnabled": {
          "value": 1,
          "level": "user"
        },
        "BackgroundModeEnabled": {
          "value": 0,
          "level": "user"
        }
      },
      "admin_policy_path": "HKLM:\\SOFTWARE\\Policies\\Microsoft\\Edge",
      "user_policy_path": "HKCU:\\SOFTWARE\\Policies\\Microsoft\\Edge"
    }
  ]
}
```

## Workflows

### Safe Experimentation

Before trying a new profile:

```bash
# 1. Create baseline backup
optimize-browsers backup --name "baseline-before-experiment"

# 2. Check current status
optimize-browsers status

# 3. Apply experimental profile
optimize-browsers apply --profile experimental

# 4. Test and evaluate...

# 5. If not satisfied, restore baseline
optimize-browsers restore baseline-before-experiment.json

# 6. Or keep and create new backup
optimize-browsers backup --name "experimental-keeper"
```

### Profile Comparison

Compare different profiles:

```bash
# Backup current state
optimize-browsers backup --name "current"

# Apply profile A
optimize-browsers apply --profile highest_performance
optimize-browsers backup --name "profile-A"

# Apply profile B
optimize-browsers apply --profile balanced
optimize-browsers backup --name "profile-B"

# Restore and compare
optimize-browsers restore profile-A.json
optimize-browsers status

optimize-browsers restore profile-B.json
optimize-browsers status
```

### Machine Migration

Transfer settings to another machine:

```bash
# On source machine
optimize-browsers backup --name "machine-A-config"

# Copy ~/.optimize-browsers/backups/machine-A-config.json to target machine

# On target machine
optimize-browsers restore machine-A-config.json --dry-run  # Preview
optimize-browsers restore machine-A-config.json            # Apply
```

### Regular Backup Routine

Automate regular backups:

**Windows (Task Scheduler):**

```powershell
$action = New-ScheduledTaskAction -Execute 'optimize-browsers' -Argument 'backup'
$trigger = New-ScheduledTaskTrigger -Daily -At 2am
Register-ScheduledTask -TaskName 'BrowserBackup' -Action $action -Trigger $trigger
```

**Linux/macOS (cron):**

```bash
# Add to crontab
0 2 * * * /usr/local/bin/optimize-browsers backup
```

### Before Major Updates

Backup before browser or system updates:

```bash
# Before Windows Update
optimize-browsers backup --name "pre-windows-update-$(date +%Y%m%d)"

# Before browser update
optimize-browsers backup --name "pre-edge-update" --browser edge
```

## Best Practices

### Naming Conventions

Use descriptive, timestamp-based names:

```bash
# Good examples
optimize-browsers backup --name "production-baseline-20260101"
optimize-browsers backup --name "testing-high-performance"
optimize-browsers backup --name "pre-major-update"

# Avoid
optimize-browsers backup --name "test"
optimize-browsers backup --name "backup1"
```

### Backup Frequency

Recommended backup schedule:

- **Before experiments**: Always backup
- **After successful tuning**: Create new baseline
- **Regular schedule**: Weekly or monthly
- **Before updates**: System or browser updates

### Storage Management

Backups are small (typically < 10 KB), but manage old backups:

```bash
# List backups sorted by date
optimize-browsers list-backups

# Manually delete old backups
rm ~/.optimize-browsers/backups/old-backup.json

# Keep 10 most recent (Linux/macOS)
cd ~/.optimize-browsers/backups
ls -t | tail -n +11 | xargs rm
```

### Version Control

For team environments, store backups in version control:

```bash
# Add backups to git
cp ~/.optimize-browsers/backups/team-baseline.json ./browser-configs/
git add browser-configs/team-baseline.json
git commit -m "Add team browser baseline configuration"
```

## Platform-Specific Notes

### Windows

- Backup path: `C:\Users\<user>\.optimize-browsers\backups\`
- Registry policies backed up from HKCU/HKLM
- Admin backups include system-wide policies
- User backups include user-specific policies only

### Linux

- Backup path: `~/.optimize-browsers/backups/`
- JSON policies backed up from `/etc/opt/` and `~/.config/`
- Root backups include system-wide policies
- User backups limited to user policies

### macOS

- Backup path: `~/.optimize-browsers/backups/`
- plist/JSON policies backed up from `/Library/` and `~/Library/`
- Admin (sudo) backups include system-wide policies
- User backups limited to user preferences

## Troubleshooting

### Backup Not Creating

**Issue**: `optimize-browsers backup` fails

**Solutions:**

1. Check write permissions:

   ```bash
   ls -ld ~/.optimize-browsers/backups/
   ```

2. Create directory manually:

   ```bash
   mkdir -p ~/.optimize-browsers/backups
   ```

3. Check disk space:

   ```bash
   df -h ~
   ```

### Restore Not Applying Policies

**Issue**: Restore completes but policies don't apply

**Causes:**

- Different privilege level (backup was admin, restore is user)
- Browser not installed on target machine
- Platform differences (Windows backup on Linux)

**Solutions:**

1. Check privilege level:

   ```bash
   optimize-browsers info
   ```

2. Run with appropriate privileges:

   ```bash
   # Windows (admin)
   sudo optimize-browsers restore backup.json
   
   # Linux/macOS
   sudo optimize-browsers restore backup.json
   ```

3. Check detected browsers:

   ```bash
   optimize-browsers list-browsers
   ```

### Backup File Not Found

**Issue**: `FileNotFoundError` when restoring

**Solution:**

```bash
# List available backups
optimize-browsers list-backups

# Use full path
optimize-browsers restore ~/.optimize-browsers/backups/my-backup.json
```

### Cross-Platform Compatibility

**Issue**: Windows backup doesn't work on Linux

**Explanation**: Backups are platform-specific due to different policy mechanisms:

- Windows: Registry (HKLM/HKCU)
- Linux: JSON files (/etc/opt, ~/.config)
- macOS: plist/JSON (Library)

**Workaround**: Reapply profiles on target platform instead of restoring:

```bash
# Instead of restore
optimize-browsers apply --profile balanced
```

## Integration with Other Features

### With Status Command

```bash
# Backup, then check
optimize-browsers backup --name "current"
optimize-browsers status
```

### With Apply Command

```bash
# Backup before applying
optimize-browsers backup --name "before-profile-change"
optimize-browsers apply --profile highest_performance
```

### With Memory Tracking

```bash
# Backup baseline, take memory snapshot, test
optimize-browsers backup --name "memory-baseline"
optimize-browsers memory --before
# ... use browsers ...
optimize-browsers memory --after
optimize-browsers memory --compare
```

### With Benchmark Mode

```bash
# Backup each configuration for benchmarking
optimize-browsers apply --profile highest_performance
optimize-browsers backup --name "benchmark-perf"
optimize-browsers benchmark --url https://example.com

optimize-browsers apply --profile resource_min
optimize-browsers backup --name "benchmark-min"
optimize-browsers benchmark --url https://example.com
```

## Security Considerations

### Sensitive Data

Backups may contain:

- Policy values (generally safe)
- Path information (local machine paths)
- No passwords or credentials

### File Permissions

Default backup permissions:

```bash
# Check permissions
ls -l ~/.optimize-browsers/backups/

# Should be user-readable only
chmod 600 ~/.optimize-browsers/backups/*.json
```

### Sharing Backups

Safe to share:

- Policy names and values
- Browser settings structure
- Profile configurations

Do not share:

- Machine-specific paths
- User-specific configurations
- Personalized settings

## FAQ

**Q: Can I restore a backup from a different machine?**

A: Yes, if the platforms match (Windows to Windows, etc.). Paths may differ, but policy values will transfer.

**Q: Do backups include browser data (bookmarks, history)?**

A: No. Backups only include browser *policies* (settings/configurations), not user data.

**Q: Can I edit backup files manually?**

A: Yes! Backup files are plain JSON. You can edit them with any text editor, but ensure valid JSON format.

**Q: What happens if I restore with different browser versions?**

A: Most policies are version-independent. New policies in the backup may be ignored by older browsers, and vice versa.

**Q: Can I automate backup before every profile application?**

A: Not built-in, but you can create a wrapper script:

```bash
#!/bin/bash
optimize-browsers backup --name "auto-$(date +%Y%m%d-%H%M%S)"
optimize-browsers apply "$@"
```

**Q: How do I find which backup to restore?**

A: Use `list-backups` to see metadata:

```bash
optimize-browsers list-backups
# Look for name, date, and browser list
```

**Q: Can I backup only specific policies?**

A: Not directly. Backups capture all current policies. You can edit the JSON file afterward to remove unwanted policies.

**Q: What if restore fails partway through?**

A: The restore command applies policies one at a time. Partial application is possible. Check the summary to see which policies applied/failed.

## See Also

- [Configuration Guide](CONFIGURATION.md) - Profile and policy details
- [Quick Start Guide](QUICK_START.md) - Getting started
- [Troubleshooting](TROUBLESHOOTING.md) - Common issues
- [CLI Reference](README.md#cli-commands) - All commands
