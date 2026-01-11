"""GitHub API client for fetching profiles from repos and gists."""

from __future__ import annotations

import base64
import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

import yaml

from opencode_bootstrap.registry.models import PublishResult, RemoteProfile, SourceType


class GitHubClient:
    """Client for GitHub API operations."""

    API_BASE = "https://api.github.com"
    RAW_BASE = "https://raw.githubusercontent.com"

    def __init__(self, token: str | None = None) -> None:
        """Initialize GitHub client.

        Args:
            token: Optional GitHub personal access token for higher rate limits
                   and private repo/gist access.
        """
        self.token = token

    def _request(
        self,
        url: str,
        method: str = "GET",
        data: dict[str, Any] | None = None,
    ) -> dict[str, Any] | list[Any]:
        """Make HTTP request to GitHub API."""
        headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "opencode-bootstrap",
        }
        if self.token:
            headers["Authorization"] = f"token {self.token}"

        req_data = None
        if data:
            headers["Content-Type"] = "application/json"
            req_data = json.dumps(data).encode("utf-8")

        request = urllib.request.Request(url, data=req_data, headers=headers, method=method)

        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise ValueError(f"Not found: {url}") from e
            elif e.code == 401:
                raise ValueError("Authentication required. Set GITHUB_TOKEN.") from e
            elif e.code == 403:
                raise ValueError(
                    "Rate limited or forbidden. Try again later or set GITHUB_TOKEN."
                ) from e
            else:
                raise ValueError(f"GitHub API error {e.code}: {e.reason}") from e
        except urllib.error.URLError as e:
            raise ValueError(f"Network error: {e.reason}") from e

    def _fetch_raw(self, url: str) -> str:
        """Fetch raw content from URL."""
        headers = {"User-Agent": "opencode-bootstrap"}
        if self.token:
            headers["Authorization"] = f"token {self.token}"

        request = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return response.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            raise ValueError(f"Failed to fetch {url}: {e.code} {e.reason}") from e
        except urllib.error.URLError as e:
            raise ValueError(f"Network error: {e.reason}") from e

    def parse_source(self, source: str) -> tuple[SourceType, dict[str, str]]:
        """Parse source string into type and components.

        Supported formats:
        - github:owner/repo
        - github:owner/repo/path/to/profile.yaml
        - github:owner/repo@branch
        - gist:gist_id
        - https://... (direct URL)
        - @official/name (registry)
        """
        if source.startswith("github:"):
            parts = source[7:]  # Remove "github:"
            # Check for branch specification
            branch = "main"
            if "@" in parts:
                parts, branch = parts.rsplit("@", 1)

            # Split into owner/repo and optional path
            segments = parts.split("/")
            if len(segments) < 2:
                raise ValueError(f"Invalid GitHub source: {source}. Expected 'github:owner/repo'")

            owner = segments[0]
            repo = segments[1]
            path = "/".join(segments[2:]) if len(segments) > 2 else ""

            return SourceType.GITHUB_REPO, {
                "owner": owner,
                "repo": repo,
                "path": path,
                "branch": branch,
            }

        elif source.startswith("gist:"):
            gist_id = source[5:]  # Remove "gist:"
            return SourceType.GITHUB_GIST, {"gist_id": gist_id}

        elif source.startswith("http://") or source.startswith("https://"):
            return SourceType.URL, {"url": source}

        elif source.startswith("@"):
            # Registry reference like @official/python-ml
            name = source[1:]  # Remove "@"
            return SourceType.REGISTRY, {"name": name}

        else:
            raise ValueError(
                f"Unknown source format: {source}. Use 'github:owner/repo', 'gist:id', or a URL."
            )

    def fetch_from_repo(
        self,
        owner: str,
        repo: str,
        path: str = "",
        branch: str = "main",
    ) -> list[RemoteProfile]:
        """Fetch profile(s) from a GitHub repository.

        If path is empty, looks for profiles in common locations:
        - profiles/*.yaml
        - *.yaml (root level)
        - opencode-profile.yaml
        """
        profiles: list[RemoteProfile] = []

        if path:
            # Fetch specific file
            profile = self._fetch_repo_file(owner, repo, path, branch)
            if profile:
                profiles.append(profile)
        else:
            # Auto-discover profiles
            discovered = self._discover_repo_profiles(owner, repo, branch)
            profiles.extend(discovered)

        return profiles

    def _fetch_repo_file(
        self,
        owner: str,
        repo: str,
        path: str,
        branch: str = "main",
    ) -> RemoteProfile | None:
        """Fetch a single profile file from repo."""
        # Get file content via API (includes SHA)
        url = f"{self.API_BASE}/repos/{owner}/{repo}/contents/{path}?ref={branch}"
        try:
            result = self._request(url)
            if isinstance(result, list):
                # It's a directory, not a file
                return None

            file_data = result
            if file_data.get("type") != "file":
                return None

            # Decode content
            content = base64.b64decode(file_data["content"]).decode("utf-8")
            data = yaml.safe_load(content)

            if not isinstance(data, dict):
                return None

            return RemoteProfile.from_github_repo(
                owner=owner,
                repo=repo,
                path=path,
                data=data,
                sha=file_data.get("sha", ""),
            )
        except (ValueError, yaml.YAMLError):
            return None

    def _discover_repo_profiles(
        self,
        owner: str,
        repo: str,
        branch: str = "main",
    ) -> list[RemoteProfile]:
        """Discover profiles in common repo locations."""
        profiles: list[RemoteProfile] = []
        checked_paths = [
            "opencode-profile.yaml",
            "opencode-bootstrap.yaml",
            "profile.yaml",
        ]

        # Check root files first
        for path in checked_paths:
            profile = self._fetch_repo_file(owner, repo, path, branch)
            if profile:
                profiles.append(profile)

        # Check profiles/ directory
        try:
            url = f"{self.API_BASE}/repos/{owner}/{repo}/contents/profiles?ref={branch}"
            result = self._request(url)
            if isinstance(result, list):
                for item in result:
                    if item.get("type") == "file" and item["name"].endswith((".yaml", ".yml")):
                        profile = self._fetch_repo_file(
                            owner, repo, f"profiles/{item['name']}", branch
                        )
                        if profile:
                            profiles.append(profile)
        except ValueError:
            pass  # profiles/ directory doesn't exist

        return profiles

    def fetch_from_gist(self, gist_id: str) -> list[RemoteProfile]:
        """Fetch profile(s) from a GitHub Gist."""
        url = f"{self.API_BASE}/gists/{gist_id}"
        gist_data = self._request(url)

        if not isinstance(gist_data, dict):
            raise ValueError(f"Invalid gist response for {gist_id}")

        profiles: list[RemoteProfile] = []
        owner = gist_data.get("owner", {}).get("login", "")

        files = gist_data.get("files", {})
        for filename, file_info in files.items():
            if not filename.endswith((".yaml", ".yml")):
                continue

            content = file_info.get("content", "")
            if not content and file_info.get("truncated"):
                # Fetch full content
                raw_url = file_info.get("raw_url", "")
                if raw_url:
                    content = self._fetch_raw(raw_url)

            try:
                data = yaml.safe_load(content)
                if isinstance(data, dict):
                    profiles.append(
                        RemoteProfile.from_gist(
                            gist_id=gist_id,
                            filename=filename,
                            data=data,
                            owner=owner,
                            raw_url=file_info.get("raw_url", ""),
                        )
                    )
            except yaml.YAMLError:
                continue

        return profiles

    def fetch_from_url(self, url: str) -> RemoteProfile:
        """Fetch profile from direct URL."""
        content = self._fetch_raw(url)
        data = yaml.safe_load(content)

        if not isinstance(data, dict):
            raise ValueError(f"Invalid profile format at {url}")

        return RemoteProfile.from_url(url, data)

    def publish_gist(
        self,
        profile_data: dict[str, Any],
        description: str = "",
        public: bool = True,
    ) -> PublishResult:
        """Publish a profile to GitHub Gist.

        Requires GITHUB_TOKEN to be set.
        """
        if not self.token:
            return PublishResult(
                success=False,
                error="GITHUB_TOKEN required for publishing. Set it in environment.",
            )

        profile_name = profile_data.get("name", "opencode-profile")
        filename = f"{profile_name}.yaml"

        # Prepare YAML content
        content = yaml.dump(
            profile_data,
            default_flow_style=False,
            allow_unicode=True,
            sort_keys=False,
        )

        gist_description = description or f"OpenCode profile: {profile_name}"

        payload = {
            "description": gist_description,
            "public": public,
            "files": {filename: {"content": content}},
        }

        try:
            result = self._request(
                f"{self.API_BASE}/gists",
                method="POST",
                data=payload,
            )
            if isinstance(result, dict):
                return PublishResult(
                    success=True,
                    url=result.get("html_url", ""),
                    gist_id=result.get("id", ""),
                )
            else:
                return PublishResult(success=False, error="Unexpected response format")
        except ValueError as e:
            return PublishResult(success=False, error=str(e))

    def get_latest_sha(self, owner: str, repo: str, branch: str = "main") -> str:
        """Get the latest commit SHA for a branch."""
        url = f"{self.API_BASE}/repos/{owner}/{repo}/commits/{branch}"
        try:
            result = self._request(url)
            if isinstance(result, dict):
                return result.get("sha", "")
        except ValueError:
            pass
        return ""

    def search_repos(
        self,
        query: str,
        language: str = "",
        sort: str = "stars",
        per_page: int = 20,
    ) -> list[dict[str, Any]]:
        """Search GitHub for repositories with opencode profiles.

        Args:
            query: Search query
            language: Filter by programming language
            sort: Sort by 'stars', 'forks', 'updated'
            per_page: Results per page
        """
        search_query = f"{query} opencode-profile OR opencode-bootstrap in:readme,name"
        if language:
            search_query += f" language:{language}"

        url = f"{self.API_BASE}/search/repositories?q={urllib.parse.quote(search_query)}&sort={sort}&per_page={per_page}"

        try:
            result = self._request(url)
            if isinstance(result, dict):
                return result.get("items", [])
        except ValueError:
            pass
        return []
