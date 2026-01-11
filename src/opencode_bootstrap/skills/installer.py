"""Skill installer - handles downloading and installing skills."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

from rich.console import Console

if TYPE_CHECKING:
    from opencode_bootstrap.skills.catalog import SkillInfo

console = Console()


class SkillInstaller:
    """Handles skill installation from various sources."""

    def __init__(self, skill_dir: Path) -> None:
        self.skill_dir = skill_dir
        self.skill_dir.mkdir(parents=True, exist_ok=True)

    def install(self, skill: SkillInfo, quiet: bool = False) -> bool:
        """Install a skill from its source.

        Args:
            skill: Skill information
            quiet: Suppress output

        Returns:
            True if successful, False otherwise
        """
        try:
            if skill.source.startswith("github:"):
                return self._install_from_github(skill, quiet)
            elif skill.source.startswith("http"):
                return self._install_from_url(skill, quiet)
            else:
                if not quiet:
                    console.print(f"[red]Unknown source type: {skill.source}[/red]")
                return False
        except Exception as e:
            if not quiet:
                console.print(f"[red]Failed to install {skill.name}: {e}[/red]")
            return False

    def _install_from_github(self, skill: SkillInfo, quiet: bool = False) -> bool:
        """Install skill from GitHub repository."""
        # Parse github:owner/repo/path format
        source = skill.source[7:]  # Remove 'github:'
        parts = source.split("/")

        if len(parts) < 2:
            if not quiet:
                console.print(f"[red]Invalid GitHub source: {skill.source}[/red]")
            return False

        owner = parts[0]
        repo = parts[1]
        path = "/".join(parts[2:]) if len(parts) > 2 else ""

        # Download skill from GitHub
        try:
            # Check if gh CLI is available for faster download
            if self._has_gh_cli():
                return self._download_with_gh(owner, repo, path, skill.name, quiet)

            # Fallback: Download via raw GitHub URL
            return self._download_raw_files(owner, repo, path, skill.name, quiet)

        except subprocess.CalledProcessError as e:
            if not quiet:
                console.print(f"[red]Git error: {e}[/red]")
            return False

    def _has_gh_cli(self) -> bool:
        """Check if GitHub CLI is available."""
        try:
            subprocess.run(
                ["gh", "--version"],
                capture_output=True,
                check=True,
            )
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False

    def _download_with_gh(
        self, owner: str, repo: str, path: str, skill_name: str, quiet: bool
    ) -> bool:
        """Download skill using GitHub CLI."""
        import shutil
        import tempfile

        skill_target = self.skill_dir / skill_name
        skill_target.mkdir(parents=True, exist_ok=True)

        with tempfile.TemporaryDirectory() as tmpdir:
            try:
                # Download repository archive
                subprocess.run(
                    ["gh", "repo", "clone", f"{owner}/{repo}", tmpdir, "--", "--depth=1"],
                    capture_output=True,
                    check=True,
                )

                # Copy skill folder
                source_path = Path(tmpdir) / path
                if source_path.exists():
                    if source_path.is_dir():
                        shutil.copytree(source_path, skill_target, dirs_exist_ok=True)
                    else:
                        shutil.copy2(source_path, skill_target)

                    if not quiet:
                        console.print(f"  [green]✓[/green] Installed: [cyan]{skill_name}[/cyan]")
                    return True
                else:
                    if not quiet:
                        console.print(f"[red]Path not found: {path}[/red]")
                    return False

            except subprocess.CalledProcessError as e:
                if not quiet:
                    console.print(f"[red]Failed to clone: {e}[/red]")
                return False

    def _download_raw_files(
        self, owner: str, repo: str, path: str, skill_name: str, quiet: bool
    ) -> bool:
        """Download skill files from raw GitHub URLs."""
        import json
        import urllib.request

        skill_target = self.skill_dir / skill_name
        skill_target.mkdir(parents=True, exist_ok=True)

        # Get directory contents via GitHub API
        api_url = f"https://api.github.com/repos/{owner}/{repo}/contents/{path}"

        try:
            with urllib.request.urlopen(api_url, timeout=30) as response:
                contents = json.loads(response.read().decode())

            if isinstance(contents, list):
                # It's a directory
                for item in contents:
                    if item["type"] == "file":
                        self._download_file(item["download_url"], skill_target / item["name"])
                    elif item["type"] == "dir":
                        # Recursively download subdirectory
                        subdir = skill_target / item["name"]
                        subdir.mkdir(exist_ok=True)
                        self._download_raw_files(
                            owner,
                            repo,
                            f"{path}/{item['name']}",
                            f"{skill_name}/{item['name']}",
                            quiet=True,
                        )
            else:
                # It's a single file
                self._download_file(contents["download_url"], skill_target / contents["name"])

            if not quiet:
                console.print(f"  [green]✓[/green] Installed: [cyan]{skill_name}[/cyan]")
            return True

        except Exception as e:
            if not quiet:
                console.print(f"[red]Failed to download: {e}[/red]")
            return False

    def _download_file(self, url: str, target: Path) -> None:
        """Download a single file."""
        import urllib.request

        with urllib.request.urlopen(url, timeout=30) as response:
            target.write_bytes(response.read())

    def _install_from_url(self, skill: SkillInfo, quiet: bool = False) -> bool:
        """Install skill from URL."""
        # TODO: Implement URL-based installation
        if not quiet:
            console.print(f"[yellow]URL installation not yet implemented: {skill.source}[/yellow]")
        return False

    def is_installed(self, skill_name: str) -> bool:
        """Check if a skill is installed."""
        skill_path = self.skill_dir / skill_name
        return skill_path.exists() and (
            (skill_path / "SKILL.md").exists() or any(skill_path.glob("*.md"))
        )

    def uninstall(self, skill_name: str) -> bool:
        """Uninstall a skill."""
        import shutil

        skill_path = self.skill_dir / skill_name
        if skill_path.exists():
            shutil.rmtree(skill_path)
            return True
        return False

    def list_installed(self) -> list[str]:
        """List installed skills."""
        installed = []
        for item in self.skill_dir.iterdir():
            if item.is_dir() and (item / "SKILL.md").exists():
                installed.append(item.name)
            elif item.is_dir() and any(item.glob("*.md")):
                installed.append(item.name)
        return sorted(installed)
