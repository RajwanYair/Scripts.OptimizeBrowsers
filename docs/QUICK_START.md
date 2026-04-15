# Quick Start Guide

Get up and running with Optimize-Browsers in under 5 minutes.

## Prerequisites

- **Windows 10 or 11**
- **PowerShell 5.1+** (comes with Windows)
- **Administrator privileges** (for applying browser policies)

## Step 1: Download

Clone or download the repository:

```powershell
git clone https://github.com/yourusername/optimize-browsers.git
cd optimize-browsers
```

Or download and extract the ZIP file.

## Step 2: Check Your Browsers

First, see what browsers are installed and their current status:

```powershell
.\optimize-browsers.ps1 status
```

This shows:
- Installed browsers (Edge, Chrome) and versions
- Currently applied policies
- Browser running status

## Step 3: Preview Changes (Dry Run)

Before applying any changes, preview what would happen:

```powershell
.\optimize-browsers.ps1 apply -Profile HighestPerformance -DryRun
```

This shows all registry changes that would be made without actually applying them.

## Step 4: Apply Optimization

Open PowerShell **as Administrator** and run:

```powershell
.\optimize-browsers.ps1 apply -Profile HighestPerformance
```

You'll see a summary of:
- Detected browsers
- Applied settings
- Verification instructions

## Step 5: Restart Browsers

Close and reopen Edge and/or Chrome for changes to take effect.

## Step 6: Verify

Open your browser and check the applied policies:

- **Edge**: Go to `edge://policy`
- **Chrome**: Go to `chrome://policy`

You should see the optimization policies listed.

## Common Use Cases

### For Power Users

Maximum performance, keep background processes running:

```powershell
.\optimize-browsers.ps1 apply -Profile HighestPerformance
```

### For Office Workers

Balance of performance with keep-awake for collaboration tools:

```powershell
.\optimize-browsers.ps1 apply -Profile Balanced `
    -KeepAwakeUrls "teams.microsoft.com","outlook.office.com"
```

### For Laptops / Battery Saving

Minimum resource usage:

```powershell
.\optimize-browsers.ps1 apply -Profile ResourceMin
```

### Check What's Applied

```powershell
.\optimize-browsers.ps1 status
```

### Remove All Policies

```powershell
.\optimize-browsers.ps1 reset
```

## Next Steps

- Read the [Configuration Guide](CONFIGURATION.md) for advanced options
- Check [Troubleshooting](TROUBLESHOOTING.md) if you encounter issues
- Explore example configurations in the `config/` folder

## Getting Help

```powershell
.\optimize-browsers.ps1 help
```

This displays all available commands and options.
