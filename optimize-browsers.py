#!/usr/bin/env python3
"""
Optimize-Browsers - Cross-Platform Browser Performance Optimization

Main entry point script for the Optimize-Browsers CLI tool.
Run this directly or use: python -m optimize_browsers

For full documentation, see README.md
"""

import os
import sys

# Add src directory to path for direct execution
script_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(script_dir, "src")
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

# Import and run the CLI
from optimize_browsers.__main__ import main_with_fallback

if __name__ == "__main__":
    main_with_fallback()
