"""Data models for the registry system."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any


class SourceType(Enum):
    """Source type for remote profiles."""

    GITHUB_REPO = "github"  # github:user/repo
    GITHUB_GIST = "gist"  # gist:id
    URL = "url"  # https://...
    REGISTRY = "registry"  # @official/name


@dataclass
class RemoteProfile:
    """Represents a profile from a remote source."""

    name: str
    source: str
    source_type: SourceType
    description: str = ""
    version: str = "1.0"
    author: str = ""
    tags: list[str] = field(default_factory=list)
    data: dict[str, Any] = field(default_factory=dict)

    # GitHub-specific metadata
    repo: str = ""
    gist_id: str = ""
    url: str = ""
    sha: str = ""  # Commit SHA for version tracking
    raw_url: str = ""  # Direct download URL

    @classmethod
    def from_github_repo(
        cls,
        owner: str,
        repo: str,
        path: str,
        data: dict[str, Any],
        sha: str = "",
    ) -> RemoteProfile:
        """Create from GitHub repository."""
        return cls(
            name=data.get("name", Path(path).stem),
            source=f"github:{owner}/{repo}",
            source_type=SourceType.GITHUB_REPO,
            description=data.get("description", ""),
            version=data.get("version", "1.0"),
            author=owner,
            tags=data.get("tags", []),
            data=data,
            repo=f"{owner}/{repo}",
            sha=sha,
        )

    @classmethod
    def from_gist(
        cls,
        gist_id: str,
        filename: str,
        data: dict[str, Any],
        owner: str = "",
        raw_url: str = "",
    ) -> RemoteProfile:
        """Create from GitHub Gist."""
        return cls(
            name=data.get("name", Path(filename).stem),
            source=f"gist:{gist_id}",
            source_type=SourceType.GITHUB_GIST,
            description=data.get("description", ""),
            version=data.get("version", "1.0"),
            author=owner,
            tags=data.get("tags", []),
            data=data,
            gist_id=gist_id,
            raw_url=raw_url,
        )

    @classmethod
    def from_url(cls, url: str, data: dict[str, Any]) -> RemoteProfile:
        """Create from direct URL."""
        return cls(
            name=data.get("name", "imported"),
            source=f"url:{url}",
            source_type=SourceType.URL,
            description=data.get("description", ""),
            version=data.get("version", "1.0"),
            tags=data.get("tags", []),
            data=data,
            url=url,
        )


@dataclass
class InstalledProfile:
    """Represents an installed remote profile with tracking metadata."""

    name: str
    source: str
    source_type: SourceType
    installed_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    # Version tracking
    version: str = "1.0"
    sha: str = ""  # For update checking
    gist_id: str = ""
    repo: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Serialize to dictionary for storage."""
        return {
            "name": self.name,
            "source": self.source,
            "source_type": self.source_type.value,
            "installed_at": self.installed_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "version": self.version,
            "sha": self.sha,
            "gist_id": self.gist_id,
            "repo": self.repo,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> InstalledProfile:
        """Deserialize from dictionary."""
        return cls(
            name=data["name"],
            source=data["source"],
            source_type=SourceType(data["source_type"]),
            installed_at=datetime.fromisoformat(
                data.get("installed_at", datetime.now().isoformat())
            ),
            updated_at=datetime.fromisoformat(data.get("updated_at", datetime.now().isoformat())),
            version=data.get("version", "1.0"),
            sha=data.get("sha", ""),
            gist_id=data.get("gist_id", ""),
            repo=data.get("repo", ""),
        )


@dataclass
class RegistryEntry:
    """Entry in the official registry index."""

    name: str
    description: str
    source: str
    author: str = ""
    version: str = "1.0"
    tags: list[str] = field(default_factory=list)
    downloads: int = 0
    stars: int = 0

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RegistryEntry:
        """Create from registry index data."""
        return cls(
            name=data["name"],
            description=data.get("description", ""),
            source=data["source"],
            author=data.get("author", ""),
            version=data.get("version", "1.0"),
            tags=data.get("tags", []),
            downloads=data.get("downloads", 0),
            stars=data.get("stars", 0),
        )


@dataclass
class PublishResult:
    """Result of publishing a profile."""

    success: bool
    url: str = ""
    gist_id: str = ""
    error: str = ""
