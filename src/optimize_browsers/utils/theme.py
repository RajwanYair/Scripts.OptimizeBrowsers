"""
Pastel color theme for Optimize-Browsers CLI.

Uses soft, eye-friendly colors that reduce eye strain
while maintaining readability and visual hierarchy.
"""

from rich.theme import Theme

# Pastel color palette
# Using soft, muted versions of primary colors
PASTEL_COLORS = {
    # Primary accent colors (soft)
    "primary": "#7EB8DA",  # Soft blue (headers, main accents)
    "secondary": "#B4D7A8",  # Soft green (success, applied)
    "accent": "#F5D89A",  # Soft yellow/gold (warnings, info)
    # Status colors (muted)
    "success": "#9CD8AC",  # Mint green (success indicators)
    "warning": "#F5C896",  # Peach/soft orange (warnings)
    "error": "#E8A9A9",  # Soft coral/pink (errors)
    "info": "#A8C8E8",  # Light sky blue (info messages)
    # Browser-related (soft shades)
    "browser": "#B4C8D8",  # Soft steel blue (browser names)
    "value": "#C8D8E8",  # Very light blue (values)
    "key": "#D4E4EC",  # Pale blue (keys/labels)
    # Text hierarchy
    "heading": "#8BB8D8",  # Medium soft blue (headings)
    "muted": "#A8B8C8",  # Soft gray-blue (dimmed text)
    "subtle": "#C8D4DC",  # Very light gray (subtle hints)
    # Status indicators
    "running": "#9CD8AC",  # Mint (running status)
    "stopped": "#C8C8C8",  # Light gray (stopped)
    "policies": "#B4D8E8",  # Soft cyan (policies applied)
    # Change tracking
    "new": "#9CD8AC",  # Mint (new settings)
    "changed": "#F5D89A",  # Soft gold (changed settings)
    "unchanged": "#B8C8D4",  # Light gray-blue (unchanged)
    "skipped": "#E8B8A8",  # Soft salmon (skipped)
}


# Rich theme definition with pastel colors
PASTEL_THEME = Theme(
    {
        # Primary styles
        "primary": f"bold {PASTEL_COLORS['primary']}",
        "secondary": PASTEL_COLORS["secondary"],
        "accent": PASTEL_COLORS["accent"],
        # Status styles
        "success": PASTEL_COLORS["success"],
        "success.bold": f"bold {PASTEL_COLORS['success']}",
        "warning": PASTEL_COLORS["warning"],
        "warning.bold": f"bold {PASTEL_COLORS['warning']}",
        "error": PASTEL_COLORS["error"],
        "error.bold": f"bold {PASTEL_COLORS['error']}",
        "info": PASTEL_COLORS["info"],
        "info.bold": f"bold {PASTEL_COLORS['info']}",
        # Browser and data styles
        "browser": f"bold {PASTEL_COLORS['browser']}",
        "value": PASTEL_COLORS["value"],
        "key": PASTEL_COLORS["key"],
        # Text hierarchy
        "heading": f"bold {PASTEL_COLORS['heading']}",
        "muted": PASTEL_COLORS["muted"],
        "subtle": PASTEL_COLORS["subtle"],
        # Status indicators
        "running": PASTEL_COLORS["running"],
        "stopped": PASTEL_COLORS["stopped"],
        "policies": PASTEL_COLORS["policies"],
        # Change tracking styles
        "new": PASTEL_COLORS["new"],
        "changed": PASTEL_COLORS["changed"],
        "unchanged": PASTEL_COLORS["unchanged"],
        "skipped": PASTEL_COLORS["skipped"],
        # Table-specific
        "table.header": f"bold {PASTEL_COLORS['heading']}",
        "table.title": f"bold {PASTEL_COLORS['primary']}",
        # Panel styles
        "panel.title": f"bold {PASTEL_COLORS['primary']}",
        "panel.border": PASTEL_COLORS["muted"],
    }
)


# Emoji/symbol replacements for softer appearance
SOFT_SYMBOLS = {
    "check": "✓",  # Success check
    "cross": "✗",  # Error cross
    "bullet": "•",  # Bullet point
    "arrow_right": "→",  # Arrow
    "dot_filled": "●",  # Filled dot (status)
    "dot_empty": "○",  # Empty dot (status)
    "info": "ℹ",  # Info symbol
    "plus": "+",  # Added/new
    "minus": "−",  # Removed/skipped
    "tilde": "~",  # Changed
    "equals": "=",  # Unchanged
}


def get_status_indicator(is_active: bool) -> str:
    """Get a status dot indicator."""
    return SOFT_SYMBOLS["dot_filled"] if is_active else SOFT_SYMBOLS["dot_empty"]


def format_success(text: str) -> str:
    """Format text as success message."""
    return f"[success]{SOFT_SYMBOLS['check']}[/success] {text}"


def format_error(text: str) -> str:
    """Format text as error message."""
    return f"[error]{SOFT_SYMBOLS['cross']}[/error] {text}"


def format_warning(text: str) -> str:
    """Format text as warning message."""
    return f"[warning]![/warning] {text}"


def format_info(text: str) -> str:
    """Format text as info message."""
    return f"[info]{SOFT_SYMBOLS['info']}[/info] {text}"
