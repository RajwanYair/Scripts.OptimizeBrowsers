# Troubleshooting Guide

This guide helps resolve common issues with Optimize-Browsers.

## Common Issues

### "Please run this script as Administrator"

**Problem**: The apply and reset commands require administrator privileges.

**Solution**:
1. Right-click PowerShell
2. Select "Run as Administrator"
3. Navigate to the project folder
4. Run the command again

```powershell
# In elevated PowerShell
cd "C:\path\to\optimize-browsers"
.\optimize-browsers.ps1 apply -Profile HighestPerformance
```

### Policies Not Showing in Browser

**Problem**: After applying settings, `edge://policy` or `chrome://policy` shows no policies.

**Solutions**:

1. **Restart the browser completely**
   - Close all browser windows
   - Check Task Manager for remaining browser processes
   - Kill any remaining processes
   - Reopen the browser

2. **Check if policies were applied**
   ```powershell
   .\optimize-browsers.ps1 status
   ```

3. **Verify registry directly**
   ```powershell
   # Check Edge policies
   Get-ItemProperty -Path "HKLM:\SOFTWARE\Policies\Microsoft\Edge" -ErrorAction SilentlyContinue
   
   # Check Chrome policies
   Get-ItemProperty -Path "HKLM:\SOFTWARE\Policies\Google\Chrome" -ErrorAction SilentlyContinue
   ```

### Intune/GPO Overrides Local Policies

**Problem**: Your organization's Intune or Group Policy settings override local registry policies.

**Explanation**: Enterprise management takes precedence:
- Intune MDM policies
- Active Directory Group Policies
- Local Group Policies
- Registry policies (this tool)

**Solution**: Contact your IT administrator to apply browser optimization policies through your organization's management platform.

**Detection**: In the browser's policy page, managed policies show "Source: Platform" or "Source: Cloud".

### Browser Not Detected

**Problem**: The tool reports "No supported browsers detected."

**Solutions**:

1. **Verify browser installation**
   ```powershell
   # Check Edge
   Test-Path "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\msedge.exe"
   
   # Check Chrome
   Test-Path "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe"
   ```

2. **Browser installed for current user only**
   
   If the browser was installed per-user (not system-wide), the detection may fail. Reinstall the browser system-wide.

3. **Check browser paths**
   ```powershell
   # Default Edge path
   Test-Path "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe"
   
   # Default Chrome path
   Test-Path "$env:ProgramFiles\Google\Chrome\Application\chrome.exe"
   ```

### Changes Not Persisting After Reboot

**Problem**: Settings reset after computer restart.

**Possible Causes**:

1. **Group Policy refresh**: GPO may be resetting the values
2. **Intune sync**: MDM policies being reapplied
3. **Registry protection software**: Some security tools protect registry

**Solution**: Check Event Viewer for Group Policy events:
1. Open Event Viewer
2. Go to Windows Logs > Application
3. Filter by source "Group Policy"

### Script Errors

#### "Could not find module"

**Problem**: Module import errors when running the script.

**Solution**: Ensure all files are present:
```powershell
# Verify project structure
Get-ChildItem -Recurse .\src\
```

The required files are:
- `src/core/browser_optimizer.ps1`
- `src/core/logging_framework.ps1`
- `src/core/signal_handler.ps1`
- `src/utils/browser_detection.ps1`
- `src/utils/config_manager.ps1`
- `src/utils/registry_utils.ps1`
- `src/cli/main_cli.ps1`

#### "Execution Policy" Error

**Problem**: PowerShell execution policy blocks the script.

**Solution**:
```powershell
# Check current policy
Get-ExecutionPolicy

# Set to allow local scripts (requires admin)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope LocalMachine

# Or for current session only
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
```

### Configuration File Not Loading

**Problem**: Custom YAML configuration not being applied.

**Solutions**:

1. **Check file path**
   ```powershell
   Test-Path ".\config\default.yaml"
   ```

2. **Verify YAML syntax**
   - No tabs (use spaces)
   - Proper indentation
   - Correct value types

3. **Use verbose mode**
   ```powershell
   .\optimize-browsers.ps1 apply -Verbose
   ```

### Rollback Changes

If you need to undo all changes:

1. **Use reset command**
   ```powershell
   .\optimize-browsers.ps1 reset
   ```

2. **Manual registry cleanup**
   ```powershell
   # Remove Edge policies
   Remove-Item -Path "HKLM:\SOFTWARE\Policies\Microsoft\Edge" -Recurse -Force
   
   # Remove Chrome policies
   Remove-Item -Path "HKLM:\SOFTWARE\Policies\Google\Chrome" -Recurse -Force
   ```

3. **Restore from backup** (if backup was enabled)
   ```powershell
   reg import ".\backups\edge-backup-YYYYMMDD.reg"
   reg import ".\backups\chrome-backup-YYYYMMDD.reg"
   ```

## Diagnostic Commands

### Check Browser Detection

```powershell
.\optimize-browsers.ps1 status
```

### Verbose Logging

```powershell
.\optimize-browsers.ps1 apply -Profile Balanced -Verbose
```

### Dry Run

```powershell
.\optimize-browsers.ps1 apply -Profile HighestPerformance -DryRun
```

### Check Registry Permissions

```powershell
# Test registry access
try {
    New-Item -Path "HKLM:\SOFTWARE\Policies\TestKey" -Force | Out-Null
    Remove-Item -Path "HKLM:\SOFTWARE\Policies\TestKey" -Force
    Write-Host "Registry access: OK" -ForegroundColor Green
} catch {
    Write-Host "Registry access: DENIED" -ForegroundColor Red
}
```

## Getting Help

1. **Check documentation**
   - [Quick Start Guide](QUICK_START.md)
   - [Configuration Guide](CONFIGURATION.md)

2. **Use built-in help**
   ```powershell
   .\optimize-browsers.ps1 help
   ```

3. **Enable verbose output**
   ```powershell
   .\optimize-browsers.ps1 apply -Verbose
   ```

4. **Check logs** (if file logging is enabled)

## Reporting Issues

When reporting issues, please include:

1. PowerShell version: `$PSVersionTable.PSVersion`
2. Windows version: `[Environment]::OSVersion`
3. Browser versions: `.\optimize-browsers.ps1 status`
4. Error message (full text)
5. Command used
6. Configuration file (if custom)
