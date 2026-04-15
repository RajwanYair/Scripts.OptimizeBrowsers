# Optimize-Browsers - GitHub Copilot Instructions

## Project Overview

Cross-platform browser performance optimization tool supporting Windows, Linux, and macOS.
Applies vendor-recommended Best Known Methods (BKM) for browser performance optimization.

## Technical Stack

- **Language**: Python 3.9+ (no virtual environment - direct system install)
- **CLI Framework**: Click 8.1+ with Rich 13.0+ for beautiful terminal output
- **Configuration**: Pydantic 2.0+ models, YAML config files
- **Packaging**: Modern PEP 517/518 with hatchling build backend
- **Testing**: pytest with coverage, GitHub Actions CI/CD

## Key Architecture Patterns

### Platform Adapters
- Abstract `PlatformAdapter` base class in `platforms/base.py`
- Concrete implementations: `WindowsAdapter`, `LinuxAdapter`, `MacOSAdapter`
- Factory pattern via `get_platform_adapter()` for auto-detection

### Privilege Levels
- **Admin Level**: Full system-wide policies (HKLM registry, /etc/opt paths)
- **User Level**: User-specific settings (HKCU registry, ~/.config paths)
- Auto-detection of current privilege level with graceful degradation

### Settings Organization
- Policies split by level: `admin_policies` and `user_policies`
- User-level settings apply when admin not available
- Clear indication when admin would provide additional benefits

## Coding Standards

### Python Best Practices
```python
# Use type hints everywhere
def apply_policy(
    self,
    browser: BrowserName,
    key: str,
    value: Any,
    dry_run: bool = False,
) -> PolicyChange:
    ...

# Use dataclasses for data structures
@dataclass
class PolicyChange:
    browser: BrowserName
    key: str
    value: Any
    applied: bool = False
    previous_value: Any = None
    reason_skipped: str | None = None

# Use Enum for constants
class PolicyLevel(str, Enum):
    ADMIN = "admin"
    USER = "user"
```

### File Organization
```
src/optimize_browsers/
├── __init__.py          # Package exports
├── __main__.py          # Module entry point
├── cli.py               # Click CLI commands
├── config/              # Configuration models
├── core/                # Business logic
│   ├── optimizer.py     # Main optimization engine
│   └── profiles.py      # BKM profiles
├── platforms/           # Platform adapters
│   ├── base.py          # Abstract interface
│   ├── factory.py       # Platform detection
│   ├── windows.py       # Windows Registry
│   ├── linux.py         # Linux JSON policies
│   └── macos.py         # macOS plist/JSON
└── utils/               # Utilities
```

## Browser Policy Locations

### Windows (Registry)
- **Admin**: `HKLM:\SOFTWARE\Policies\{Vendor}\{Browser}`
- **User**: `HKCU:\SOFTWARE\Policies\{Vendor}\{Browser}`

### Linux (JSON files)
- **Admin**: `/etc/opt/{browser}/policies/managed/`
- **User**: `~/.config/{browser}/policies/managed/`

### macOS (Plist/JSON)
- **Admin**: `/Library/{Vendor}/{Browser}/policies/`
- **User**: `~/Library/Preferences/{bundle_id}.plist`

## Supported Browsers

### Chromium-based
- Microsoft Edge, Google Chrome, Brave, Opera, Opera GX
- Vivaldi, Arc, Chromium

### Gecko-based
- Mozilla Firefox, Waterfox

## Key Profile Settings

### highest_performance
- Hardware acceleration enabled
- Network prediction enabled
- Tab sleeping with short timeouts
- Startup boost (Edge)
- High efficiency mode (Chrome)

### resource_min
- Hardware acceleration disabled
- Background mode disabled
- Aggressive tab sleeping
- Maximum efficiency mode

## CLI Commands

```bash
# Apply optimizations (auto-detects privilege level)
optimize-browsers apply --profile highest_performance

# Show current status
optimize-browsers status

# Reset all policies
optimize-browsers reset --yes

# List detected browsers
optimize-browsers list-browsers

# Show system info
optimize-browsers info
```

## Testing Guidelines

- Use pytest fixtures for platform mocking
- Test both admin and user-level paths
- Mock registry/file operations
- Test cross-platform path handling

## Common Development Tasks

### Adding a New Browser
1. Add to `BrowserName` enum in `config/models.py`
2. Add registry/policy paths in platform adapters
3. Add settings in `core/profiles.py`
4. Update tests

### Adding a New Setting
1. Add to appropriate profile function in `profiles.py`
2. Use correct `PolicyType` (DWORD, STRING, BOOL, etc.)
3. Document in profile description

### Adding a New Profile
1. Create profile function in `profiles.py`
2. Add to `ProfileName` enum
3. Add to `PROFILES` dictionary
4. Update CLI choices

## Error Handling

- Use structured `PolicyChange` results with error details
- Report skipped settings with reasons
- Graceful degradation to user-level when admin unavailable
- Clear messaging about what was and wasn't applied
