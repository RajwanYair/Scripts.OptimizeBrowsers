"""
Entry point for running optimize-browsers as a module.

Usage:
    python -m optimize_browsers [command] [options]

This module handles dependency checking and auto-installation
before launching the CLI.
"""

from __future__ import annotations

import subprocess
import sys
from typing import NoReturn

# Required packages with fallback alternatives
REQUIRED_PACKAGES = [
    # (package_name, import_name, fallback_package, min_version)
    ("click", "click", None, "8.0"),
    ("rich", "rich", None, "13.0"),
    ("pydantic", "pydantic", None, "2.0"),
]


def check_and_install_dependencies() -> bool:
    """
    Check for required dependencies and attempt to install if missing.

    Returns:
        True if all dependencies are available, False otherwise
    """
    missing = []

    for package_name, import_name, fallback, min_version in REQUIRED_PACKAGES:
        try:
            module = __import__(import_name)
            # Check version using importlib.metadata (modern approach)
            try:
                from importlib.metadata import version as get_version

                version = get_version(package_name)
            except Exception:
                version = getattr(module, "__version__", "0.0.0")
            major_version = int(version.split(".")[0])
            required_major = int(min_version.split(".")[0])
            if major_version < required_major:
                missing.append((package_name, min_version, fallback))
        except ImportError:
            missing.append((package_name, min_version, fallback))

    if not missing:
        return True

    # Attempt to install missing packages
    print("Installing missing dependencies...")

    for package_name, min_version, fallback in missing:
        package_spec = f"{package_name}>={min_version}"
        success = _try_install_package(package_spec)

        if not success and fallback:
            print(f"  Trying fallback: {fallback}")
            success = _try_install_package(fallback)

        if not success:
            print(f"  ✗ Failed to install {package_name}")
            return False

        print(f"  ✓ Installed {package_name}")

    return True


def _try_install_package(package_spec: str) -> bool:
    """
    Try to install a package using pip.

    Args:
        package_spec: Package specification (e.g., "click>=8.0")

    Returns:
        True if installation succeeded, False otherwise
    """
    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "--quiet", package_spec],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return True
    except subprocess.CalledProcessError:
        return False
    except FileNotFoundError:
        # pip not available
        return False


def main_with_fallback() -> NoReturn:
    """
    Main entry point with dependency checking and graceful fallback.
    """
    # Check dependencies first
    if not check_and_install_dependencies():
        print("\n" + "=" * 60)
        print("ERROR: Could not install required dependencies.")
        print("=" * 60)
        print("\nPlease install manually:")
        print("  pip install click>=8.0 rich>=13.0 pydantic>=2.0")
        print("\nOr install the package with all dependencies:")
        print("  pip install optimize-browsers")
        print("=" * 60)
        sys.exit(1)

    # Now import and run the CLI
    try:
        from optimize_browsers.cli import main

        main()
    except ImportError as e:
        # Fallback: minimal CLI without rich/click
        print(f"Import error: {e}")
        print("Running in minimal mode...")
        _run_minimal_cli()


def _run_minimal_cli() -> NoReturn:
    """
    Minimal CLI fallback when dependencies are not available.
    Uses only standard library.
    """
    import argparse

    parser = argparse.ArgumentParser(
        prog="optimize-browsers",
        description="Cross-platform browser performance optimization tool",
    )
    parser.add_argument(
        "--version",
        "-v",
        action="store_true",
        help="Show version information",
    )
    parser.add_argument(
        "command",
        nargs="?",
        choices=["info", "status", "list-browsers"],
        help="Command to run",
    )

    args = parser.parse_args()

    if args.version:
        from optimize_browsers import __version__

        print(f"optimize-browsers v{__version__}")
        sys.exit(0)

    if args.command == "info":
        from optimize_browsers import __version__
        from optimize_browsers.platforms import get_platform_adapter

        adapter = get_platform_adapter()
        print(f"Version: {__version__}")
        print(f"Platform: {adapter.platform_name}")
        print(f"Admin: {'Yes' if adapter.is_admin() else 'No'}")
        print(f"Browsers: {len(adapter.detect_browsers())}")
        sys.exit(0)

    if args.command == "status":
        from optimize_browsers.platforms import get_platform_adapter

        adapter = get_platform_adapter()
        browsers = adapter.detect_browsers()
        print(f"Detected {len(browsers)} browser(s):")
        for browser in browsers:
            print(f"  - {browser.display_name} ({browser.version or 'unknown'})")
        sys.exit(0)

    if args.command == "list-browsers":
        from optimize_browsers.platforms import get_platform_adapter

        adapter = get_platform_adapter()
        for browser in adapter.detect_browsers():
            print(f"{browser.name.value}: {browser.display_name}")
        sys.exit(0)

    parser.print_help()
    sys.exit(0)


if __name__ == "__main__":
    main_with_fallback()
