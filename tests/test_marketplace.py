"""Tests for marketplace commands: install, uninstall, search, publish, sync, upgrade."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch

import pytest
from typer.testing import CliRunner

from opencode_bootstrap.cli import app
from opencode_bootstrap.registry.models import (
    InstalledProfile,
    PublishResult,
    RegistryEntry,
    RemoteProfile,
    SourceType,
)

if TYPE_CHECKING:
    from opencode_bootstrap.config import Config

runner = CliRunner()


class TestModels:
    """Test registry models."""

    def test_source_type_enum(self) -> None:
        """Test SourceType enum values."""
        assert SourceType.GITHUB_REPO.value == "github"
        assert SourceType.GITHUB_GIST.value == "gist"
        assert SourceType.URL.value == "url"
        assert SourceType.REGISTRY.value == "registry"

    def test_remote_profile_from_github_repo(self) -> None:
        """Test creating RemoteProfile from GitHub repo."""
        data = {
            "name": "test-profile",
            "description": "Test description",
            "version": "1.0",
            "tags": ["python", "dev"],
        }
        profile = RemoteProfile.from_github_repo(
            owner="user",
            repo="repo",
            path="profiles/test.yaml",
            data=data,
            sha="abc123",
        )
        assert profile.name == "test-profile"
        assert profile.source == "github:user/repo"
        assert profile.source_type == SourceType.GITHUB_REPO
        assert profile.sha == "abc123"
        assert profile.repo == "user/repo"

    def test_remote_profile_from_gist(self) -> None:
        """Test creating RemoteProfile from Gist."""
        data = {"name": "gist-profile", "version": "1.0"}
        profile = RemoteProfile.from_gist(
            gist_id="abc123",
            filename="profile.yaml",
            data=data,
            owner="user",
            raw_url="https://gist.githubusercontent.com/...",
        )
        assert profile.name == "gist-profile"
        assert profile.source == "gist:abc123"
        assert profile.source_type == SourceType.GITHUB_GIST
        assert profile.gist_id == "abc123"

    def test_remote_profile_from_url(self) -> None:
        """Test creating RemoteProfile from URL."""
        data = {"name": "url-profile"}
        profile = RemoteProfile.from_url("https://example.com/profile.yaml", data)
        assert profile.name == "url-profile"
        assert profile.source == "url:https://example.com/profile.yaml"
        assert profile.source_type == SourceType.URL

    def test_installed_profile_serialization(self) -> None:
        """Test InstalledProfile to_dict and from_dict."""
        profile = InstalledProfile(
            name="test",
            source="github:user/repo",
            source_type=SourceType.GITHUB_REPO,
            version="1.0",
            sha="abc123",
            repo="user/repo",
        )
        data = profile.to_dict()
        restored = InstalledProfile.from_dict(data)

        assert restored.name == profile.name
        assert restored.source == profile.source
        assert restored.source_type == profile.source_type
        assert restored.version == profile.version
        assert restored.sha == profile.sha

    def test_registry_entry_from_dict(self) -> None:
        """Test RegistryEntry.from_dict."""
        data = {
            "name": "python-ml",
            "description": "Python ML setup",
            "source": "github:official/python-ml",
            "author": "official",
            "version": "2.0",
            "tags": ["python", "ml"],
            "downloads": 1000,
            "stars": 50,
        }
        entry = RegistryEntry.from_dict(data)
        assert entry.name == "python-ml"
        assert entry.author == "official"
        assert entry.stars == 50


class TestGitHubClient:
    """Test GitHub client."""

    def test_parse_source_github_repo(self) -> None:
        """Test parsing github:owner/repo source."""
        from opencode_bootstrap.registry.github import GitHubClient

        client = GitHubClient()
        source_type, params = client.parse_source("github:user/repo")

        assert source_type == SourceType.GITHUB_REPO
        assert params["owner"] == "user"
        assert params["repo"] == "repo"
        assert params["path"] == ""
        assert params["branch"] == "main"

    def test_parse_source_github_repo_with_path(self) -> None:
        """Test parsing github:owner/repo/path source."""
        from opencode_bootstrap.registry.github import GitHubClient

        client = GitHubClient()
        source_type, params = client.parse_source("github:user/repo/profiles/python.yaml")

        assert source_type == SourceType.GITHUB_REPO
        assert params["owner"] == "user"
        assert params["repo"] == "repo"
        assert params["path"] == "profiles/python.yaml"

    def test_parse_source_github_repo_with_branch(self) -> None:
        """Test parsing github:owner/repo@branch source."""
        from opencode_bootstrap.registry.github import GitHubClient

        client = GitHubClient()
        source_type, params = client.parse_source("github:user/repo@develop")

        assert source_type == SourceType.GITHUB_REPO
        assert params["branch"] == "develop"

    def test_parse_source_gist(self) -> None:
        """Test parsing gist:id source."""
        from opencode_bootstrap.registry.github import GitHubClient

        client = GitHubClient()
        source_type, params = client.parse_source("gist:abc123def456")

        assert source_type == SourceType.GITHUB_GIST
        assert params["gist_id"] == "abc123def456"

    def test_parse_source_url(self) -> None:
        """Test parsing URL source."""
        from opencode_bootstrap.registry.github import GitHubClient

        client = GitHubClient()
        source_type, params = client.parse_source("https://example.com/profile.yaml")

        assert source_type == SourceType.URL
        assert params["url"] == "https://example.com/profile.yaml"

    def test_parse_source_registry(self) -> None:
        """Test parsing @registry/name source."""
        from opencode_bootstrap.registry.github import GitHubClient

        client = GitHubClient()
        source_type, params = client.parse_source("@official/python-ml")

        assert source_type == SourceType.REGISTRY
        assert params["name"] == "official/python-ml"

    def test_parse_source_invalid(self) -> None:
        """Test parsing invalid source."""
        from opencode_bootstrap.registry.github import GitHubClient

        client = GitHubClient()
        with pytest.raises(ValueError, match="Unknown source format"):
            client.parse_source("invalid-source")


class TestRegistryClient:
    """Test registry client."""

    def test_list_installed_empty(self, config: Config) -> None:
        """Test list_installed when no profiles installed (with fresh client)."""
        from opencode_bootstrap.registry.client import RegistryClient

        client = RegistryClient(config)
        # Clear any existing installed.json for clean test
        if client._installed_path.exists():
            client._installed_path.unlink()
        installed = client.list_installed()
        assert installed == []

    def test_track_and_list_installed(self, config: Config) -> None:
        """Test tracking and listing installed profiles."""
        from opencode_bootstrap.registry.client import RegistryClient

        client = RegistryClient(config)

        # Track a profile
        profile = InstalledProfile(
            name="test-installed",
            source="github:user/repo",
            source_type=SourceType.GITHUB_REPO,
            version="1.0",
        )
        client._track_installed(profile)

        # List should include it
        installed = client.list_installed()
        assert len(installed) == 1
        assert installed[0].name == "test-installed"

    def test_uninstall(self, config: Config) -> None:
        """Test uninstalling a profile."""
        from opencode_bootstrap.registry.client import RegistryClient

        client = RegistryClient(config)

        # Track a profile
        profile = InstalledProfile(
            name="to-uninstall",
            source="github:user/repo",
            source_type=SourceType.GITHUB_REPO,
        )
        client._track_installed(profile)

        # Uninstall
        result = client.uninstall("to-uninstall")
        assert result is True

        # Should no longer be listed
        installed = client.list_installed()
        names = [p.name for p in installed]
        assert "to-uninstall" not in names

    def test_uninstall_not_found(self, config: Config) -> None:
        """Test uninstalling non-existent profile."""
        from opencode_bootstrap.registry.client import RegistryClient

        client = RegistryClient(config)
        result = client.uninstall("non-existent")
        assert result is False

    def test_search_empty_results(self, config: Config) -> None:
        """Test search with no matching results."""
        from opencode_bootstrap.registry.client import RegistryClient

        client = RegistryClient(config)

        # Mock the registry fetch to return empty
        with patch.object(client, "_fetch_registry_index", return_value=[]):
            results = client.search("nonexistent")
            assert results == []

    def test_search_with_results(self, config: Config) -> None:
        """Test search with matching results."""
        from opencode_bootstrap.registry.client import RegistryClient

        client = RegistryClient(config)

        mock_entries = [
            RegistryEntry(
                name="python-dev",
                description="Python development setup",
                source="github:official/python-dev",
                tags=["python", "dev"],
            ),
            RegistryEntry(
                name="rust-dev",
                description="Rust development setup",
                source="github:official/rust-dev",
                tags=["rust", "dev"],
            ),
        ]

        with patch.object(client, "_fetch_registry_index", return_value=mock_entries):
            results = client.search("python")
            assert len(results) == 1
            assert results[0].name == "python-dev"

    def test_search_with_tags(self, config: Config) -> None:
        """Test search with tag filter."""
        from opencode_bootstrap.registry.client import RegistryClient

        client = RegistryClient(config)

        mock_entries = [
            RegistryEntry(
                name="python-ml",
                description="Python ML setup",
                source="github:official/python-ml",
                tags=["python", "ml"],
            ),
            RegistryEntry(
                name="python-web",
                description="Python web setup",
                source="github:official/python-web",
                tags=["python", "web"],
            ),
        ]

        with patch.object(client, "_fetch_registry_index", return_value=mock_entries):
            results = client.search("python", tags=["ml"])
            assert len(results) == 1
            assert results[0].name == "python-ml"


class TestInstallCommand:
    """Test install CLI command."""

    def test_install_help(self) -> None:
        """Test install command help."""
        result = runner.invoke(app, ["install", "--help"])
        assert result.exit_code == 0
        assert "github" in result.stdout.lower() or "gist" in result.stdout.lower()

    @patch("opencode_bootstrap.registry.client.RegistryClient.install")
    def test_install_from_github(self, mock_install: MagicMock, mock_home: Path) -> None:
        """Test install from GitHub source."""
        mock_install.return_value = [
            InstalledProfile(
                name="test-profile",
                source="github:user/repo",
                source_type=SourceType.GITHUB_REPO,
            )
        ]

        result = runner.invoke(app, ["install", "github:user/repo"])
        assert result.exit_code == 0
        assert "Installed" in result.stdout
        mock_install.assert_called_once()

    @patch("opencode_bootstrap.registry.client.RegistryClient.install")
    def test_install_with_name(self, mock_install: MagicMock, mock_home: Path) -> None:
        """Test install with custom name."""
        mock_install.return_value = [
            InstalledProfile(
                name="custom-name",
                source="github:user/repo",
                source_type=SourceType.GITHUB_REPO,
            )
        ]

        result = runner.invoke(app, ["install", "github:user/repo", "--name", "custom-name"])
        assert result.exit_code == 0
        mock_install.assert_called_once_with("github:user/repo", name="custom-name", force=False)

    @patch("opencode_bootstrap.registry.client.RegistryClient.install")
    def test_install_error(self, mock_install: MagicMock, mock_home: Path) -> None:
        """Test install error handling."""
        mock_install.side_effect = ValueError("Profile not found")

        result = runner.invoke(app, ["install", "github:user/nonexistent"])
        assert result.exit_code == 1
        assert "Error" in result.stdout


class TestSearchCommand:
    """Test search CLI command."""

    def test_search_help(self) -> None:
        """Test search command help."""
        result = runner.invoke(app, ["search", "--help"])
        assert result.exit_code == 0

    @patch("opencode_bootstrap.registry.client.RegistryClient.search")
    def test_search_no_results(self, mock_search: MagicMock, mock_home: Path) -> None:
        """Test search with no results."""
        mock_search.return_value = []

        result = runner.invoke(app, ["search", "nonexistent"])
        assert result.exit_code == 0
        assert "No profiles found" in result.stdout

    @patch("opencode_bootstrap.registry.client.RegistryClient.search")
    def test_search_with_results(self, mock_search: MagicMock, mock_home: Path) -> None:
        """Test search with results."""
        mock_search.return_value = [
            RegistryEntry(
                name="python-dev",
                description="Python development setup",
                source="github:official/python-dev",
                author="official",
                tags=["python"],
            )
        ]

        result = runner.invoke(app, ["search", "python"])
        assert result.exit_code == 0
        assert "python-dev" in result.stdout
        assert "Found 1 profile" in result.stdout


class TestPublishCommand:
    """Test publish CLI command."""

    def test_publish_no_token(self, mock_home: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """Test publish without GITHUB_TOKEN."""
        monkeypatch.delenv("GITHUB_TOKEN", raising=False)

        result = runner.invoke(app, ["publish", "python-dev"])
        assert result.exit_code == 1
        assert "GITHUB_TOKEN" in result.stdout

    @patch("opencode_bootstrap.registry.client.RegistryClient.publish")
    def test_publish_success(
        self, mock_publish: MagicMock, mock_home: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Test successful publish."""
        monkeypatch.setenv("GITHUB_TOKEN", "test-token")
        mock_publish.return_value = PublishResult(
            success=True,
            url="https://gist.github.com/user/abc123",
            gist_id="abc123",
        )

        result = runner.invoke(app, ["publish", "python-dev"])
        assert result.exit_code == 0
        assert "published successfully" in result.stdout
        assert "abc123" in result.stdout

    @patch("opencode_bootstrap.registry.client.RegistryClient.publish")
    def test_publish_failure(
        self, mock_publish: MagicMock, mock_home: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Test publish failure."""
        monkeypatch.setenv("GITHUB_TOKEN", "test-token")
        mock_publish.return_value = PublishResult(
            success=False,
            error="Profile not found",
        )

        result = runner.invoke(app, ["publish", "nonexistent"])
        assert result.exit_code == 1


class TestInstalledCommand:
    """Test installed CLI command."""

    def test_installed_help(self) -> None:
        """Test installed command help."""
        result = runner.invoke(app, ["installed", "--help"])
        assert result.exit_code == 0

    @patch("opencode_bootstrap.registry.client.RegistryClient.list_installed")
    def test_installed_empty(self, mock_list: MagicMock, mock_home: Path) -> None:
        """Test installed with no profiles."""
        mock_list.return_value = []

        result = runner.invoke(app, ["installed"])
        assert result.exit_code == 0
        assert "No remotely-installed profiles" in result.stdout

    @patch("opencode_bootstrap.registry.client.RegistryClient.list_installed")
    def test_installed_with_profiles(self, mock_list: MagicMock, mock_home: Path) -> None:
        """Test installed with profiles."""
        mock_list.return_value = [
            InstalledProfile(
                name="test-profile",
                source="github:user/repo",
                source_type=SourceType.GITHUB_REPO,
                version="1.0",
            )
        ]

        result = runner.invoke(app, ["installed"])
        assert result.exit_code == 0
        assert "test-profile" in result.stdout


class TestUpgradeCommand:
    """Test upgrade CLI command."""

    def test_upgrade_help(self) -> None:
        """Test upgrade command help."""
        result = runner.invoke(app, ["upgrade", "--help"])
        assert result.exit_code == 0

    @patch("opencode_bootstrap.registry.client.RegistryClient.check_updates")
    def test_upgrade_check_no_updates(self, mock_check: MagicMock, mock_home: Path) -> None:
        """Test upgrade --check with no updates."""
        mock_check.return_value = []

        result = runner.invoke(app, ["upgrade", "--check"])
        assert result.exit_code == 0
        assert "up to date" in result.stdout

    @patch("opencode_bootstrap.registry.client.RegistryClient.check_updates")
    def test_upgrade_check_with_updates(self, mock_check: MagicMock, mock_home: Path) -> None:
        """Test upgrade --check with available updates."""
        mock_check.return_value = [
            (
                InstalledProfile(
                    name="test-profile",
                    source="github:user/repo",
                    source_type=SourceType.GITHUB_REPO,
                    sha="old123",
                ),
                "new456",
            )
        ]

        result = runner.invoke(app, ["upgrade", "--check"])
        assert result.exit_code == 0
        assert "Updates available" in result.stdout
        assert "test-profile" in result.stdout


class TestSyncCommand:
    """Test sync CLI command."""

    def test_sync_help(self) -> None:
        """Test sync command help."""
        result = runner.invoke(app, ["sync", "--help"])
        assert result.exit_code == 0

    @patch("opencode_bootstrap.registry.client.RegistryClient.list_installed")
    def test_sync_no_profiles(self, mock_list: MagicMock, mock_home: Path) -> None:
        """Test sync with no installed profiles."""
        mock_list.return_value = []

        result = runner.invoke(app, ["sync"])
        assert result.exit_code == 0
        assert "No installed profiles" in result.stdout
