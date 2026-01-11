"""Tests for config module."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from opencode_bootstrap.config import Config


class TestConfig:
    """Test Config class."""

    def test_directories_created(self, config: Config, mock_home: Path) -> None:
        """Test that all required directories are created."""
        assert config.BOOTSTRAP_DIR.exists()
        assert config.PROFILES_DIR.exists()
        assert config.TEMPLATES_DIR.exists()
        assert config.BACKUPS_DIR.exists()
        assert config.OPENCODE_DIR.exists()

    def test_default_config_created(self, config: Config) -> None:
        """Test that default config file is created."""
        assert config.config_file.exists()

    def test_current_profile_setter(self, config: Config) -> None:
        """Test setting current_profile."""
        config.current_profile = "test-profile"
        assert config.current_profile == "test-profile"

        # Reload config to verify persistence
        from opencode_bootstrap.config import Config

        new_config = Config()
        assert new_config.current_profile == "test-profile"

    def test_backup_before_apply_default_true(self, config: Config) -> None:
        """Test that backup_before_apply defaults to True."""
        assert config.backup_before_apply is True

    def test_opencode_paths_structure(self, config: Config) -> None:
        """Test OpenCode path getters return correct structure."""
        agents_path = config.get_opencode_agents_path()
        assert agents_path.name == "AGENTS.md"
        assert "opencode" in str(agents_path)

        config_path = config.get_opencode_config_path()
        assert config_path.name == "opencode.json"

        command_dir = config.get_opencode_command_dir()
        assert command_dir.name == "command"

        agent_dir = config.get_opencode_agent_dir()
        assert agent_dir.name == "agent"


class TestGetConfig:
    """Test get_config function."""

    def test_get_config_returns_config(self, mock_home: Path) -> None:
        """Test that get_config returns a Config instance."""
        from opencode_bootstrap.config import Config, get_config

        config = get_config()
        assert isinstance(config, Config)
