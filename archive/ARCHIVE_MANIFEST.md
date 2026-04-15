# Archive Manifest

This directory contains archived files from previous versions and implementations of the Optimize-Browsers project.

## Archive Date: January 2026

### Reason for Archiving
The project has been refactored from a Windows-only PowerShell implementation to a cross-platform Python solution with:
- Full Windows, Linux, and macOS support
- Dual-level policy deployment (Admin and User)
- Enhanced CLI with Rich terminal output
- Comprehensive unit test coverage
- Type-safe configuration models

---

## Archived Files

### PowerShell Legacy Files (`legacy/`)

#### Source Files (`legacy/src/`)
| File | Description |
|------|-------------|
| `browser_optimizer.ps1` | Original browser optimization logic |
| `browser_detection.ps1` | Windows browser detection via Registry |
| `config_manager.ps1` | Configuration file handling |
| `logging_framework.ps1` | PowerShell logging utilities |
| `main_cli.ps1` | Original CLI implementation |
| `registry_utils.ps1` | Windows Registry helper functions |
| `signal_handler.ps1` | CTRL+C and signal handling |

#### Scripts (`legacy/scripts/`)
| File | Description |
|------|-------------|
| `install.ps1` | PowerShell installation script |
| `optimize-browsers-wrapper.ps1` | CLI wrapper for PowerShell |
| `verify_project.ps1` | Project structure verification |

#### Tests (`legacy/tests/`)
| File | Description |
|------|-------------|
| `test_core.ps1` | Core functionality tests |
| `test_runner.ps1` | Test execution framework |

#### Root Files (`legacy/`)
| File | Description |
|------|-------------|
| `Optimize.ps1` | Original main optimization script |
| `basic_usage.ps1` | Example usage script |

---

## Current Implementation

The active Python implementation is located in:
```
src/optimize_browsers/
├── __init__.py          # Package exports (v2.2.0)
├── __main__.py          # Module entry point with auto-install
├── cli.py               # Click CLI with Rich output
├── config/              # Pydantic models
├── core/                # Business logic
│   ├── optimizer.py     # Main optimization engine
│   └── profiles.py      # BKM profiles with PolicyScope
└── platforms/           # Platform adapters
    ├── base.py          # Abstract interface with PolicyLevel
    ├── factory.py       # Platform detection
    ├── windows.py       # Windows Registry (HKLM/HKCU)
    ├── linux.py         # Linux JSON policies
    └── macos.py         # macOS plist/JSON
```

---

## Migration Notes

### Key Differences

| Feature | PowerShell (Legacy) | Python (Current) |
|---------|---------------------|------------------|
| Platform | Windows only | Windows, Linux, macOS |
| Policy Level | Admin only | Admin + User fallback |
| Output | Basic text | Rich tables/panels |
| Configuration | Registry only | Registry + JSON + plist |
| Testing | Manual | pytest with coverage |
| Packaging | Script files | pip-installable package |

### Breaking Changes
1. Command syntax changed from PowerShell to Click-style
2. Configuration profiles reorganized with PolicyScope
3. Output format changed to Rich tables

---

## Restoration

If you need to restore the PowerShell implementation:

```powershell
# Copy legacy files back
Copy-Item -Path archive\legacy\*.ps1 -Destination . -Recurse
Copy-Item -Path archive\legacy\src\* -Destination src\ -Recurse

# Run the original script
.\Optimize.ps1 -Profile HighestPerformance
```

---

*Archived: January 2026*
*Python Version: 2.2.0*
