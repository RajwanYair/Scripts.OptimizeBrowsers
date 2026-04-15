"""
Web GUI for Optimize-Browsers using FastAPI.

Provides a browser-based interface for browser optimization
with REST API endpoints and a responsive HTML frontend.
Uses modern web technologies (Bootstrap, htmx) for real-time updates.
"""

from __future__ import annotations

import asyncio
import json
import logging
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

try:
    from fastapi import FastAPI, HTTPException, Request
    from fastapi.responses import HTMLResponse, JSONResponse
    from fastapi.staticfiles import StaticFiles
    from pydantic import BaseModel

    FASTAPI_AVAILABLE = True
except ImportError:
    FASTAPI_AVAILABLE = False

# Logging
logger = logging.getLogger(__name__)


# --- Pydantic Models ---


class OptimizeRequest(BaseModel):
    """Request model for optimization."""

    profile: str = "highest_performance"
    dry_run: bool = False
    browsers: list[str] | None = None  # None means all browsers


class ResetRequest(BaseModel):
    """Request model for reset."""

    browsers: list[str] | None = None  # None means all browsers


class StatusResponse(BaseModel):
    """Response model for status endpoint."""

    platform: str
    privilege_level: str
    is_admin: bool
    browsers: list[dict[str, Any]]
    version: str


class OptimizeResponse(BaseModel):
    """Response model for optimization result."""

    success: bool
    profile: str
    dry_run: bool
    total_browsers: int
    total_applied: int
    total_skipped: int
    total_failed: int
    browsers: list[dict[str, Any]]
    message: str


class ProfileInfo(BaseModel):
    """Profile information model."""

    name: str
    display_name: str
    description: str
    settings_count: int


# --- HTML Template ---

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en" data-bs-theme="light">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Optimize-Browsers - Web Dashboard</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.2/font/bootstrap-icons.min.css" rel="stylesheet">
    <style>
        :root {
            --pastel-blue: #7EB8DA;
            --pastel-green: #9CD8AC;
            --pastel-yellow: #F5D89A;
            --pastel-red: #E8A0A0;
            --pastel-purple: #B8A9C9;
        }
        body {
            background-color: #F8F9FA;
            font-family: 'Segoe UI', system-ui, sans-serif;
        }
        .navbar {
            background: linear-gradient(135deg, var(--pastel-blue) 0%, var(--pastel-purple) 100%);
        }
        .card {
            border: none;
            box-shadow: 0 2px 8px rgba(0,0,0,0.05);
            border-radius: 12px;
        }
        .card-header {
            background-color: transparent;
            border-bottom: 1px solid #eee;
            font-weight: 600;
        }
        .btn-primary {
            background-color: var(--pastel-blue);
            border-color: var(--pastel-blue);
        }
        .btn-primary:hover {
            background-color: #6BA8CA;
            border-color: #6BA8CA;
        }
        .btn-success {
            background-color: var(--pastel-green);
            border-color: var(--pastel-green);
        }
        .btn-warning {
            background-color: var(--pastel-yellow);
            border-color: var(--pastel-yellow);
            color: #333;
        }
        .btn-danger {
            background-color: var(--pastel-red);
            border-color: var(--pastel-red);
        }
        .profile-card {
            cursor: pointer;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        .profile-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        }
        .profile-card.selected {
            border: 2px solid var(--pastel-blue);
            background-color: #f0f8ff;
        }
        .browser-badge {
            font-size: 0.85rem;
            padding: 0.4rem 0.8rem;
            border-radius: 20px;
        }
        .status-indicator {
            width: 10px;
            height: 10px;
            border-radius: 50%;
            display: inline-block;
            margin-right: 8px;
        }
        .status-ready { background-color: var(--pastel-green); }
        .status-running { background-color: var(--pastel-yellow); }
        .status-error { background-color: var(--pastel-red); }
        .log-output {
            font-family: 'Consolas', 'Monaco', monospace;
            font-size: 0.85rem;
            background-color: #1e1e1e;
            color: #d4d4d4;
            padding: 1rem;
            border-radius: 8px;
            max-height: 300px;
            overflow-y: auto;
        }
        .toast-container {
            position: fixed;
            top: 20px;
            right: 20px;
            z-index: 1050;
        }
    </style>
</head>
<body>
    <!-- Navbar -->
    <nav class="navbar navbar-expand-lg navbar-dark mb-4">
        <div class="container">
            <a class="navbar-brand" href="/">
                <i class="bi bi-globe2 me-2"></i>
                Optimize-Browsers
            </a>
            <span class="navbar-text text-white">
                <span id="platform-info">Loading...</span>
            </span>
        </div>
    </nav>

    <!-- Main Content -->
    <div class="container">
        <div class="row">
            <!-- Left Column: Browsers & Profiles -->
            <div class="col-lg-8">
                <!-- Browsers Card -->
                <div class="card mb-4">
                    <div class="card-header d-flex justify-content-between align-items-center">
                        <span><i class="bi bi-browser-chrome me-2"></i>Detected Browsers</span>
                        <button class="btn btn-sm btn-outline-secondary" onclick="loadStatus()">
                            <i class="bi bi-arrow-clockwise"></i> Refresh
                        </button>
                    </div>
                    <div class="card-body">
                        <div id="browser-list" class="row g-3">
                            <div class="col-12 text-center text-muted">
                                <div class="spinner-border spinner-border-sm me-2"></div>
                                Loading browsers...
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Profiles Card -->
                <div class="card mb-4">
                    <div class="card-header">
                        <i class="bi bi-sliders me-2"></i>Optimization Profiles
                    </div>
                    <div class="card-body">
                        <div id="profile-list" class="row g-3">
                            <!-- Profiles loaded dynamically -->
                        </div>
                    </div>
                </div>
            </div>

            <!-- Right Column: Actions & Log -->
            <div class="col-lg-4">
                <!-- Actions Card -->
                <div class="card mb-4">
                    <div class="card-header">
                        <i class="bi bi-lightning-charge me-2"></i>Actions
                    </div>
                    <div class="card-body">
                        <div class="form-check mb-3">
                            <input class="form-check-input" type="checkbox" id="dry-run-check">
                            <label class="form-check-label" for="dry-run-check">
                                <i class="bi bi-eye me-1"></i>Dry Run (preview only)
                            </label>
                        </div>
                        <div class="d-grid gap-2">
                            <button class="btn btn-primary btn-lg" onclick="applyOptimizations()">
                                <i class="bi bi-rocket-takeoff me-2"></i>Apply Optimizations
                            </button>
                            <button class="btn btn-warning" onclick="resetPolicies()">
                                <i class="bi bi-arrow-counterclockwise me-2"></i>Reset Policies
                            </button>
                        </div>
                    </div>
                </div>

                <!-- Status Card -->
                <div class="card mb-4">
                    <div class="card-header">
                        <i class="bi bi-info-circle me-2"></i>System Status
                    </div>
                    <div class="card-body">
                        <div id="system-status">
                            <p class="mb-2">
                                <strong>Platform:</strong>
                                <span id="status-platform">-</span>
                            </p>
                            <p class="mb-2">
                                <strong>Privilege Level:</strong>
                                <span id="status-privilege">-</span>
                            </p>
                            <p class="mb-0">
                                <strong>Admin Access:</strong>
                                <span id="status-admin">-</span>
                            </p>
                        </div>
                    </div>
                </div>

                <!-- Log Output Card -->
                <div class="card">
                    <div class="card-header d-flex justify-content-between align-items-center">
                        <span><i class="bi bi-terminal me-2"></i>Output Log</span>
                        <button class="btn btn-sm btn-outline-secondary" onclick="clearLog()">
                            Clear
                        </button>
                    </div>
                    <div class="card-body p-0">
                        <div id="log-output" class="log-output">
                            <div class="text-muted">Ready...</div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <!-- Toast Container -->
    <div class="toast-container" id="toast-container"></div>

    <!-- Scripts -->
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        // State
        let selectedProfile = 'highest_performance';
        let browsers = [];
        
        // Initialize
        document.addEventListener('DOMContentLoaded', () => {
            loadStatus();
            loadProfiles();
        });
        
        // Load system status and browsers
        async function loadStatus() {
            try {
                const response = await fetch('/api/status');
                const data = await response.json();
                
                // Update platform info
                document.getElementById('platform-info').textContent = 
                    `v${data.version} | ${data.platform}`;
                document.getElementById('status-platform').textContent = data.platform;
                document.getElementById('status-privilege').textContent = data.privilege_level;
                document.getElementById('status-admin').innerHTML = data.is_admin 
                    ? '<span class="badge bg-success">Yes</span>'
                    : '<span class="badge bg-warning text-dark">No (User Level)</span>';
                
                // Update browser list
                browsers = data.browsers;
                renderBrowsers(browsers);
                
                logMessage('System status loaded', 'info');
            } catch (error) {
                logMessage(`Error loading status: ${error.message}`, 'error');
            }
        }
        
        // Render browser cards
        function renderBrowsers(browsers) {
            const container = document.getElementById('browser-list');
            if (browsers.length === 0) {
                container.innerHTML = `
                    <div class="col-12 text-center text-muted">
                        <i class="bi bi-exclamation-circle me-2"></i>
                        No browsers detected
                    </div>
                `;
                return;
            }
            
            container.innerHTML = browsers.map(b => `
                <div class="col-md-6">
                    <div class="card h-100">
                        <div class="card-body py-2">
                            <div class="d-flex align-items-center">
                                <span class="status-indicator ${b.is_running ? 'status-running' : 'status-ready'}"></span>
                                <strong>${b.display_name}</strong>
                            </div>
                            <small class="text-muted">
                                ${b.version || 'Unknown version'}
                                ${b.has_policies ? '| <span class="text-success">Has policies</span>' : ''}
                            </small>
                        </div>
                    </div>
                </div>
            `).join('');
        }
        
        // Load profiles
        async function loadProfiles() {
            try {
                const response = await fetch('/api/profiles');
                const profiles = await response.json();
                renderProfiles(profiles);
            } catch (error) {
                logMessage(`Error loading profiles: ${error.message}`, 'error');
            }
        }
        
        // Render profile cards
        function renderProfiles(profiles) {
            const container = document.getElementById('profile-list');
            const icons = {
                'highest_performance': 'bi-lightning-charge-fill',
                'balanced': 'bi-speedometer2',
                'resource_min': 'bi-battery-half',
                'enterprise': 'bi-building',
                'privacy': 'bi-shield-lock-fill'
            };
            
            container.innerHTML = profiles.map(p => `
                <div class="col-md-6">
                    <div class="card profile-card ${selectedProfile === p.name ? 'selected' : ''}" 
                         onclick="selectProfile('${p.name}')">
                        <div class="card-body py-3">
                            <h6 class="mb-1">
                                <i class="bi ${icons[p.name] || 'bi-gear'} me-2"></i>
                                ${p.display_name}
                            </h6>
                            <small class="text-muted">${p.description}</small>
                            <div class="mt-2">
                                <span class="badge bg-secondary">${p.settings_count} settings</span>
                            </div>
                        </div>
                    </div>
                </div>
            `).join('');
        }
        
        // Select a profile
        function selectProfile(profile) {
            selectedProfile = profile;
            document.querySelectorAll('.profile-card').forEach(card => {
                card.classList.remove('selected');
            });
            event.currentTarget.classList.add('selected');
            logMessage(`Selected profile: ${profile}`, 'info');
        }
        
        // Apply optimizations
        async function applyOptimizations() {
            const dryRun = document.getElementById('dry-run-check').checked;
            
            if (!dryRun && !confirm(`Apply '${selectedProfile}' profile to all browsers?`)) {
                return;
            }
            
            try {
                logMessage(`${dryRun ? 'Previewing' : 'Applying'} ${selectedProfile} profile...`, 'info');
                
                const response = await fetch('/api/optimize', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        profile: selectedProfile,
                        dry_run: dryRun
                    })
                });
                
                const result = await response.json();
                
                if (result.success) {
                    logMessage(`✓ ${result.message}`, 'success');
                    logMessage(`  Applied: ${result.total_applied}, Skipped: ${result.total_skipped}`, 'info');
                    showToast('Success', result.message, 'success');
                } else {
                    logMessage(`✗ ${result.message}`, 'error');
                    showToast('Error', result.message, 'danger');
                }
                
                // Refresh status
                await loadStatus();
            } catch (error) {
                logMessage(`Error: ${error.message}`, 'error');
                showToast('Error', error.message, 'danger');
            }
        }
        
        // Reset policies
        async function resetPolicies() {
            if (!confirm('Reset ALL browser policies?')) {
                return;
            }
            
            try {
                logMessage('Resetting policies...', 'info');
                
                const response = await fetch('/api/reset', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({})
                });
                
                const result = await response.json();
                
                if (result.success) {
                    logMessage('✓ Policies reset successfully', 'success');
                    showToast('Success', 'Policies reset successfully', 'success');
                } else {
                    logMessage(`✗ ${result.message}`, 'error');
                    showToast('Error', result.message, 'danger');
                }
                
                // Refresh status
                await loadStatus();
            } catch (error) {
                logMessage(`Error: ${error.message}`, 'error');
                showToast('Error', error.message, 'danger');
            }
        }
        
        // Log message
        function logMessage(message, type = 'info') {
            const log = document.getElementById('log-output');
            const timestamp = new Date().toLocaleTimeString();
            const colors = {
                'info': '#7EB8DA',
                'success': '#9CD8AC',
                'warning': '#F5D89A',
                'error': '#E8A0A0'
            };
            
            log.innerHTML += `
                <div style="color: ${colors[type] || '#d4d4d4'}">
                    <span style="color: #888">[${timestamp}]</span> ${message}
                </div>
            `;
            log.scrollTop = log.scrollHeight;
        }
        
        // Clear log
        function clearLog() {
            document.getElementById('log-output').innerHTML = 
                '<div class="text-muted">Log cleared...</div>';
        }
        
        // Show toast notification
        function showToast(title, message, type = 'info') {
            const container = document.getElementById('toast-container');
            const toastId = `toast-${Date.now()}`;
            const bgClass = {
                'success': 'bg-success',
                'danger': 'bg-danger',
                'warning': 'bg-warning text-dark',
                'info': 'bg-info'
            }[type] || 'bg-secondary';
            
            container.innerHTML += `
                <div id="${toastId}" class="toast ${bgClass} text-white" role="alert">
                    <div class="toast-header ${bgClass} text-white">
                        <strong class="me-auto">${title}</strong>
                        <button type="button" class="btn-close btn-close-white" data-bs-dismiss="toast"></button>
                    </div>
                    <div class="toast-body">${message}</div>
                </div>
            `;
            
            const toast = new bootstrap.Toast(document.getElementById(toastId));
            toast.show();
        }
    </script>
</body>
</html>
"""


# --- FastAPI Application ---


def create_app() -> "FastAPI":
    """Create and configure the FastAPI application."""
    if not FASTAPI_AVAILABLE:
        raise ImportError(
            "FastAPI is not installed. Install with: pip install fastapi uvicorn"
        )

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        """Application lifespan handler."""
        logger.info("Optimize-Browsers Web GUI starting...")
        yield
        logger.info("Optimize-Browsers Web GUI shutting down...")

    app = FastAPI(
        title="Optimize-Browsers Web API",
        description="Cross-platform browser optimization REST API",
        version="2.3.0",
        lifespan=lifespan,
    )

    # --- Routes ---

    @app.get("/", response_class=HTMLResponse)
    async def root():
        """Serve the main web interface."""
        return HTMLResponse(content=HTML_TEMPLATE)

    @app.get("/api/status", response_model=StatusResponse)
    async def get_status():
        """Get system status and detected browsers."""
        try:
            from optimize_browsers import __version__
            from optimize_browsers.core.optimizer import BrowserOptimizer

            optimizer = BrowserOptimizer()
            browsers = optimizer.detect_browsers()

            return StatusResponse(
                platform=optimizer.platform,
                privilege_level=optimizer.privilege_level.value,
                is_admin=optimizer.is_admin(),
                browsers=[
                    {
                        "name": b.name.value,
                        "display_name": b.display_name,
                        "version": b.version,
                        "is_running": b.is_running,
                        "has_policies": b.has_policies,
                    }
                    for b in browsers
                ],
                version=__version__,
            )
        except Exception as e:
            logger.error(f"Status error: {e}")
            raise HTTPException(status_code=500, detail=str(e))

    @app.get("/api/profiles", response_model=list[ProfileInfo])
    async def get_profiles():
        """Get available optimization profiles."""
        try:
            from optimize_browsers.core.profiles import list_profiles

            profiles = list_profiles()
            result = []

            display_names = {
                "highest_performance": "Highest Performance",
                "balanced": "Balanced",
                "resource_min": "Resource Minimum",
                "enterprise": "Enterprise",
                "privacy": "Privacy",
            }

            descriptions = {
                "highest_performance": "Maximum speed with hardware acceleration",
                "balanced": "Good performance with reasonable resource usage",
                "resource_min": "Minimal resource usage for older hardware",
                "enterprise": "Security-focused with compliance settings",
                "privacy": "Maximum privacy with WebRTC leak prevention",
            }

            for profile in profiles:
                result.append(
                    ProfileInfo(
                        name=profile.name.value,
                        display_name=display_names.get(
                            profile.name.value, profile.name.value
                        ),
                        description=descriptions.get(profile.name.value, ""),
                        settings_count=len(profile.settings),
                    )
                )

            return result
        except Exception as e:
            logger.error(f"Profiles error: {e}")
            raise HTTPException(status_code=500, detail=str(e))

    @app.post("/api/optimize", response_model=OptimizeResponse)
    async def optimize(request: OptimizeRequest):
        """Apply optimization profile."""
        try:
            from optimize_browsers.core.optimizer import BrowserOptimizer
            from optimize_browsers.core.profiles import ProfileName

            optimizer = BrowserOptimizer()
            profile_enum = ProfileName(request.profile)

            # Run in thread pool to not block
            loop = asyncio.get_event_loop()
            summary = await loop.run_in_executor(
                None,
                lambda: optimizer.optimize_all(
                    profile=profile_enum,
                    dry_run=request.dry_run,
                ),
            )

            action = "previewed" if request.dry_run else "applied"
            message = f"Successfully {action} {summary.total_applied} settings"

            return OptimizeResponse(
                success=summary.all_successful,
                profile=request.profile,
                dry_run=request.dry_run,
                total_browsers=summary.total_browsers,
                total_applied=summary.total_applied,
                total_skipped=summary.total_skipped,
                total_failed=summary.total_failed,
                browsers=[
                    {
                        "browser": r.browser.value,
                        "display_name": r.display_name,
                        "applied": r.applied_count,
                        "skipped": r.skipped_count,
                        "success": r.success,
                    }
                    for r in summary.results
                ],
                message=message,
            )
        except Exception as e:
            logger.error(f"Optimize error: {e}")
            return OptimizeResponse(
                success=False,
                profile=request.profile,
                dry_run=request.dry_run,
                total_browsers=0,
                total_applied=0,
                total_skipped=0,
                total_failed=0,
                browsers=[],
                message=str(e),
            )

    @app.post("/api/reset")
    async def reset(request: ResetRequest):
        """Reset browser policies."""
        try:
            from optimize_browsers.core.optimizer import BrowserOptimizer

            optimizer = BrowserOptimizer()

            # Run in thread pool
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                optimizer.reset_all,
            )

            return {
                "success": True,
                "message": "Policies reset successfully",
                "result": result,
            }
        except Exception as e:
            logger.error(f"Reset error: {e}")
            return {
                "success": False,
                "message": str(e),
            }

    @app.get("/api/preview/{browser}/{profile}")
    async def get_preview(browser: str, profile: str):
        """
        Get settings preview for a browser and profile.

        Args:
            browser: Browser name (edge, chrome, firefox, etc.)
            profile: Profile name (highest_performance, balanced, etc.)

        Returns:
            Preview of settings that will change
        """
        try:
            from optimize_browsers.config.models import BrowserName
            from optimize_browsers.core.optimizer import BrowserOptimizer

            optimizer = BrowserOptimizer()
            browser_enum = BrowserName(browser)
            preview = optimizer.get_settings_preview(profile, browser_enum)

            return JSONResponse(content=preview)

        except ValueError as e:
            raise HTTPException(
                status_code=400, detail=f"Invalid browser or profile: {e}"
            )
        except Exception as e:
            logger.error(f"Preview error: {e}")
            raise HTTPException(status_code=500, detail=str(e))

    @app.get("/api/preview-all/{profile}")
    async def get_preview_all(profile: str):
        """
        Get settings preview for all browsers and a profile.

        Args:
            profile: Profile name (highest_performance, balanced, etc.)

        Returns:
            Preview of settings for all detected browsers
        """
        try:
            from optimize_browsers.core.optimizer import BrowserOptimizer

            optimizer = BrowserOptimizer()
            previews = optimizer.get_all_settings_preview(profile)

            # Convert BrowserName enum keys to strings for JSON
            result = {browser.value: data for browser, data in previews.items()}

            return JSONResponse(content=result)

        except ValueError as e:
            raise HTTPException(status_code=400, detail=f"Invalid profile: {e}")
        except Exception as e:
            logger.error(f"Preview error: {e}")
            raise HTTPException(status_code=500, detail=str(e))

    @app.get("/api/history")
    async def get_history(limit: int = 20):
        """
        Get recent change history.

        Args:
            limit: Maximum number of entries to return (default: 20)

        Returns:
            List of recent optimization changes
        """
        try:
            from optimize_browsers.core.optimizer import BrowserOptimizer

            optimizer = BrowserOptimizer()
            history = optimizer.get_recent_history(limit=limit)

            return JSONResponse(content={"history": history, "count": len(history)})

        except Exception as e:
            logger.error(f"History error: {e}")
            raise HTTPException(status_code=500, detail=str(e))

    @app.get("/api/health")
    async def health():
        """Health check endpoint."""
        return {"status": "healthy", "service": "optimize-browsers-web"}

    return app


def run_web_gui(host: str = "127.0.0.1", port: int = 8080) -> None:
    """
    Launch the web GUI server.

    Args:
        host: Host to bind to (default: localhost)
        port: Port to bind to (default: 8080)
    """
    if not FASTAPI_AVAILABLE:
        print("Error: FastAPI is not installed.")
        print("Install with: pip install fastapi uvicorn")
        return

    try:
        import uvicorn
    except ImportError:
        print("Error: uvicorn is not installed.")
        print("Install with: pip install uvicorn")
        return

    app = create_app()

    print(f"Starting Optimize-Browsers Web GUI at http://{host}:{port}")
    print("Press Ctrl+C to stop the server")

    uvicorn.run(app, host=host, port=port, log_level="info")


if __name__ == "__main__":
    run_web_gui()
