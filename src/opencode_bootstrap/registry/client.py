"""Registry client for managing installed profiles and registry operations."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import TYPE_CHECKING, Any

import yaml

from opencode_bootstrap.registry.github import GitHubClient
from opencode_bootstrap.registry.models import (
    InstalledProfile,
    PublishResult,
    RegistryEntry,
    RemoteProfile,
    SourceType,
)

if TYPE_CHECKING:
    from opencode_bootstrap.config import Config


class RegistryClient:
    """High-level client for registry operations."""

    REGISTRY_INDEX_URL = (
        "https://raw.githubusercontent.com/opencode-community/opencode-profiles/main/registry.json"
    )

    def __init__(self, config: Config) -> None:
        """Initialize registry client.

        Args:
            config: Application configuration.
        """
        self.config = config
        self.github = GitHubClient(token=os.environ.get("GITHUB_TOKEN"))
        self._installed_path = config.BOOTSTRAP_DIR / "installed.json"

    def install(
        self,
        source: str,
        name: str | None = None,
        force: bool = False,
    ) -> list[InstalledProfile]:
        """Install profile(s) from a remote source.

        Args:
            source: Source string (github:user/repo, gist:id, URL, @registry/name)
            name: Override name for the installed profile
            force: Overwrite existing profile if it exists

        Returns:
            List of installed profiles.
        """
        source_type, params = self.github.parse_source(source)

        profiles: list[RemoteProfile] = []

        if source_type == SourceType.GITHUB_REPO:
            profiles = self.github.fetch_from_repo(
                owner=params["owner"],
                repo=params["repo"],
                path=params.get("path", ""),
                branch=params.get("branch", "main"),
            )
        elif source_type == SourceType.GITHUB_GIST:
            profiles = self.github.fetch_from_gist(params["gist_id"])
        elif source_type == SourceType.URL:
            profile = self.github.fetch_from_url(params["url"])
            profiles = [profile]
        elif source_type == SourceType.REGISTRY:
            # Resolve registry name to actual source
            entry = self._resolve_registry_name(params["name"])
            if entry:
                # Recursive call with resolved source
                return self.install(entry.source, name=name, force=force)
            else:
                raise ValueError(f"Registry entry not found: @{params['name']}")

        if not profiles:
            raise ValueError(f"No profiles found at {source}")

        installed: list[InstalledProfile] = []

        for profile in profiles:
            profile_name = name if name and len(profiles) == 1 else profile.name

            # Check if already exists
            if self._profile_exists(profile_name) and not force:
                raise ValueError(
                    f"Profile '{profile_name}' already exists. Use --force to overwrite."
                )

            # Save profile data
            self._save_profile(profile_name, profile.data)

            # Track installation
            installed_profile = InstalledProfile(
                name=profile_name,
                source=profile.source,
                source_type=profile.source_type,
                version=profile.version,
                sha=profile.sha,
                gist_id=profile.gist_id,
                repo=profile.repo,
            )
            self._track_installed(installed_profile)
            installed.append(installed_profile)

        return installed

    def uninstall(self, name: str) -> bool:
        """Uninstall a profile.

        Args:
            name: Profile name to uninstall.

        Returns:
            True if uninstalled, False if not found.
        """
        # Remove from tracking
        installed = self._load_installed()
        if name not in installed:
            return False

        del installed[name]
        self._save_installed(installed)

        # Remove profile file
        profile_path = self.config.PROFILES_DIR / f"{name}.yaml"
        if profile_path.exists():
            profile_path.unlink()

        return True

    def list_installed(self) -> list[InstalledProfile]:
        """List all installed remote profiles."""
        installed = self._load_installed()
        return [InstalledProfile.from_dict(data) for data in installed.values()]

    def check_updates(self, name: str | None = None) -> list[tuple[InstalledProfile, str]]:
        """Check for updates to installed profiles.

        Args:
            name: Specific profile to check, or None for all.

        Returns:
            List of (profile, new_sha) tuples for profiles with updates.
        """
        updates: list[tuple[InstalledProfile, str]] = []
        installed = self._load_installed()

        profiles_to_check = (
            [installed[name]] if name and name in installed else list(installed.values())
        )

        for profile_data in profiles_to_check:
            profile = InstalledProfile.from_dict(profile_data)

            if profile.source_type == SourceType.GITHUB_REPO and profile.repo:
                owner, repo = profile.repo.split("/")
                latest_sha = self.github.get_latest_sha(owner, repo)
                if latest_sha and latest_sha != profile.sha:
                    updates.append((profile, latest_sha))

        return updates

    def upgrade(self, name: str) -> InstalledProfile | None:
        """Upgrade an installed profile to the latest version.

        Args:
            name: Profile name to upgrade.

        Returns:
            Updated profile info, or None if not found/no update.
        """
        installed = self._load_installed()
        if name not in installed:
            return None

        profile = InstalledProfile.from_dict(installed[name])

        # Re-install from source
        new_profiles = self.install(profile.source, name=name, force=True)
        return new_profiles[0] if new_profiles else None

    def publish(
        self,
        profile_name: str,
        description: str = "",
        public: bool = True,
    ) -> PublishResult:
        """Publish a profile to GitHub Gist.

        Args:
            profile_name: Name of local profile to publish.
            description: Gist description.
            public: Whether gist should be public.

        Returns:
            Result with URL and gist ID.
        """
        # Load profile
        from opencode_bootstrap.profiles import ProfileManager

        manager = ProfileManager(self.config)
        profile_data = manager.load_profile(profile_name)

        if not profile_data:
            return PublishResult(
                success=False,
                error=f"Profile '{profile_name}' not found",
            )

        # Clean up profile data for publishing
        export_data = profile_data.copy()
        export_data["preset"] = False
        export_data["exported_from"] = "opencode-bootstrap"
        export_data["export_version"] = "1.0"

        return self.github.publish_gist(export_data, description, public)

    def search(
        self,
        query: str,
        tags: list[str] | None = None,
    ) -> list[RegistryEntry]:
        """Search the official registry.

        Args:
            query: Search query.
            tags: Filter by tags.

        Returns:
            List of matching registry entries.
        """
        entries = self._fetch_registry_index()

        results = []
        query_lower = query.lower()
        tags_lower = [t.lower() for t in (tags or [])]

        for entry in entries:
            # Match query against name and description
            if query_lower in entry.name.lower() or query_lower in entry.description.lower():
                # Filter by tags if specified
                if tags_lower:
                    entry_tags = [t.lower() for t in entry.tags]
                    if not any(t in entry_tags for t in tags_lower):
                        continue
                results.append(entry)

        return results

    def _resolve_registry_name(self, name: str) -> RegistryEntry | None:
        """Resolve a registry name to its entry."""
        entries = self._fetch_registry_index()
        for entry in entries:
            if entry.name == name:
                return entry
        return None

    def _fetch_registry_index(self) -> list[RegistryEntry]:
        """Fetch the official registry index."""
        import urllib.error
        import urllib.request

        try:
            request = urllib.request.Request(
                self.REGISTRY_INDEX_URL,
                headers={"User-Agent": "opencode-bootstrap"},
            )
            with urllib.request.urlopen(request, timeout=10) as response:
                data = json.loads(response.read().decode("utf-8"))
                return [RegistryEntry.from_dict(e) for e in data.get("profiles", [])]
        except (urllib.error.URLError, json.JSONDecodeError):
            return []

    def _profile_exists(self, name: str) -> bool:
        """Check if a profile exists."""
        from opencode_bootstrap.profiles import ProfileManager

        manager = ProfileManager(self.config)
        return manager.profile_exists(name)

    def _save_profile(self, name: str, data: dict[str, Any]) -> Path:
        """Save profile data to disk."""
        self.config.PROFILES_DIR.mkdir(parents=True, exist_ok=True)
        profile_path = self.config.PROFILES_DIR / f"{name}.yaml"

        # Ensure it's not marked as preset
        data["preset"] = False
        data["name"] = name

        with open(profile_path, "w", encoding="utf-8") as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)

        return profile_path

    def _load_installed(self) -> dict[str, Any]:
        """Load installed profiles tracking data."""
        if not self._installed_path.exists():
            return {}
        try:
            with open(self._installed_path, encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return {}

    def _save_installed(self, data: dict[str, Any]) -> None:
        """Save installed profiles tracking data."""
        self._installed_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self._installed_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def _track_installed(self, profile: InstalledProfile) -> None:
        """Track an installed profile."""
        installed = self._load_installed()
        installed[profile.name] = profile.to_dict()
        self._save_installed(installed)
