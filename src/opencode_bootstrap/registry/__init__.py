"""Registry module for Skills Marketplace functionality.

This module provides functionality for:
- Installing profiles from GitHub repos, Gists, and URLs
- Publishing profiles to GitHub Gist
- Searching online registries
- Syncing installed profiles to AGENTS.md
"""

from opencode_bootstrap.registry.client import RegistryClient
from opencode_bootstrap.registry.github import GitHubClient
from opencode_bootstrap.registry.models import (
    InstalledProfile,
    RegistryEntry,
    RemoteProfile,
    SourceType,
)

__all__ = [
    "GitHubClient",
    "InstalledProfile",
    "RegistryClient",
    "RegistryEntry",
    "RemoteProfile",
    "SourceType",
]
