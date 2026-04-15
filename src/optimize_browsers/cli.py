"""
CLI module for Optimize-Browsers.

Provides a modern command-line interface using Click and Rich for
beautiful, informative output with detailed change tracking.

Uses a pastel color theme for softer, eye-friendly output.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from optimize_browsers import __version__
from optimize_browsers.config.models import BrowserName
from optimize_browsers.core.optimizer import BrowserOptimizer, OptimizationSummary
from optimize_browsers.core.profiles import ProfileName, list_profiles
from optimize_browsers.platforms import PolicyLevel, PolicyScope
from optimize_browsers.platforms.factory import get_platform_name
from optimize_browsers.utils.theme import PASTEL_THEME, SOFT_SYMBOLS

# Use pastel theme for softer, eye-friendly colors
console = Console(theme=PASTEL_THEME)
error_console = Console(stderr=True, theme=PASTEL_THEME)


def print_header() -> None:
    """Print the application header."""
    console.print(
        Panel.fit(
            "[primary]Optimize-Browsers[/primary] - Cross-Platform Browser Optimization",
            subtitle=f"v{__version__} | {get_platform_name()}",
            border_style="muted",
        )
    )


def print_error(message: str) -> None:
    """Print an error message."""
    error_console.print(f"[error.bold]Error:[/error.bold] {message}")


def print_warning(message: str) -> None:
    """Print a warning message."""
    console.print(f"[warning.bold]![/warning.bold] {message}")


def print_success(message: str) -> None:
    """Print a success message."""
    console.print(f"[success.bold]{SOFT_SYMBOLS['check']}[/success.bold] {message}")


def print_info(message: str) -> None:
    """Print an info message."""
    console.print(f"[info.bold]{SOFT_SYMBOLS['info']}[/info.bold] {message}")


@click.group(invoke_without_command=True)
@click.option("-v", "--version", is_flag=True, help="Show version and exit")
@click.option("--verbose", is_flag=True, help="Enable verbose output")
@click.pass_context
def main(ctx: click.Context, version: bool, verbose: bool) -> None:
    """
    Cross-platform browser performance optimization tool.

    Optimize browsers on Windows, Linux, and macOS using vendor-recommended
    Best Known Methods (BKM) for performance.

    \b
    Supported browsers:
      Chromium: Edge, Chrome, Brave, Opera, Vivaldi, Arc
      Gecko: Firefox, Waterfox
    """
    ctx.ensure_object(dict)
    ctx.obj["verbose"] = verbose

    if version:
        console.print(f"optimize-browsers v{__version__}")
        console.print(f"Platform: {get_platform_name()}")
        ctx.exit(0)

    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


@main.command()
@click.option(
    "-p",
    "--profile",
    type=click.Choice(
        [
            "highest_performance",
            "balanced",
            "resource_min",
            "enterprise",
            "privacy",
            "extension_security",
        ]
    ),
    default="highest_performance",
    help="Optimization profile to apply",
)
@click.option(
    "-c",
    "--config",
    type=click.Path(exists=True, path_type=Path),
    help="Custom configuration file (YAML) with profile overrides",
)
@click.option(
    "--keep-awake",
    multiple=True,
    help="URLs to keep active (never sleep). Can be specified multiple times.",
)
@click.option(
    "--browser",
    multiple=True,
    help="Specific browser(s) to optimize. Can be specified multiple times.",
)
@click.option(
    "--force-install",
    multiple=True,
    help="Extension IDs to force-install. Can be specified multiple times.",
)
@click.option(
    "--block-extensions",
    multiple=True,
    help="Extension IDs to block. Can be specified multiple times.",
)
@click.option(
    "--allow-extensions",
    multiple=True,
    help="Extension IDs to allow (blocks all others). Can be specified multiple times.",
)
@click.option(
    "--block-all-extensions",
    is_flag=True,
    help="Block all extensions (overrides --allow-extensions).",
)
@click.option(
    "--dry-run",
    is_flag=True,
    help="Show what would change without applying",
)
@click.option(
    "--verbose",
    "-v",
    is_flag=True,
    help="Show detailed changes for each setting",
)
@click.pass_context
def apply(
    ctx: click.Context,
    profile: str,
    config: Path | None,
    keep_awake: tuple[str, ...],
    browser: tuple[str, ...],
    force_install: tuple[str, ...],
    block_extensions: tuple[str, ...],
    allow_extensions: tuple[str, ...],
    block_all_extensions: bool,
    dry_run: bool,
    verbose: bool,
) -> None:
    """Apply optimization settings to browsers."""
    print_header()

    # Load custom config if provided
    custom_config_data = None
    if config:
        try:
            from optimize_browsers.config.loader import load_custom_config

            console.print(
                f"[info]{SOFT_SYMBOLS['info']}[/info] Loading configuration from: [bold]{config}[/bold]\n"
            )
            custom_config_data = load_custom_config(config)

            # Check if profile exists in custom config
            if (
                "profiles" in custom_config_data
                and profile in custom_config_data["profiles"]
            ):
                console.print(
                    f"[success]{SOFT_SYMBOLS['check']}[/success] Using custom profile: [bold]{profile}[/bold]\n"
                )
        except Exception as e:
            console.print(
                f"[error]{SOFT_SYMBOLS['cross']}[/error] Failed to load config: {e}\n"
            )
            raise click.Abort()

    optimizer = BrowserOptimizer(keep_awake_urls=list(keep_awake))

    # Show privilege level info
    is_admin = optimizer.is_admin()
    level = optimizer.privilege_level

    if is_admin:
        console.print(
            f"[success]{SOFT_SYMBOLS['dot_filled']}[/success] Running as Administrator (system-wide policies)\n"
        )
    else:
        console.print(
            f"[warning]{SOFT_SYMBOLS['dot_filled']}[/warning] Running as User (user-level policies)"
        )
        console.print(
            "[muted]  Run as Administrator for additional system-wide optimizations[/muted]\n"
        )

    # Detect browsers
    detected = optimizer.detect_browsers()
    if not detected:
        print_warning("No supported browsers detected.")
        ctx.exit(0)

    # Filter browsers if specified
    browser_filter = None
    if browser:
        from optimize_browsers.config.models import BrowserName

        try:
            browser_filter = [BrowserName(b.lower()) for b in browser]
        except ValueError as e:
            print_error(f"Invalid browser name: {e}")
            ctx.exit(1)

    # Show what we're doing
    if dry_run:
        console.print(
            "[warning.bold]DRY RUN[/warning.bold] - No changes will be applied\n"
        )

    console.print(f"Profile: [primary]{profile}[/primary]")
    console.print(f"Level: [heading]{level.value}[/heading]")
    console.print(f"Browsers: {len(detected)} detected")

    # Show extension management options if provided
    if force_install or block_extensions or allow_extensions or block_all_extensions:
        console.print("\n[heading]Extension Management:[/heading]")
        if force_install:
            console.print(f"  Force-install: {', '.join(force_install)}")
        if block_extensions:
            console.print(f"  Block: {', '.join(block_extensions)}")
        if allow_extensions:
            console.print(f"  Allow (block others): {', '.join(allow_extensions)}")
        if block_all_extensions:
            console.print("  Block ALL extensions")

    console.print()

    # Apply profile
    with console.status("Applying optimizations..."):
        summary = optimizer.apply_profile(
            profile=profile,
            browsers=browser_filter,
            dry_run=dry_run,
        )

        # Apply extension management if specified
        if (
            force_install
            or block_extensions
            or allow_extensions
            or block_all_extensions
        ):
            from optimize_browsers.config.models import BrowserName
            from optimize_browsers.core import extensions

            browsers_to_manage = browser_filter if browser_filter else detected

            for browser_name in browsers_to_manage:
                ext_policies = extensions.get_extension_policies(
                    browser=browser_name,
                    force_install=list(force_install) if force_install else None,
                    blocked=list(block_extensions) if block_extensions else None,
                    allowed=list(allow_extensions) if allow_extensions else None,
                    block_all_extensions=block_all_extensions,
                )

                # Apply extension policies manually
                for key, (value, policy_type, scope) in ext_policies.items():
                    # Only apply if scope matches privilege level
                    if scope == PolicyScope.ADMIN_ONLY and not is_admin:
                        continue

                    change = optimizer.adapter.apply_policy(
                        browser=browser_name,
                        key=key,
                        value=value,
                        policy_type=policy_type,
                        level=level,
                        dry_run=dry_run,
                    )

                    # Add to summary
                    if change.applied or change.reason_skipped:
                        summary.changes[browser_name].append(change)

    # Show results table
    _print_optimization_results(summary, verbose, dry_run)

    # Show summary
    _print_optimization_summary(summary, dry_run, ctx)


def _print_optimization_results(
    summary: OptimizationSummary,
    verbose: bool,
    dry_run: bool,
) -> None:
    """Print detailed optimization results table."""
    # Main results table
    table = Table(title="Optimization Results", border_style="muted")
    table.add_column("Browser", style="browser")
    table.add_column("Status", justify="center")
    table.add_column("Applied", justify="right", style="success")
    table.add_column("Skipped", justify="right", style="warning")
    table.add_column("Details", style="muted")

    for result in summary.results:
        status = (
            f"[success]{SOFT_SYMBOLS['check']}[/success]"
            if result.success
            else f"[error]{SOFT_SYMBOLS['cross']}[/error]"
        )
        applied = str(result.applied_count)
        skipped = str(result.skipped_count)
        details = result.error or "OK"
        table.add_row(result.display_name, status, applied, skipped, details)

    console.print(table)

    # Verbose: show detailed changes
    if verbose:
        for result in summary.results:
            if result.applied_count > 0 or result.skipped_count > 0:
                console.print(f"\n[heading]{result.display_name}[/heading] changes:")

                # Show all applied changes with details
                for change in result.summary.applied:
                    action = "Would set" if dry_run else "Set"
                    if change.is_new:
                        console.print(
                            f"  [new]{SOFT_SYMBOLS['plus']}[/new] {action} {change.key} = [value]{change.value}[/value] (new)"
                        )
                    elif change.was_changed:
                        console.print(
                            f"  [changed]{SOFT_SYMBOLS['tilde']}[/changed] {action} {change.key}: "
                            f"[muted]{change.previous_value}[/muted] {SOFT_SYMBOLS['arrow_right']} [value]{change.value}[/value]"
                        )
                    else:
                        # Same value, no change needed
                        console.print(
                            f"  [unchanged]{SOFT_SYMBOLS['equals']}[/unchanged] {change.key} = [muted]{change.value}[/muted] (unchanged)"
                        )

                # Skipped settings
                for change in result.summary.skipped:
                    console.print(
                        f"  [skipped]{SOFT_SYMBOLS['minus']}[/skipped] Skipped {change.key}: [muted]{change.reason_skipped}[/muted]"
                    )

                # Failed settings
                for change in result.summary.failed:
                    console.print(
                        f"  [error]{SOFT_SYMBOLS['cross']}[/error] Failed {change.key}: [muted]{change.error}[/muted]"
                    )


def _print_optimization_summary(
    summary: OptimizationSummary,
    dry_run: bool,
    ctx: click.Context,
) -> None:
    """Print optimization summary with admin-only skipped info."""
    console.print()

    if summary.all_successful:
        action = "Would apply" if dry_run else "Applied"
        print_success(
            f"{action} {summary.total_applied} changes to {summary.total_browsers} browser(s)"
        )

        # Show new vs updated breakdown
        if summary.total_new > 0 or summary.total_updated > 0:
            parts = []
            if summary.total_new > 0:
                parts.append(f"{summary.total_new} new")
            if summary.total_updated > 0:
                parts.append(f"{summary.total_updated} updated")
            console.print(f"  [muted]({', '.join(parts)})[/muted]")

        # Warn about skipped admin-only settings
        if summary.has_admin_only_skipped and summary.is_user_level:
            console.print()
            print_warning(
                f"{summary.total_admin_only_skipped} settings skipped (require administrator)"
            )
            console.print(
                "[muted]  Run as Administrator for full system-wide optimization[/muted]"
            )

        if not dry_run:
            console.print(
                "\n[muted]Restart browsers for changes to take effect.[/muted]"
            )
    else:
        print_error("Some optimizations failed. Check the results above.")
        ctx.exit(1)


@main.command()
@click.option(
    "--browser",
    multiple=True,
    help="Specific browser(s) to check. Can be specified multiple times.",
)
@click.pass_context
def status(ctx: click.Context, browser: tuple[str, ...]) -> None:
    """Show current browser settings and policies."""
    print_header()

    optimizer = BrowserOptimizer()
    detected = optimizer.detect_browsers()

    if not detected:
        print_warning("No supported browsers detected.")
        ctx.exit(0)

    # Show privilege level
    if optimizer.is_admin():
        console.print(
            f"[success]{SOFT_SYMBOLS['dot_filled']}[/success] Running as Administrator\n"
        )
    else:
        console.print(
            f"[warning]{SOFT_SYMBOLS['dot_filled']}[/warning] Running as User\n"
        )

    # Browser summary table
    table = Table(title="Detected Browsers", border_style="muted")
    table.add_column("Browser", style="browser")
    table.add_column("Version", style="muted")
    table.add_column("Engine", style="muted")
    table.add_column("Running", justify="center")
    table.add_column("Policies", justify="center")

    for b in detected:
        running = (
            f"[running]{SOFT_SYMBOLS['dot_filled']}[/running]"
            if b.is_running
            else f"[stopped]{SOFT_SYMBOLS['dot_empty']}[/stopped]"
        )
        policies = "[policies]Yes[/policies]" if b.has_policies else "[muted]No[/muted]"
        table.add_row(
            b.display_name,
            b.version or "Unknown",
            b.engine,
            running,
            policies,
        )

    console.print(table)

    # Show current policies for each browser
    console.print()
    status_data = optimizer.get_browser_status()

    for browser_name, info in status_data.items():
        policies = info.get("policies", {})
        if policies:
            console.print(f"\n[heading]{info['display_name']}[/heading] policies:")
            level = info.get("current_level", "unknown")
            admin_path = info.get("admin_policy_path", "")
            user_path = info.get("user_policy_path", "")
            console.print(f"[muted]Admin: {admin_path}[/muted]")
            console.print(f"[muted]User:  {user_path}[/muted]")

            for key, value in list(policies.items())[:10]:  # Limit display
                console.print(f"  {key}: [value]{value}[/value]")

            if len(policies) > 10:
                console.print(f"  [muted]... and {len(policies) - 10} more[/muted]")


@main.command()
@click.option(
    "--browser",
    multiple=True,
    help="Specific browser(s) to reset. Can be specified multiple times.",
)
@click.option(
    "--dry-run",
    is_flag=True,
    help="Show what would be removed without applying",
)
@click.option(
    "--yes",
    "-y",
    is_flag=True,
    help="Skip confirmation prompt",
)
@click.pass_context
def reset(
    ctx: click.Context,
    browser: tuple[str, ...],
    dry_run: bool,
    yes: bool,
) -> None:
    """Remove all applied optimization policies."""
    print_header()

    optimizer = BrowserOptimizer()

    # Check admin privileges
    if not dry_run and not optimizer.is_admin():
        print_error("Administrator/root privileges required to reset settings.")
        ctx.exit(1)

    # Detect browsers with policies
    detected = optimizer.detect_browsers()
    with_policies = [b for b in detected if b.has_policies]

    if not with_policies:
        console.print("No browsers have managed policies to reset.")
        ctx.exit(0)

    # Confirmation
    if not dry_run and not yes:
        console.print("This will remove optimization policies from:")
        for b in with_policies:
            console.print(f"  • {b.display_name}")

        if not click.confirm("\nContinue?"):
            console.print("Cancelled.")
            ctx.exit(0)

    # Reset
    browser_filter = None
    if browser:
        from optimize_browsers.config.models import BrowserName

        browser_filter = [BrowserName(b.lower()) for b in browser]

    with console.status("Removing policies..."):
        summary = optimizer.reset_policies(browsers=browser_filter, dry_run=dry_run)

    # Results
    for result in summary.results:
        if result.success:
            action = "Would remove" if dry_run else "Removed"
            print_success(
                f"{action} {result.applied_count} policies from {result.display_name}"
            )
        else:
            print_error(f"Failed to reset {result.display_name}: {result.error}")


@main.command("list-browsers")
def list_browsers() -> None:
    """List all detected browsers."""
    print_header()

    optimizer = BrowserOptimizer()
    detected = optimizer.detect_browsers()

    if not detected:
        print_warning("No supported browsers detected.")
        return

    # Group by engine
    chromium = [b for b in detected if b.engine == "Chromium"]
    gecko = [b for b in detected if b.engine == "Gecko"]

    console.print(f"\n[heading]Found {len(detected)} browser(s):[/heading]\n")

    if chromium:
        console.print("[primary]Chromium-based:[/primary]")
        for b in chromium:
            status_parts = []
            if b.is_running:
                status_parts.append("[running]Running[/running]")
            if b.has_policies:
                status_parts.append("[policies]Policies[/policies]")
            status = " ".join(status_parts) if status_parts else ""

            console.print(
                f"  {SOFT_SYMBOLS['bullet']} {b.display_name} v{b.version or '?'} {status}"
            )

    if gecko:
        console.print("\n[accent]Gecko-based:[/accent]")
        for b in gecko:
            status_parts = []
            if b.is_running:
                status_parts.append("[running]Running[/running]")
            if b.has_policies:
                status_parts.append("[policies]Policies[/policies]")
            status = " ".join(status_parts) if status_parts else ""

            console.print(
                f"  {SOFT_SYMBOLS['bullet']} {b.display_name} v{b.version or '?'} {status}"
            )


@main.command("list-profiles")
def list_profiles_cmd() -> None:
    """List available optimization profiles."""
    print_header()

    profiles = list_profiles()

    table = Table(title="Available Profiles", border_style="muted")
    table.add_column("Name", style="primary")
    table.add_column("Description", style="muted")

    for profile in profiles:
        table.add_row(profile.name.value, profile.description)

    console.print(table)

    console.print("\n[muted]Usage: optimize-browsers apply --profile <name>[/muted]")


@main.command()
def info() -> None:
    """Show system and configuration information."""
    print_header()

    from optimize_browsers.platforms import get_platform_adapter

    adapter = get_platform_adapter()
    is_admin = adapter.is_admin()
    level = adapter.privilege_level

    table = Table(title="System Information", border_style="muted")
    table.add_column("Property", style="browser")
    table.add_column("Value", style="value")

    table.add_row("Version", __version__)
    table.add_row("Platform", get_platform_name())

    if is_admin:
        table.add_row(
            "Privilege Level", "[success]Administrator[/success] (system-wide policies)"
        )
    else:
        table.add_row(
            "Privilege Level", "[warning]User[/warning] (user-level policies)"
        )

    # Detected browsers
    browsers = adapter.detect_browsers()
    table.add_row("Browsers Detected", str(len(browsers)))

    console.print(table)

    # Show what each level means
    console.print("\n[heading]Policy Levels:[/heading]")
    console.print(
        f"  [success]Administrator[/success]: System-wide policies in HKLM (Windows) or /etc/opt (Linux)"
    )
    console.print(
        f"  [warning]User[/warning]: User-specific policies in HKCU (Windows) or ~/.config (Linux)"
    )

    if not is_admin:
        console.print(
            "\n[muted]Tip: Run as Administrator for additional system-wide optimizations[/muted]"
        )

    # Policy verification URLs
    console.print("\n[heading]Policy Verification URLs:[/heading]")
    policy_urls = {
        "Chrome": "chrome://policy",
        "Edge": "edge://policy",
        "Firefox": "about:policies",
        "Brave": "brave://policy",
        "Opera": "opera://policy",
        "Vivaldi": "vivaldi://policy",
    }
    for browser, url in policy_urls.items():
        console.print(f"  {browser}: [value]{url}[/value]")


@main.command()
def gui() -> None:
    """
    Launch the desktop GUI application.

    Opens a graphical interface for browser optimization with
    profile selection, browser detection, and apply/reset functionality.
    """
    print_header()
    console.print("\n[info]Launching desktop GUI...[/info]\n")

    try:
        from optimize_browsers.gui.desktop import run_desktop_gui

        run_desktop_gui()
    except ImportError as e:
        print_error(f"GUI dependencies not available: {e}")
        console.print("\n[muted]Tkinter is required for the desktop GUI.[/muted]")
        console.print(
            "[muted]On Linux, install with: sudo apt install python3-tk[/muted]"
        )


@main.command()
@click.option(
    "-b",
    "--browser",
    multiple=True,
    type=click.Choice(
        [
            b.value
            for b in __import__(
                "optimize_browsers.config.models", fromlist=["BrowserName"]
            ).BrowserName
        ]
    ),
    help="Browser to benchmark (can specify multiple)",
)
@click.option(
    "-t",
    "--benchmark-type",
    multiple=True,
    type=click.Choice(["speedometer", "jetstream", "basemark", "all"]),
    default=["all"],
    help="Benchmark type to run (default: all)",
)
@click.option(
    "--before",
    is_flag=True,
    help="Run 'before' optimization baseline benchmarks",
)
@click.option(
    "--after",
    is_flag=True,
    help="Run 'after' optimization benchmarks",
)
@click.option(
    "--compare",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Compare with results from JSON file",
)
@click.option(
    "--output",
    type=click.Path(dir_okay=False, path_type=Path),
    help="Save results to JSON file",
)
@click.option(
    "--timeout",
    default=300,
    type=int,
    help="Benchmark timeout in seconds (default: 300)",
)
@click.pass_context
def benchmark(
    ctx: click.Context,
    browser: tuple[str],
    benchmark_type: tuple[str],
    before: bool,
    after: bool,
    compare: Optional[Path],
    output: Optional[Path],
    timeout: int,
) -> None:
    """
    Run browser performance benchmarks.

    Supports Speedometer 3.0, JetStream 2.1, and Basemark Web 3.0.
    Use --before to establish baseline, apply optimizations, then --after
    to measure improvements.

    Examples:
        # Run baseline benchmarks before optimization
        optimize-browsers benchmark --before --browser edge

        # Run benchmarks after optimization
        optimize-browsers benchmark --after --browser edge

        # Compare before and after
        optimize-browsers benchmark --compare before-results.json --after

        # Run specific benchmarks only
        optimize-browsers benchmark --benchmark-type speedometer --browser chrome
    """
    from optimize_browsers.config.models import BrowserName
    from optimize_browsers.core.benchmark import (
        BenchmarkType,
        compare_results,
        get_benchmark_runner,
        load_results,
        save_results,
    )

    print_header()

    # Check for Selenium
    try:
        import selenium
    except ImportError:
        print_error("Selenium is required for benchmarks")
        console.print("\n[muted]Install with: pip install selenium[/muted]")
        ctx.exit(1)

    # Determine browsers to benchmark
    if not browser:
        print_error("No browsers specified. Use --browser to select browsers.")
        ctx.exit(1)

    browsers = [BrowserName(b) for b in browser]

    # Determine benchmark types
    if "all" in benchmark_type:
        benchmarks = [
            BenchmarkType.SPEEDOMETER,
            BenchmarkType.JETSTREAM,
            BenchmarkType.BASEMARK,
        ]
    else:
        benchmarks = [BenchmarkType(bt) for bt in benchmark_type if bt != "all"]

    console.print(f"\n[info]Running benchmarks:[/info]")
    console.print(f"  Browsers: {', '.join(b.value for b in browsers)}")
    console.print(f"  Benchmarks: {', '.join(bt.value for bt in benchmarks)}")
    console.print(f"  Timeout: {timeout}s per benchmark\n")

    # Run benchmarks
    results = []
    for browser_name in browsers:
        for benchmark_type_enum in benchmarks:
            console.print(
                f"[info]Running {benchmark_type_enum.value} on {browser_name.value}...[/info]"
            )

            try:
                runner = get_benchmark_runner(
                    benchmark_type_enum, browser_name, timeout
                )
                result = runner.run()

                if result.error:
                    print_error(f"{benchmark_type_enum.value}: {result.error}")
                else:
                    print_success(
                        f"{benchmark_type_enum.value}: Score = {result.score:.2f}"
                    )

                results.append(result)

            except Exception as e:
                print_error(f"Failed to run {benchmark_type_enum.value}: {e}")

    # Save results if requested
    if output:
        save_results(results, output)
        print_success(f"Results saved to {output}")

    # Compare with previous results if requested
    if compare:
        console.print(f"\n[info]Comparing with previous results...[/info]\n")
        try:
            before_results = load_results(compare)
            comparisons = compare_results(before_results, results)

            if comparisons:
                _print_comparison_table(comparisons)
            else:
                print_warning("No matching results found for comparison")

        except Exception as e:
            print_error(f"Failed to compare results: {e}")


def _print_comparison_table(comparisons) -> None:
    """Print benchmark comparison table."""
    from optimize_browsers.core.benchmark import BenchmarkComparison

    table = Table(title="Benchmark Comparison", border_style="muted")
    table.add_column("Browser", style="primary")
    table.add_column("Benchmark", style="info")
    table.add_column("Before", justify="right", style="muted")
    table.add_column("After", justify="right", style="success")
    table.add_column("Change", justify="right")
    table.add_column("% Change", justify="right")

    for comp in comparisons:
        change_color = "success" if comp.improvement > 0 else "error"
        change_symbol = (
            SOFT_SYMBOLS["up"] if comp.improvement > 0 else SOFT_SYMBOLS["down"]
        )

        table.add_row(
            comp.browser.value,
            comp.benchmark.value,
            f"{comp.before_score:.2f}",
            f"{comp.after_score:.2f}",
            f"[{change_color}]{change_symbol} {comp.improvement:+.2f}[/{change_color}]",
            f"[{change_color}]{comp.improvement_percent:+.1f}%[/{change_color}]",
        )

    console.print(table)

    # Print summary
    total_improvements = sum(1 for c in comparisons if c.improvement > 0)
    avg_improvement = sum(c.improvement_percent for c in comparisons) / len(comparisons)

    console.print(
        f"\n[success]{SOFT_SYMBOLS['check']} Improvements: {total_improvements}/{len(comparisons)}[/success]"
    )
    console.print(f"[info]Average improvement: {avg_improvement:+.1f}%[/info]\n")


@main.command()
@click.option(
    "--host",
    default="127.0.0.1",
    help="Host to bind to (default: 127.0.0.1)",
)
@click.option(
    "--port",
    default=8080,
    type=int,
    help="Port to bind to (default: 8080)",
)
def web(host: str, port: int) -> None:
    """
    Launch the web GUI server.

    Starts a web server that provides a browser-based interface
    for managing browser optimizations. Access at http://host:port/

    Example:
        optimize-browsers web --port 8080
    """
    print_header()
    console.print(f"\n[info]Starting web server at http://{host}:{port}[/info]\n")

    try:
        from optimize_browsers.gui.web import run_web_gui

        run_web_gui(host=host, port=port)
    except ImportError as e:
        print_error(f"Web GUI dependencies not available: {e}")
        console.print("\n[muted]Install with: pip install fastapi uvicorn[/muted]")


@main.command()
@click.argument(
    "browser",
    type=click.Choice([b.value for b in BrowserName], case_sensitive=False),
)
@click.option(
    "--before",
    is_flag=True,
    help="Take a 'before' snapshot of browser memory usage",
)
@click.option(
    "--after",
    is_flag=True,
    help="Take an 'after' snapshot of browser memory usage",
)
@click.option(
    "--compare",
    type=click.Path(exists=True),
    help="Compare current snapshot with a previous one",
)
@click.option(
    "--output",
    "-o",
    type=click.Path(),
    help="File to save snapshot results (JSON)",
)
def memory(
    browser: str,
    before: bool,
    after: bool,
    compare: str | None,
    output: str | None,
) -> None:
    """
    Track browser memory usage before/after optimizations.

    Takes snapshots of browser memory usage and compares them to measure
    the impact of optimizations. Use --before to capture baseline memory,
    apply optimizations, then use --after to see the improvement.

    Example workflow:
        # Take baseline snapshot
        optimize-browsers memory edge --before -o before.json

        # Apply optimizations
        optimize-browsers apply --profile highest_performance

        # Take after snapshot and compare
        optimize-browsers memory edge --after --compare before.json -o after.json
    """
    print_header()

    try:
        from optimize_browsers.core.memory import (
            compare_snapshots,
            format_memory_size,
            load_snapshots,
            save_snapshots,
            take_memory_snapshot,
        )

        browser_enum = BrowserName(browser)

        # Take snapshot
        snapshot = take_memory_snapshot(browser_enum)

        if not snapshot.process_count:
            print_warning(f"No running {browser} processes found")
            console.print(
                f"\n[muted]Start {browser} and try again, or the browser may not be installed[/muted]\n"
            )
            return

        # Display current snapshot
        console.print(
            f"\n[info]{SOFT_SYMBOLS['info']} Memory Snapshot: {browser}[/info]\n"
        )

        snapshot_table = Table(border_style="muted")
        snapshot_table.add_column("Metric", style="primary")
        snapshot_table.add_column("Value", style="success", justify="right")

        snapshot_table.add_row("Processes", str(snapshot.process_count))
        snapshot_table.add_row(
            "Total Memory", format_memory_size(snapshot.total_memory_mb)
        )
        snapshot_table.add_row(
            "Avg per Process",
            format_memory_size(snapshot.average_memory_per_process_mb),
        )
        snapshot_table.add_row(
            "Timestamp", snapshot.timestamp.strftime("%Y-%m-%d %H:%M:%S")
        )

        console.print(snapshot_table)

        # Save if requested
        if output:
            save_snapshots([snapshot], output)
            print_success(f"Snapshot saved to {output}")

        # Compare if requested
        if compare:
            console.print(f"\n[info]Comparing with previous snapshot...[/info]\n")
            try:
                before_snapshots = load_snapshots(compare)
                if not before_snapshots:
                    print_error("No snapshots found in comparison file")
                    return

                before_snapshot = before_snapshots[0]  # Use first snapshot
                comparison = compare_snapshots(before_snapshot, snapshot)

                if comparison:
                    _print_memory_comparison(comparison)
                else:
                    print_warning("Could not compare snapshots (different browsers?)")

            except Exception as e:
                print_error(f"Failed to compare snapshots: {e}")

    except ImportError as e:
        print_error(f"Memory tracking dependencies not available: {e}")
        console.print("\n[muted]Install with: pip install psutil[/muted]")
    except Exception as e:
        print_error(f"Memory tracking failed: {e}")


def _print_memory_comparison(comparison) -> None:
    """Print memory comparison table."""
    from optimize_browsers.core.memory import MemoryComparison, format_memory_size

    table = Table(title="Memory Usage Comparison", border_style="muted")
    table.add_column("Metric", style="primary")
    table.add_column("Before", justify="right", style="muted")
    table.add_column("After", justify="right", style="info")
    table.add_column("Change", justify="right")

    # Memory usage
    change_color = "success" if comparison.memory_saved_mb > 0 else "error"
    change_symbol = (
        SOFT_SYMBOLS["up"] if comparison.memory_saved_mb > 0 else SOFT_SYMBOLS["down"]
    )

    table.add_row(
        "Total Memory",
        format_memory_size(comparison.before.total_memory_mb),
        format_memory_size(comparison.after.total_memory_mb),
        f"[{change_color}]{change_symbol} {format_memory_size(abs(comparison.memory_saved_mb))}[/{change_color}]",
    )

    table.add_row(
        "Avg per Process",
        format_memory_size(comparison.before.average_memory_per_process_mb),
        format_memory_size(comparison.after.average_memory_per_process_mb),
        f"[{change_color}]{comparison.memory_saved_percent:+.1f}%[/{change_color}]",
    )

    # Process count
    proc_change = comparison.process_count_change
    proc_color = "muted" if proc_change == 0 else "info"

    table.add_row(
        "Processes",
        str(comparison.before.process_count),
        str(comparison.after.process_count),
        f"[{proc_color}]{proc_change:+d}[/{proc_color}]",
    )

    console.print(table)

    # Print summary
    if comparison.memory_saved_mb > 0:
        console.print(
            f"\n[success]{SOFT_SYMBOLS['check']} Memory saved: {format_memory_size(comparison.memory_saved_mb)} ({comparison.memory_saved_percent:.1f}%)[/success]\n"
        )
    elif comparison.memory_saved_mb < 0:
        console.print(
            f"\n[error]{SOFT_SYMBOLS['cross']} Memory increased: {format_memory_size(abs(comparison.memory_saved_mb))} ({abs(comparison.memory_saved_percent):.1f}%)[/error]\n"
        )
    else:
        console.print(
            f"\n[muted]{SOFT_SYMBOLS['info']} No significant memory change[/muted]\n"
        )


@main.command()
@click.option(
    "--name",
    "-n",
    help="Custom backup name (default: auto-generated timestamp)",
)
@click.option(
    "--browser",
    "-b",
    multiple=True,
    type=click.Choice([b.value for b in BrowserName], case_sensitive=False),
    help="Specific browser(s) to backup (default: all detected)",
)
def backup(name: str | None, browser: tuple[str]) -> None:
    """
    Create a backup of current browser policies.

    Saves current browser settings to a backup file that can be
    restored later. Useful before experimenting with new profiles
    or as part of a regular backup routine.

    Example:
        optimize-browsers backup --name "before-experiment"
        optimize-browsers backup --browser edge --browser chrome
    """
    print_header()

    try:
        from optimize_browsers.core.optimizer import BrowserOptimizer

        optimizer = BrowserOptimizer()

        # Convert browser names
        browsers = [BrowserName(b) for b in browser] if browser else None

        console.print(f"\n[info]{SOFT_SYMBOLS['info']} Creating backup...[/info]\n")

        backup_file = optimizer.create_backup(name=name, browsers=browsers)

        # Load backup to show details
        metadata = optimizer.load_backup_metadata(backup_file)

        print_success(f"Backup created: {backup_file.name}")

        # Show backup details
        table = Table(border_style="muted")
        table.add_column("Detail", style="primary")
        table.add_column("Value", style="info")

        table.add_row("Backup Name", metadata["name"])
        table.add_row("Created", metadata["created_at"][:19].replace("T", " "))
        table.add_row("Platform", metadata["platform"])
        table.add_row("Browsers", str(len(metadata["browsers"])))
        table.add_row(
            "Total Policies", str(sum(b["policy_count"] for b in metadata["browsers"]))
        )
        table.add_row("Location", str(backup_file))

        console.print(table)
        console.print()

    except Exception as e:
        print_error(f"Backup failed: {e}")


@main.command()
@click.argument("backup_file", type=click.Path(exists=True))
@click.option(
    "--browser",
    "-b",
    multiple=True,
    type=click.Choice([b.value for b in BrowserName], case_sensitive=False),
    help="Specific browser(s) to restore (default: all in backup)",
)
@click.option(
    "--dry-run",
    is_flag=True,
    help="Preview what would be restored without applying",
)
def restore(backup_file: str, browser: tuple[str], dry_run: bool) -> None:
    """
    Restore browser policies from a backup file.

    Applies all policies from a backup file to the specified browsers.
    Use --dry-run to preview changes before actually restoring.

    Example:
        optimize-browsers restore backup_20260101_120000.json
        optimize-browsers restore my-backup.json --browser edge --dry-run
    """
    print_header()

    try:
        from optimize_browsers.core.optimizer import BrowserOptimizer

        optimizer = BrowserOptimizer()

        # Convert browser names
        browsers = [BrowserName(b) for b in browser] if browser else None

        action = "Previewing" if dry_run else "Restoring"
        console.print(
            f"\n[info]{SOFT_SYMBOLS['info']} {action} from backup...[/info]\n"
        )

        summary = optimizer.restore_backup(
            backup_file, browsers=browsers, dry_run=dry_run
        )

        # Print results
        _print_optimization_results(summary)

        if not dry_run:
            print_success(
                f"Restore complete: {summary.total_applied} policies restored"
            )
        else:
            console.print(
                f"\n[muted]Dry run complete. Run without --dry-run to apply changes.[/muted]\n"
            )

    except FileNotFoundError:
        print_error(f"Backup file not found: {backup_file}")
    except Exception as e:
        print_error(f"Restore failed: {e}")


@main.command()
@click.option(
    "--json",
    "json_output",
    is_flag=True,
    help="Output in JSON format",
)
def list_backups(json_output: bool) -> None:
    """
    List all available backups.

    Shows all backup files with their metadata including creation date,
    browsers included, and total policies backed up.

    Example:
        optimize-browsers list-backups
        optimize-browsers list-backups --json
    """
    print_header()

    try:
        from optimize_browsers.core.optimizer import BrowserOptimizer

        optimizer = BrowserOptimizer()
        backups = optimizer.list_backups()

        if not backups:
            console.print("\n[muted]No backups found[/muted]\n")
            return

        if json_output:
            import json

            print(json.dumps(backups, indent=2))
            return

        # Print table
        console.print(
            f"\n[info]{SOFT_SYMBOLS['info']} Found {len(backups)} backup(s)[/info]\n"
        )

        table = Table(border_style="muted")
        table.add_column("Name", style="primary")
        table.add_column("Created", style="muted")
        table.add_column("Browsers", style="info")
        table.add_column("Policies", justify="right", style="success")
        table.add_column("Size", justify="right", style="muted")

        for backup in backups:
            created = (
                backup["created_at"][:19].replace("T", " ")
                if backup.get("created_at")
                else "Unknown"
            )
            browsers = ", ".join(backup.get("browsers", []))
            size_kb = backup.get("size_bytes", 0) / 1024

            table.add_row(
                backup["name"],
                created,
                browsers,
                str(backup.get("total_policies", 0)),
                f"{size_kb:.1f} KB",
            )

        console.print(table)
        console.print()

    except Exception as e:
        print_error(f"Failed to list backups: {e}")


if __name__ == "__main__":
    main()
