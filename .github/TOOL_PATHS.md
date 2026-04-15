# Shell Integration & Tool Paths

This document helps configure your terminal to automatically find Python and other tools needed by Optimize-Browsers.

## Quick Fix: Python Not Found

If you see "Python was not found" error, use one of these solutions:

### Windows

**Option 1: Use Python Launcher (Recommended)**
```powershell
py -3 optimize-browsers.py apply --profile highest_performance
```

**Option 2: Add Python to PATH**
1. Find your Python installation:
   ```powershell
   # Common locations
   $env:LOCALAPPDATA\Programs\Python\Python3*\python.exe
   $env:LOCALAPPDATA\Python\bin\python3.exe
   C:\Python3*\python.exe
   ```

2. Add to your PowerShell profile (`$PROFILE`):
   ```powershell
   # Add Python to PATH
   $PythonPath = "$env:LOCALAPPDATA\Python\bin"
   if (Test-Path $PythonPath) {
       $env:PATH = "$PythonPath;$env:PATH"
   }
   ```

**Option 3: Use full path**
```powershell
& "C:\Users\<username>\AppData\Local\Python\bin\python3.exe" optimize-browsers.py apply
```

### Linux / macOS

Python 3 is usually available as `python3`:
```bash
python3 optimize-browsers.py apply --profile highest_performance
```

If not installed:
```bash
# Ubuntu/Debian
sudo apt install python3 python3-pip

# Fedora
sudo dnf install python3 python3-pip

# macOS (Homebrew)
brew install python3
```

---

## VS Code Integration

### Recommended Settings

Add to your `.vscode/settings.json`:
```json
{
    "python.defaultInterpreterPath": "${env:LOCALAPPDATA}\\Python\\bin\\python3.exe",
    "terminal.integrated.env.windows": {
        "PATH": "${env:LOCALAPPDATA}\\Python\\bin;${env:PATH}"
    },
    "terminal.integrated.defaultProfile.windows": "PowerShell",
    "terminal.integrated.profiles.windows": {
        "PowerShell": {
            "source": "PowerShell",
            "args": ["-NoLogo"]
        }
    }
}
```

### Tasks Configuration

The project includes `.vscode/tasks.json` for common operations.

---

## Verifying Installation

Run these commands to verify your setup:

```powershell
# Windows - Check Python
py -3 --version
# or
python --version

# Check pip packages
py -3 -m pip list | Select-String "click|rich|pydantic"

# Test the CLI
py -3 optimize-browsers.py --version
```

---

## Installing Dependencies

If dependencies are missing, the tool will try to auto-install them. Manual installation:

```powershell
# Windows
py -3 -m pip install click rich pydantic pyyaml

# Linux/macOS
python3 -m pip install click rich pydantic pyyaml
```

---

## Troubleshooting

### "python" opens Microsoft Store
Windows 10/11 may redirect `python` to Microsoft Store. Fix:
1. Open Settings → Apps → Advanced app settings → App execution aliases
2. Turn OFF "python.exe" and "python3.exe" aliases
3. Use `py -3` instead

### Permission Denied
Run as Administrator for system-wide policies:
```powershell
# PowerShell as Admin
Start-Process powershell -Verb RunAs -ArgumentList "-NoExit", "-Command", "cd '$PWD'; py -3 optimize-browsers.py apply"
```

### Module Not Found
Ensure src directory is in Python path:
```powershell
$env:PYTHONPATH = ".\src;$env:PYTHONPATH"
py -3 optimize-browsers.py apply
```
