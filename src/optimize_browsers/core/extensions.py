"""
Extension management helper functions for browser policies.

Provides utilities to:
- Force-install extensions
- Block specific extensions
- Allowlist extensions (block all except allowlisted)
- Control extension sources
"""

from __future__ import annotations

from typing import Any

from optimize_browsers.config.models import BrowserName
from optimize_browsers.platforms.base import PolicyScope, PolicyType


def get_extension_policies(
    browser: BrowserName,
    force_install: list[str] | None = None,
    blocked: list[str] | None = None,
    allowed: list[str] | None = None,
    block_all_extensions: bool = False,
    allowed_types: list[str] | None = None,
) -> dict[str, tuple[Any, PolicyType, PolicyScope]]:
    """
    Get extension management policies for a browser.

    Args:
        browser: Target browser
        force_install: List of extension IDs to force-install
        blocked: List of extension IDs to block
        allowed: List of extension IDs to allow (blocks others)
        block_all_extensions: If True, block all extensions
        allowed_types: List of allowed extension types

    Returns:
        Dictionary of policy settings
    """
    policies = {}

    # Chromium-based browsers (Edge, Chrome, Brave, etc.)
    if browser in (
        BrowserName.EDGE,
        BrowserName.CHROME,
        BrowserName.BRAVE,
        BrowserName.OPERA,
        BrowserName.OPERA_GX,
        BrowserName.VIVALDI,
        BrowserName.ARC,
        BrowserName.CHROMIUM,
    ):
        # Force-install extensions
        if force_install:
            # Format: extension_id;update_url
            # Chrome Web Store URL: https://clients2.google.com/service/update2/crx
            install_list = [
                f"{ext_id};https://clients2.google.com/service/update2/crx"
                for ext_id in force_install
            ]
            policies["ExtensionInstallForcelist"] = (
                install_list,
                PolicyType.LIST,
                PolicyScope.BOTH,
            )

        # Block specific extensions
        if blocked:
            policies["ExtensionInstallBlocklist"] = (
                blocked,
                PolicyType.LIST,
                PolicyScope.BOTH,
            )

        # Allowlist extensions (implicit blocklist)
        if allowed:
            policies["ExtensionInstallAllowlist"] = (
                allowed,
                PolicyType.LIST,
                PolicyScope.BOTH,
            )

        # Block all extensions
        if block_all_extensions:
            # Using "*" blocks all extensions
            policies["ExtensionInstallBlocklist"] = (
                ["*"],
                PolicyType.LIST,
                PolicyScope.BOTH,
            )

        # Control extension installation sources
        if allowed_types:
            # Can restrict to specific extension types
            policies["ExtensionAllowedTypes"] = (
                allowed_types,
                PolicyType.LIST,
                PolicyScope.BOTH,
            )

        # Additional Chrome/Edge specific policies
        policies["ExtensionSettings"] = (
            {
                "*": {
                    "installation_mode": (
                        "allowed" if not block_all_extensions else "blocked"
                    ),
                    "blocked_permissions": [],
                }
            },
            PolicyType.DICT,
            PolicyScope.BOTH,
        )

    # Firefox/Gecko-based browsers
    elif browser in (BrowserName.FIREFOX, BrowserName.WATERFOX):
        # Firefox uses different policy names

        # Force-install extensions
        if force_install:
            install_dict = {}
            for ext_id in force_install:
                # Firefox extensions need the full URL or path
                install_dict[ext_id] = {
                    "installation_mode": "force_installed",
                    "install_url": f"https://addons.mozilla.org/firefox/downloads/latest/{ext_id}/latest.xpi",
                }

            policies["ExtensionSettings"] = (
                install_dict,
                PolicyType.DICT,
                PolicyScope.BOTH,
            )

        # Block specific extensions
        if blocked:
            block_dict = {}
            for ext_id in blocked:
                block_dict[ext_id] = {"installation_mode": "blocked"}

            if "ExtensionSettings" in policies:
                # Merge with existing settings
                existing = policies["ExtensionSettings"][0]
                existing.update(block_dict)
            else:
                policies["ExtensionSettings"] = (
                    block_dict,
                    PolicyType.DICT,
                    PolicyScope.BOTH,
                )

        # Block all extensions
        if block_all_extensions:
            policies["ExtensionSettings"] = (
                {"*": {"installation_mode": "blocked"}},
                PolicyType.DICT,
                PolicyScope.BOTH,
            )

        # Firefox-specific: Disable add-ons manager
        if block_all_extensions:
            policies["DisableSystemAddonUpdate"] = (
                1,
                PolicyType.DWORD,
                PolicyScope.BOTH,
            )

    return policies


def create_extension_allowlist_policy(
    browser: BrowserName,
    allowed_extensions: list[str],
) -> dict[str, tuple[Any, PolicyType, PolicyScope]]:
    """
    Create policy to allow only specific extensions (block all others).

    Args:
        browser: Target browser
        allowed_extensions: List of extension IDs to allow

    Returns:
        Dictionary of policy settings
    """
    return get_extension_policies(
        browser=browser,
        allowed=allowed_extensions,
        block_all_extensions=False,
    )


def create_extension_blocklist_policy(
    browser: BrowserName,
    blocked_extensions: list[str],
) -> dict[str, tuple[Any, PolicyType, PolicyScope]]:
    """
    Create policy to block specific extensions.

    Args:
        browser: Target browser
        blocked_extensions: List of extension IDs to block

    Returns:
        Dictionary of policy settings
    """
    return get_extension_policies(
        browser=browser,
        blocked=blocked_extensions,
    )


def create_force_install_policy(
    browser: BrowserName,
    extension_ids: list[str],
) -> dict[str, tuple[Any, PolicyType, PolicyScope]]:
    """
    Create policy to force-install extensions.

    Args:
        browser: Target browser
        extension_ids: List of extension IDs to force-install

    Returns:
        Dictionary of policy settings
    """
    return get_extension_policies(
        browser=browser,
        force_install=extension_ids,
    )


# Common extension IDs for reference
COMMON_EXTENSIONS = {
    # Security & Privacy
    "ublock_origin": "cjpalhdlnbpafiamejdnhcphjbkeiagm",
    "privacy_badger": "pkehgijcmpdhfbdbbnkijodmdjhbjlgp",
    "https_everywhere": "gcbommkclmclpchllfjekcdonpmejbdp",
    "decentraleyes": "ldpochfccmkkmhdbclfhpagapcfdljkj",
    # Productivity
    "lastpass": "hdokiejnpimakedhajhdlcegeplioahd",
    "onepassword": "aeblfdkhhhdcdjpifhhbdiojplfjncoa",
    "grammarly": "kbfnbcaeplbcioakkpcpgfkobkghlhen",
    "todoist": "jldhpllghnbhlbpcmnajkpdmadaolakh",
    # Development
    "react_devtools": "fmkadmapgofadopljbjfkapdkoienihi",
    "vue_devtools": "nhdogjmejiglipccpnnnanhbledajbpd",
    "jsonview": "chklaanhfefbnpoihckbnefhakgolnmc",
    "wappalyzer": "gppongmhjkpfnbhagpmjfkannfbllamg",
    # Microsoft
    "office": "ndjpnladcallmjemlbaebfadecfhkepb",
    "teams": "eljapbgkmlngdpckoiiibecpemleclhh",
    "onenote": "gofbkogkejcjokkjlldpgmdijidmjkmn",
}
