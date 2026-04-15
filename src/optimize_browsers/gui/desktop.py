"""
Desktop GUI for Optimize-Browsers using Tkinter.

Provides a cross-platform desktop interface for browser optimization
with profile selection, browser detection, and real-time progress.
Uses ttk themes for professional styling with pastel colors.
"""

from __future__ import annotations

import queue
import threading
import tkinter as tk
from tkinter import messagebox, ttk
from typing import TYPE_CHECKING, Any, Callable

if TYPE_CHECKING:
    from optimize_browsers.core.optimizer import OptimizationSummary

# Pastel color palette (matching CLI theme)
COLORS = {
    "background": "#F8F9FA",
    "surface": "#FFFFFF",
    "primary": "#7EB8DA",  # Soft blue
    "success": "#9CD8AC",  # Soft green
    "warning": "#F5D89A",  # Soft yellow
    "error": "#E8A0A0",  # Soft red
    "info": "#B8A9C9",  # Soft purple
    "text": "#495057",
    "text_muted": "#6C757D",
    "border": "#DEE2E6",
}


class OptimizeBrowsersGUI:
    """Main desktop GUI application."""

    def __init__(self):
        """Initialize the GUI application."""
        self.root = tk.Tk()
        self.root.title("Optimize-Browsers")
        self.root.geometry("800x600")
        self.root.minsize(700, 500)

        # Configure root styling
        self.root.configure(bg=COLORS["background"])

        # Initialize state
        self.detected_browsers: list[Any] = []
        self.selected_profile = tk.StringVar(value="highest_performance")
        self.dry_run = tk.BooleanVar(value=False)
        self.is_running = False
        self.message_queue: queue.Queue = queue.Queue()

        # Configure ttk styles
        self._configure_styles()

        # Build the GUI
        self._build_gui()

        # Initial browser detection
        self.root.after(100, self._detect_browsers)

        # Start message processing
        self._process_messages()

    def _configure_styles(self) -> None:
        """Configure ttk styles for a modern look."""
        style = ttk.Style()

        # Try to use a modern theme
        available_themes = style.theme_names()
        if "clam" in available_themes:
            style.theme_use("clam")
        elif "alt" in available_themes:
            style.theme_use("alt")

        # Configure frame styles
        style.configure("Card.TFrame", background=COLORS["surface"])
        style.configure("Background.TFrame", background=COLORS["background"])

        # Configure label styles
        style.configure(
            "Title.TLabel",
            font=("Segoe UI", 18, "bold"),
            background=COLORS["surface"],
            foreground=COLORS["primary"],
        )
        style.configure(
            "Heading.TLabel",
            font=("Segoe UI", 12, "bold"),
            background=COLORS["surface"],
            foreground=COLORS["text"],
        )
        style.configure(
            "Normal.TLabel",
            font=("Segoe UI", 10),
            background=COLORS["surface"],
            foreground=COLORS["text"],
        )
        style.configure(
            "Muted.TLabel",
            font=("Segoe UI", 9),
            background=COLORS["surface"],
            foreground=COLORS["text_muted"],
        )
        style.configure(
            "Success.TLabel",
            font=("Segoe UI", 10, "bold"),
            foreground=COLORS["success"],
        )
        style.configure(
            "Error.TLabel",
            font=("Segoe UI", 10, "bold"),
            foreground=COLORS["error"],
        )

        # Configure button styles
        style.configure(
            "Primary.TButton",
            font=("Segoe UI", 10, "bold"),
            padding=(20, 10),
        )
        style.map(
            "Primary.TButton",
            background=[("active", COLORS["primary"])],
        )
        style.configure(
            "Secondary.TButton",
            font=("Segoe UI", 10),
            padding=(15, 8),
        )

        # Configure progressbar
        style.configure(
            "Custom.Horizontal.TProgressbar",
            troughcolor=COLORS["border"],
            background=COLORS["primary"],
            thickness=20,
        )

        # Configure Treeview
        style.configure(
            "Custom.Treeview",
            font=("Segoe UI", 10),
            rowheight=28,
            background=COLORS["surface"],
            fieldbackground=COLORS["surface"],
        )
        style.configure(
            "Custom.Treeview.Heading",
            font=("Segoe UI", 10, "bold"),
        )

    def _build_gui(self) -> None:
        """Build the main GUI components."""
        # Main container with padding
        main_frame = ttk.Frame(self.root, style="Background.TFrame", padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Header card
        self._build_header(main_frame)

        # Create notebook for tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        # Main tab (existing functionality)
        main_tab = ttk.Frame(self.notebook, style="Background.TFrame", padding=10)
        self.notebook.add(main_tab, text="Apply Optimizations")

        # Browser list card
        self._build_browser_list(main_tab)

        # Profile selection card
        self._build_profile_selection(main_tab)

        # Action buttons
        self._build_action_buttons(main_tab)

        # Preview tab
        preview_tab = ttk.Frame(self.notebook, style="Background.TFrame", padding=10)
        self.notebook.add(preview_tab, text="Settings Preview")
        self._build_preview_tab(preview_tab)

        # History tab
        history_tab = ttk.Frame(self.notebook, style="Background.TFrame", padding=10)
        self.notebook.add(history_tab, text="Change History")
        self._build_history_tab(history_tab)

        # Progress and status
        self._build_progress_section(main_frame)

    def _build_header(self, parent: ttk.Frame) -> None:
        """Build the header section."""
        header_frame = ttk.Frame(parent, style="Card.TFrame", padding=15)
        header_frame.pack(fill=tk.X, pady=(0, 15))

        # Title
        title = ttk.Label(
            header_frame,
            text="🌐 Optimize-Browsers",
            style="Title.TLabel",
        )
        title.pack(side=tk.LEFT)

        # Version and platform info
        try:
            from optimize_browsers import __version__
            from optimize_browsers.platforms.factory import get_platform_name

            version_text = f"v{__version__} | {get_platform_name()}"
        except ImportError:
            version_text = "Desktop GUI"

        version_label = ttk.Label(
            header_frame,
            text=version_text,
            style="Muted.TLabel",
        )
        version_label.pack(side=tk.RIGHT, padx=10)

    def _build_browser_list(self, parent: ttk.Frame) -> None:
        """Build the detected browsers list."""
        browser_frame = ttk.Frame(parent, style="Card.TFrame", padding=15)
        browser_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        # Header
        header = ttk.Label(
            browser_frame,
            text="Detected Browsers",
            style="Heading.TLabel",
        )
        header.pack(anchor=tk.W, pady=(0, 10))

        # Treeview for browsers
        columns = ("browser", "version", "status", "policies")
        self.browser_tree = ttk.Treeview(
            browser_frame,
            columns=columns,
            show="headings",
            style="Custom.Treeview",
            height=6,
        )

        # Configure columns
        self.browser_tree.heading("browser", text="Browser")
        self.browser_tree.heading("version", text="Version")
        self.browser_tree.heading("status", text="Status")
        self.browser_tree.heading("policies", text="Has Policies")

        self.browser_tree.column("browser", width=200)
        self.browser_tree.column("version", width=150)
        self.browser_tree.column("status", width=100)
        self.browser_tree.column("policies", width=100)

        # Scrollbar
        scrollbar = ttk.Scrollbar(
            browser_frame,
            orient=tk.VERTICAL,
            command=self.browser_tree.yview,
        )
        self.browser_tree.configure(yscrollcommand=scrollbar.set)

        self.browser_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _build_profile_selection(self, parent: ttk.Frame) -> None:
        """Build the profile selection section."""
        profile_frame = ttk.Frame(parent, style="Card.TFrame", padding=15)
        profile_frame.pack(fill=tk.X, pady=(0, 15))

        # Header
        header = ttk.Label(
            profile_frame,
            text="Optimization Profile",
            style="Heading.TLabel",
        )
        header.pack(anchor=tk.W, pady=(0, 10))

        # Profile options frame
        options_frame = ttk.Frame(profile_frame, style="Card.TFrame")
        options_frame.pack(fill=tk.X)

        profiles = [
            (
                "highest_performance",
                "⚡ Highest Performance",
                "Maximum speed, hardware acceleration on",
            ),
            (
                "balanced",
                "⚖️ Balanced",
                "Good performance with reasonable resource usage",
            ),
            (
                "resource_min",
                "🔋 Resource Minimum",
                "Minimal resource usage for older hardware",
            ),
            (
                "enterprise",
                "🏢 Enterprise",
                "Security-focused with compliance settings",
            ),
            ("privacy", "🔒 Privacy", "Maximum privacy with WebRTC leak prevention"),
        ]

        for value, label, description in profiles:
            self._create_profile_option(options_frame, value, label, description)

        # Dry run checkbox
        dry_run_check = ttk.Checkbutton(
            profile_frame,
            text="🔍 Dry Run (preview changes without applying)",
            variable=self.dry_run,
        )
        dry_run_check.pack(anchor=tk.W, pady=(15, 0))

    def _create_profile_option(
        self,
        parent: ttk.Frame,
        value: str,
        label: str,
        description: str,
    ) -> None:
        """Create a profile radio button with description."""
        frame = ttk.Frame(parent, style="Card.TFrame")
        frame.pack(fill=tk.X, pady=3)

        radio = ttk.Radiobutton(
            frame,
            text=label,
            variable=self.selected_profile,
            value=value,
        )
        radio.pack(side=tk.LEFT)

        desc_label = ttk.Label(
            frame,
            text=f"- {description}",
            style="Muted.TLabel",
        )
        desc_label.pack(side=tk.LEFT, padx=(10, 0))

    def _build_action_buttons(self, parent: ttk.Frame) -> None:
        """Build the action buttons section."""
        button_frame = ttk.Frame(parent, style="Background.TFrame")
        button_frame.pack(fill=tk.X, pady=(0, 15))

        # Apply button
        self.apply_button = ttk.Button(
            button_frame,
            text="✨ Apply Optimizations",
            style="Primary.TButton",
            command=self._apply_optimizations,
        )
        self.apply_button.pack(side=tk.LEFT, padx=(0, 10))

        # Reset button
        self.reset_button = ttk.Button(
            button_frame,
            text="↺ Reset Policies",
            style="Secondary.TButton",
            command=self._reset_policies,
        )
        self.reset_button.pack(side=tk.LEFT, padx=(0, 10))

        # Refresh button
        refresh_button = ttk.Button(
            button_frame,
            text="🔄 Refresh Browsers",
            style="Secondary.TButton",
            command=self._detect_browsers,
        )
        refresh_button.pack(side=tk.LEFT)

        # Status button
        status_button = ttk.Button(
            button_frame,
            text="📊 Show Status",
            style="Secondary.TButton",
            command=self._show_status,
        )
        status_button.pack(side=tk.RIGHT)

    def _build_progress_section(self, parent: ttk.Frame) -> None:
        """Build the progress and status section."""
        progress_frame = ttk.Frame(parent, style="Card.TFrame", padding=15)
        progress_frame.pack(fill=tk.X)

        # Status label
        self.status_label = ttk.Label(
            progress_frame,
            text="Ready to optimize browsers",
            style="Normal.TLabel",
        )
        self.status_label.pack(anchor=tk.W)

        # Progress bar
        self.progress_bar = ttk.Progressbar(
            progress_frame,
            mode="determinate",
            style="Custom.Horizontal.TProgressbar",
        )
        self.progress_bar.pack(fill=tk.X, pady=(10, 0))

        # Details text
        self.details_text = tk.Text(
            progress_frame,
            height=4,
            font=("Consolas", 9),
            bg=COLORS["surface"],
            fg=COLORS["text"],
            state=tk.DISABLED,
            wrap=tk.WORD,
        )
        self.details_text.pack(fill=tk.X, pady=(10, 0))

    def _build_preview_tab(self, parent: ttk.Frame) -> None:
        """Build the settings preview tab."""
        # Info label
        info_label = ttk.Label(
            parent,
            text="Preview what settings will change before applying optimizations",
            style="Heading.TLabel",
        )
        info_label.pack(anchor=tk.W, pady=(0, 10))

        # Browser selector
        selector_frame = ttk.Frame(parent, style="Card.TFrame", padding=10)
        selector_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(
            selector_frame,
            text="Browser:",
            style="Normal.TLabel",
        ).pack(side=tk.LEFT, padx=(0, 10))

        self.preview_browser_var = tk.StringVar()
        self.preview_browser_combo = ttk.Combobox(
            selector_frame,
            textvariable=self.preview_browser_var,
            state="readonly",
            width=20,
        )
        self.preview_browser_combo.pack(side=tk.LEFT, padx=(0, 10))

        ttk.Label(
            selector_frame,
            text="Profile:",
            style="Normal.TLabel",
        ).pack(side=tk.LEFT, padx=(0, 10))

        self.preview_profile_var = tk.StringVar(value="highest_performance")
        self.preview_profile_combo = ttk.Combobox(
            selector_frame,
            textvariable=self.preview_profile_var,
            values=[
                "highest_performance",
                "balanced",
                "resource_min",
                "enterprise",
                "privacy",
            ],
            state="readonly",
            width=20,
        )
        self.preview_profile_combo.pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(
            selector_frame,
            text="🔍 Preview",
            command=self._show_preview,
        ).pack(side=tk.LEFT)

        # Preview tree
        preview_frame = ttk.Frame(parent, style="Card.TFrame", padding=10)
        preview_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("key", "current_value", "new_value", "change_type")
        self.preview_tree = ttk.Treeview(
            preview_frame,
            columns=columns,
            show="headings",
            style="Custom.Treeview",
        )

        self.preview_tree.heading("key", text="Setting")
        self.preview_tree.heading("current_value", text="Current Value")
        self.preview_tree.heading("new_value", text="New Value")
        self.preview_tree.heading("change_type", text="Type")

        self.preview_tree.column("key", width=250)
        self.preview_tree.column("current_value", width=150)
        self.preview_tree.column("new_value", width=150)
        self.preview_tree.column("change_type", width=100)

        scrollbar = ttk.Scrollbar(
            preview_frame,
            orient=tk.VERTICAL,
            command=self.preview_tree.yview,
        )
        self.preview_tree.configure(yscrollcommand=scrollbar.set)

        self.preview_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Summary label
        self.preview_summary_label = ttk.Label(
            parent,
            text="",
            style="Normal.TLabel",
        )
        self.preview_summary_label.pack(anchor=tk.W, pady=(10, 0))

    def _build_history_tab(self, parent: ttk.Frame) -> None:
        """Build the change history tab."""
        # Info label
        info_label = ttk.Label(
            parent,
            text="View recent optimization changes",
            style="Heading.TLabel",
        )
        info_label.pack(anchor=tk.W, pady=(0, 10))

        # Refresh button
        ttk.Button(
            parent,
            text="🔄 Refresh History",
            command=self._load_history,
        ).pack(anchor=tk.E, pady=(0, 10))

        # History tree
        history_frame = ttk.Frame(parent, style="Card.TFrame", padding=10)
        history_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("timestamp", "profile", "platform", "browsers", "applied")
        self.history_tree = ttk.Treeview(
            history_frame,
            columns=columns,
            show="headings",
            style="Custom.Treeview",
        )

        self.history_tree.heading("timestamp", text="Date/Time")
        self.history_tree.heading("profile", text="Profile")
        self.history_tree.heading("platform", text="Platform")
        self.history_tree.heading("browsers", text="Browsers")
        self.history_tree.heading("applied", text="Applied")

        self.history_tree.column("timestamp", width=150)
        self.history_tree.column("profile", width=150)
        self.history_tree.column("platform", width=100)
        self.history_tree.column("browsers", width=150)
        self.history_tree.column("applied", width=100)

        scrollbar = ttk.Scrollbar(
            history_frame,
            orient=tk.VERTICAL,
            command=self.history_tree.yview,
        )
        self.history_tree.configure(yscrollcommand=scrollbar.set)

        self.history_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Double-click to view details
        self.history_tree.bind("<Double-Button-1>", self._show_history_details)

    def _detect_browsers(self) -> None:
        """Detect installed browsers in a background thread."""
        self._update_status("Detecting browsers...")
        self._set_buttons_enabled(False)

        def detect():
            try:
                from optimize_browsers.core.optimizer import BrowserOptimizer

                optimizer = BrowserOptimizer()
                browsers = optimizer.detect_browsers()
                self.message_queue.put(("browsers_detected", browsers))
            except Exception as e:
                self.message_queue.put(("error", f"Detection failed: {e}"))

        thread = threading.Thread(target=detect, daemon=True)
        thread.start()

    def _apply_optimizations(self) -> None:
        """Apply selected profile to all browsers."""
        if self.is_running:
            return

        profile = self.selected_profile.get()
        dry_run = self.dry_run.get()

        action = "preview" if dry_run else "apply"
        if not dry_run:
            confirm = messagebox.askyesno(
                "Confirm Optimization",
                f"Apply '{profile}' profile to all detected browsers?\n\n"
                "This will modify browser policies.",
            )
            if not confirm:
                return

        self._update_status(
            f"{'Previewing' if dry_run else 'Applying'} {profile} profile..."
        )
        self._set_buttons_enabled(False)
        self.is_running = True
        self.progress_bar["value"] = 0

        def apply():
            try:
                from optimize_browsers.core.optimizer import BrowserOptimizer
                from optimize_browsers.core.profiles import ProfileName

                optimizer = BrowserOptimizer()
                profile_enum = ProfileName(profile)
                summary = optimizer.optimize_all(profile=profile_enum, dry_run=dry_run)
                self.message_queue.put(("optimization_complete", summary))
            except Exception as e:
                self.message_queue.put(("error", f"Optimization failed: {e}"))

        thread = threading.Thread(target=apply, daemon=True)
        thread.start()

    def _reset_policies(self) -> None:
        """Reset all browser policies."""
        if self.is_running:
            return

        confirm = messagebox.askyesno(
            "Confirm Reset",
            "Remove ALL browser policies?\n\n"
            "This will reset browsers to their default settings.",
        )
        if not confirm:
            return

        self._update_status("Resetting policies...")
        self._set_buttons_enabled(False)
        self.is_running = True

        def reset():
            try:
                from optimize_browsers.core.optimizer import BrowserOptimizer

                optimizer = BrowserOptimizer()
                result = optimizer.reset_all()
                self.message_queue.put(("reset_complete", result))
            except Exception as e:
                self.message_queue.put(("error", f"Reset failed: {e}"))

        thread = threading.Thread(target=reset, daemon=True)
        thread.start()

    def _show_status(self) -> None:
        """Show current policy status."""
        self._update_status("Loading status...")
        self._set_buttons_enabled(False)

        def get_status():
            try:
                from optimize_browsers.core.optimizer import BrowserOptimizer

                optimizer = BrowserOptimizer()
                status = optimizer.get_browser_status()
                self.message_queue.put(("status_loaded", status))
            except Exception as e:
                self.message_queue.put(("error", f"Status failed: {e}"))

        thread = threading.Thread(target=get_status, daemon=True)
        thread.start()

    def _process_messages(self) -> None:
        """Process messages from background threads."""
        try:
            while True:
                msg_type, data = self.message_queue.get_nowait()
                self._handle_message(msg_type, data)
        except queue.Empty:
            pass

        # Schedule next check
        self.root.after(100, self._process_messages)

    def _handle_message(self, msg_type: str, data: Any) -> None:
        """Handle a message from a background thread."""
        if msg_type == "browsers_detected":
            self._on_browsers_detected(data)
        elif msg_type == "optimization_complete":
            self._on_optimization_complete(data)
        elif msg_type == "reset_complete":
            self._on_reset_complete(data)
        elif msg_type == "status_loaded":
            self._on_status_loaded(data)
        elif msg_type == "error":
            self._on_error(data)

    def _on_browsers_detected(self, browsers: list) -> None:
        """Handle browser detection completion."""
        self.detected_browsers = browsers

        # Clear and populate treeview
        for item in self.browser_tree.get_children():
            self.browser_tree.delete(item)

        for browser in browsers:
            status = "🟢 Ready" if not browser.is_running else "🟡 Running"
            policies = "✓ Yes" if browser.has_policies else "✗ No"
            self.browser_tree.insert(
                "",
                tk.END,
                values=(
                    browser.display_name,
                    browser.version or "Unknown",
                    status,
                    policies,
                ),
            )

        # Update preview browser dropdown
        browser_names = [b.name.value for b in browsers]
        self.preview_browser_combo["values"] = browser_names
        if browser_names:
            self.preview_browser_var.set(browser_names[0])

        count = len(browsers)
        self._update_status(f"Found {count} browser{'s' if count != 1 else ''}")
        self._set_buttons_enabled(True)

    def _on_optimization_complete(self, summary: "OptimizationSummary") -> None:
        """Handle optimization completion."""
        self.is_running = False
        self.progress_bar["value"] = 100

        # Save history (if not dry run)
        if not summary.dry_run:
            try:
                from optimize_browsers.core.optimizer import BrowserOptimizer

                optimizer = BrowserOptimizer()
                optimizer.save_change_history(summary)
            except Exception:
                pass  # Silently fail if history save fails

        # Update details
        details = []
        details.append(f"Profile: {summary.profile}")
        details.append(f"Browsers: {summary.total_browsers}")
        details.append(f"Applied: {summary.total_applied}")
        details.append(f"Skipped: {summary.total_skipped}")
        if summary.dry_run:
            details.append("\n[DRY RUN - No changes made]")

        self._update_details("\n".join(details))

        status = "Preview complete" if summary.dry_run else "Optimization complete"
        self._update_status(f"✓ {status}: {summary.total_applied} changes applied")
        self._set_buttons_enabled(True)

        # Refresh browser list and history
        self.root.after(500, self._detect_browsers)
        if not summary.dry_run:
            self.root.after(1000, self._load_history)

    def _on_reset_complete(self, result: Any) -> None:
        """Handle reset completion."""
        self.is_running = False
        self.progress_bar["value"] = 100
        self._update_status("✓ Policies reset successfully")
        self._set_buttons_enabled(True)

        # Refresh browser list
        self.root.after(500, self._detect_browsers)

    def _on_status_loaded(self, status: dict) -> None:
        """Handle status loading completion."""
        details = []
        for browser, info in status.items():
            details.append(f"[{info['display_name']}]")
            policy_count = len(info.get("policies", {}))
            details.append(f"  Policies: {policy_count}")
            details.append(f"  Level: {info.get('current_level', 'unknown')}")

        self._update_details("\n".join(details))
        self._update_status("Status loaded")
        self._set_buttons_enabled(True)

    def _on_error(self, error: str) -> None:
        """Handle an error."""
        self.is_running = False
        self._update_status(f"✗ Error: {error}")
        self._update_details(f"Error details:\n{error}")
        self._set_buttons_enabled(True)
        messagebox.showerror("Error", error)

    def _update_status(self, message: str) -> None:
        """Update the status label."""
        self.status_label.configure(text=message)

    def _update_details(self, text: str) -> None:
        """Update the details text area."""
        self.details_text.configure(state=tk.NORMAL)
        self.details_text.delete("1.0", tk.END)
        self.details_text.insert("1.0", text)
        self.details_text.configure(state=tk.DISABLED)

    def _set_buttons_enabled(self, enabled: bool) -> None:
        """Enable or disable action buttons."""
        state = "normal" if enabled else "disabled"
        self.apply_button.configure(state=state)
        self.reset_button.configure(state=state)

    def _show_preview(self) -> None:
        """Show settings preview for selected browser and profile."""
        browser = self.preview_browser_var.get()
        profile = self.preview_profile_var.get()

        if not browser:
            messagebox.showwarning("No Browser", "Please select a browser to preview")
            return

        try:
            from optimize_browsers.config.models import BrowserName
            from optimize_browsers.core.optimizer import BrowserOptimizer

            # Clear existing items
            for item in self.preview_tree.get_children():
                self.preview_tree.delete(item)

            optimizer = BrowserOptimizer()
            browser_enum = BrowserName(browser)
            preview = optimizer.get_settings_preview(profile, browser_enum)

            # Populate tree
            for change in preview["changes"]:
                change_type = "NEW" if change["is_new"] else "UPDATE"
                current = (
                    str(change["current_value"])
                    if change["current_value"] is not None
                    else "(not set)"
                )
                new_val = str(change["new_value"])

                self.preview_tree.insert(
                    "",
                    tk.END,
                    values=(change["key"], current, new_val, change_type),
                    tags=(change_type,),
                )

            # Configure tag colors
            self.preview_tree.tag_configure("NEW", foreground=COLORS["success"])
            self.preview_tree.tag_configure("UPDATE", foreground=COLORS["info"])

            # Update summary
            total = preview["total_changes"]
            unchanged = preview["unchanged_count"]
            summary = f"Total changes: {total} | Unchanged: {unchanged} | Profile: {preview['profile_display_name']}"
            self.preview_summary_label.configure(text=summary)

        except Exception as e:
            messagebox.showerror("Preview Error", f"Failed to generate preview:\n{e}")

    def _load_history(self) -> None:
        """Load and display change history."""
        try:
            from optimize_browsers.core.optimizer import BrowserOptimizer

            # Clear existing items
            for item in self.history_tree.get_children():
                self.history_tree.delete(item)

            optimizer = BrowserOptimizer()
            history = optimizer.get_recent_history(limit=20)

            for entry in history:
                timestamp = entry["timestamp"][:19].replace("T", " ")  # Format datetime
                profile = entry["profile"]
                platform = entry["platform"]
                browsers = ", ".join([b["browser"] for b in entry["browsers"]])
                applied = sum(b["applied_count"] for b in entry["browsers"])

                self.history_tree.insert(
                    "",
                    tk.END,
                    values=(timestamp, profile, platform, browsers, applied),
                    tags=(entry["file_path"],),
                )

        except Exception as e:
            messagebox.showerror("History Error", f"Failed to load history:\n{e}")

    def _show_history_details(self, event) -> None:
        """Show details for selected history entry."""
        selection = self.history_tree.selection()
        if not selection:
            return

        try:
            from optimize_browsers.core.optimizer import BrowserOptimizer

            # Get file path from tags
            item = self.history_tree.item(selection[0])
            file_path = item["tags"][0] if item["tags"] else None

            if not file_path:
                return

            optimizer = BrowserOptimizer()
            history = optimizer.load_change_history(file_path)

            # Build details message
            details = [
                f"Timestamp: {history['timestamp']}",
                f"Profile: {history['profile']}",
                f"Platform: {history['platform']}",
                f"Privilege: {history['privilege_level']}",
                f"Dry Run: {history['dry_run']}",
                "",
                "Browsers:",
            ]

            for browser_data in history["browsers"]:
                details.append(f"\n  [{browser_data['display_name']}]")
                details.append(f"    Applied: {browser_data['applied_count']}")
                details.append(f"    Skipped: {browser_data['skipped_count']}")

                if browser_data.get("updated_settings"):
                    details.append(f"    Updated settings:")
                    for setting in browser_data["updated_settings"][:5]:  # Show first 5
                        details.append(
                            f"      • {setting['key']}: {setting['previous_value']} → {setting['value']}"
                        )

            messagebox.showinfo("Change History Details", "\n".join(details))

        except Exception as e:
            messagebox.showerror("Details Error", f"Failed to load details:\n{e}")

    def run(self) -> None:
        """Run the GUI application."""
        self.root.mainloop()


def run_desktop_gui() -> None:
    """Launch the desktop GUI application."""
    app = OptimizeBrowsersGUI()
    app.run()


if __name__ == "__main__":
    run_desktop_gui()
