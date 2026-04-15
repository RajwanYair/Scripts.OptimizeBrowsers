# Roadmap

This document outlines planned features and enhancements for the Optimize-Browsers project.

## Current Version: 2.4.0

### Recently Completed (v2.4.0)

- ✅ Dual-level policy deployment (Admin/User)
- ✅ Auto-privilege detection with graceful fallback
- ✅ Enhanced verbose output with change tracking
- ✅ Previous vs new value comparison
- ✅ Skip reason reporting
- ✅ Pip package auto-installation with fallback
- ✅ Comprehensive unit test coverage (140 tests)
- ✅ Pastel color theme for eye-friendly CLI output
- ✅ WebRTC IP Leak Prevention (new Privacy profile)
- ✅ VS Code shell integration settings
- ✅ Desktop GUI (Tkinter) with profile selection
- ✅ Web Dashboard (FastAPI) with REST API

---

## Short-Term (v2.4.1) - Q1 2026

### Browser Enhancements

- [x] **WebRTC IP Leak Prevention** ✅
  - Added policies to control WebRTC IP exposure
  - Browsers: Chrome, Edge, Firefox, Brave
  - New "privacy" profile with comprehensive protection
  
- [x] **Extension Management** ✅
  - Allowlist/blocklist extension controls
  - Force-install extensions via policy
  - Block all extensions except allowlisted
  - New "extension_security" profile
  - CLI flags: --force-install, --block-extensions, --allow-extensions, --block-all-extensions
  - Comprehensive documentation and tests (19 tests)
  
- [x] **Additional Firefox Settings** ✅
  - WebRender GPU acceleration (gfx.webrender.*)
  - Connection pooling (network.http.max-connections)
  - Cache size controls (browser.cache.*)
  - Hardware acceleration (layers.acceleration.*)
  - Process management (dom.ipc.processCount)
  - All 5 Firefox profiles enhanced
  - Comprehensive documentation (FIREFOX_ADVANCED_SETTINGS.md)

### Performance Features

- [x] **Benchmark Mode** ✅
  - Automated benchmark execution with Selenium WebDriver
  - Support for Speedometer 3.0, JetStream 2.1, Basemark Web 3.0
  - Before/after comparison with improvement statistics
  - JSON result persistence for historical tracking
  - CLI integration with `benchmark` command
  - Comprehensive documentation and 20 tests

- [ ] **Memory Usage Tracking**
  - Monitor memory before/after optimization
  - Report memory savings
  - Integration with benchmark results

### Testing & Quality

- [ ] **Enhanced Test Coverage**
  - Goal: Increase coverage from 61% to 85%+
  - Add tests for platform-specific code (Linux, macOS, Windows)
  - Add tests for GUI modules (desktop and web)
  - Add tests for CLI command variations
  - Add integration tests for end-to-end workflows

### GUI Enhancements

- [ ] **Settings Preview Feature**
  - Show which settings will change per profile
  - Display before/after values for each setting
  - Add preview tab in desktop GUI
  - Add preview endpoint in web API
  - Show applied changes after optimization completes

- [ ] **Enhanced Desktop GUI (Tkinter)**
  - Settings preview before applying
  - Real-time diff display of changes
  - History of applied optimizations
  - Export/import configurations

- [ ] **Enhanced Web GUI (FastAPI)**
  - Settings preview API endpoint
  - Real-time progress updates via WebSocket
  - Historical optimization tracking
  - Multi-browser comparison view

### CLI Enhancements

- [x] **Desktop GUI** ✅ (Tkinter)
  - Profile selection with descriptions
  - Browser detection display
  - Dry-run preview mode
  - Real-time progress tracking
  
- [x] **Web Dashboard** ✅ (FastAPI)
  - REST API for automation
  - Responsive HTML frontend
  - Real-time status updates

- [x] **Configuration File Support** ✅
  - YAML config file for custom settings
  - Profile inheritance and overrides
  - Site-specific exceptions
  - Browser-specific settings

- [ ] **Interactive Mode**
  - TUI (Terminal User Interface) with prompts
  - Profile selection wizard
  - Browser selection with checkboxes

---

## Medium-Term (v2.4.0) - Q2 2026

### Enterprise Features

- [ ] **Proxy Configuration**
  - System proxy settings via policy
  - PAC file support
  - Per-browser proxy settings

- [ ] **Certificate Management**
  - Certificate pinning policies
  - Custom CA certificate installation
  - Certificate transparency enforcement

- [ ] **Download Restrictions**
  - Control download types
  - Restrict download locations
  - Block dangerous file types

- [ ] **Print Prevention**
  - Disable printing for sensitive environments
  - Print audit logging

### Platform Enhancements

- [ ] **Group Policy Templates**
  - Generate ADMX/ADML files for Windows
  - Intune-compatible JSON policies
  - Jamf-compatible profiles for macOS

- [ ] **Backup & Restore**
  - Export current policy state
  - Restore previous configurations
  - Policy comparison tool

### Monitoring

- [ ] **Policy Compliance Reporting**
  - Check if policies are applied correctly
  - Report conflicts with MDM/GPO
  - Drift detection from baseline

---

## Long-Term (v3.0.0) - 2026

### Major Features

- [ ] **Web Dashboard**
  - Browser-based management interface
  - Real-time status monitoring
  - Remote policy deployment

- [ ] **Multi-Machine Deployment**
  - SSH-based remote execution
  - Parallel deployment to multiple hosts
  - Deployment status tracking

- [ ] **Policy Versioning**
  - Git-like version control for policies
  - Rollback capabilities
  - Change history and audit log

### Integration

- [ ] **MDM Integration**
  - Microsoft Intune connector
  - Jamf Pro integration
  - VMware Workspace ONE support

- [ ] **CI/CD Pipeline Support**
  - GitHub Actions integration
  - Azure DevOps tasks
  - Jenkins plugin

### Security

- [ ] **Security Hardening Profile**
  - CIS Benchmark compliance
  - NIST recommendations
  - Zero-trust browser configuration

- [ ] **Vulnerability Scanning**
  - Check for known vulnerable browser versions
  - Extension security analysis
  - Policy security audit

---

## Community Requests

### Feature Requests (Open)

| Feature | Priority | Votes |
|---------|----------|-------|
| Brave Shields granular control | Medium | - |
| Opera GX gaming mode settings | Low | - |
| Vivaldi tab stacking policies | Low | - |
| Firefox containers support | Medium | - |
| Arc spaces/profiles | Low | - |

### Browser Support Requests

| Browser | Platform | Status |
|---------|----------|--------|
| Thorium | All | Planned |
| Ungoogled Chromium | All | Planned |
| LibreWolf | All | Planned |
| Floorp | All | Investigating |
| Mullvad Browser | All | Investigating |

---

## Contributing

We welcome contributions! Here's how to help:

1. **Feature Development**
   - Pick an item from the roadmap
   - Open an issue to discuss approach
   - Submit a PR with tests

2. **Documentation**
   - Improve existing docs
   - Add browser-specific guides
   - Translate to other languages

3. **Testing**
   - Test on different platforms
   - Report browser version compatibility
   - Add test cases

4. **Research**
   - Document new browser policies
   - Find equivalent cross-browser settings
   - Performance benchmarking

---

## Version History

| Version | Date | Highlights |
|---------|------|------------|
| 2.4.0 | Jan 2026 | Desktop GUI, Web Dashboard, Privacy profile |
| 2.3.0 | Jan 2026 | WebRTC protection, pastel theme |
| 2.2.0 | Jan 2026 | Dual-level policies, auto-install |
| 2.1.0 | Dec 2025 | Cross-platform Python rewrite |
| 2.0.0 | Nov 2025 | Modular architecture |
| 1.0.0 | Oct 2025 | Original PowerShell script |

---

*Last Updated: January 2026*
