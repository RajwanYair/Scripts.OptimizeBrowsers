"""
GUI module for Optimize-Browsers.

Provides both desktop (Tkinter) and web (FastAPI) interfaces
that share the same backend optimization engine.
"""

from optimize_browsers.gui.desktop import run_desktop_gui
from optimize_browsers.gui.web import run_web_gui

__all__ = ["run_desktop_gui", "run_web_gui"]
