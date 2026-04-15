"""
Optimize-Browsers: Cross-platform browser performance optimization tool.

Supports dual-level policy deployment:
- Admin level: System-wide policies (HKLM, /etc/opt)
- User level: User-specific policies (HKCU, ~/.config)

Browsers:
- Chromium-based: Edge, Chrome, Brave, Opera, Vivaldi, Arc
- Gecko-based: Firefox, Waterfox

Platforms:
- Windows (Registry policies)
- Linux (JSON policies in /etc/opt/)
- macOS (plist/JSON policies)

Interfaces:
- CLI: Command-line interface with Rich output
- Desktop GUI: Tkinter-based graphical interface
- Web GUI: FastAPI-powered browser dashboard

Installation:
    pip install -e .  # Direct system installation, no venv required
"""

__version__ = "2.4.0"
__author__ = "Optimize-Browsers Team"

from optimize_browsers.core.optimizer import BrowserOptimizer
from optimize_browsers.core.profiles import Profile, ProfileName
from optimize_browsers.platforms import PolicyLevel, PolicyScope

__all__ = [
    "__version__",
    "BrowserOptimizer",
    "PolicyLevel",
    "PolicyScope",
    "Profile",
    "ProfileName",
]
