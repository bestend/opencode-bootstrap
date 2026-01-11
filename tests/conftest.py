"""Pytest configuration and fixtures."""

from __future__ import annotations

import shutil
import tempfile
from collections.abc import Generator
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from opencode_bootstrap.config import Config


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for tests."""
    temp_path = Path(tempfile.mkdtemp())
    yield temp_path
    shutil.rmtree(temp_path, ignore_errors=True)


@pytest.fixture
def mock_home(temp_dir: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Mock the home directory to use temp directory."""
    monkeypatch.setattr(Path, "home", lambda: temp_dir)
    return temp_dir


@pytest.fixture
def config(mock_home: Path) -> Config:
    """Create a Config instance with mocked home directory."""
    from opencode_bootstrap.config import Config

    return Config()


@pytest.fixture
def sample_profile_data() -> dict:
    """Sample profile data for testing."""
    return {
        "name": "test-profile",
        "description": "Test profile for unit tests",
        "preset": False,
        "version": "1.0",
        "settings": {
            "language": "English",
            "git": {
                "commit_convention": "conventional",
                "commit_language": "auto",
                "commit_language_rules": [],
            },
            "python": {
                "version": "3.12",
                "package_manager": "uv",
                "formatter": "ruff",
                "linter": "ruff",
                "type_checker": "mypy",
            },
            "opencode": {
                "commands": [
                    {
                        "name": "test-cmd",
                        "description": "Test command",
                        "template": "command/test.md",
                        "agent": "build",
                    }
                ],
                "agents": [
                    {
                        "name": "test-agent",
                        "description": "Test agent",
                        "mode": "agent",
                        "model": "gpt-4",
                        "temperature": 0.7,
                        "tools": ["read", "edit"],
                        "prompt": "You are a test agent.",
                    }
                ],
                "formatters": {},
            },
        },
    }


@pytest.fixture
def preset_profile_data() -> dict:
    """Sample preset profile data."""
    return {
        "name": "python-dev",
        "description": "Python development preset",
        "preset": True,
        "version": "1.0",
        "settings": {
            "language": "Korean",
            "git": {"commit_convention": "conventional"},
            "python": {"version": "3.12", "package_manager": "uv"},
            "opencode": {"commands": [], "agents": []},
        },
    }
