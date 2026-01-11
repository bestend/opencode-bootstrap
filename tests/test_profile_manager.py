"""Tests for ProfileManager."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from opencode_bootstrap.profiles.manager import ProfileManager

if TYPE_CHECKING:
    from opencode_bootstrap.config import Config


class TestProfileManager:
    """Test ProfileManager class."""

    def test_list_profiles_returns_structure(self, config: Config) -> None:
        """Test that list_profiles returns proper structure."""
        manager = ProfileManager(config)
        profiles = manager.list_profiles()

        assert "presets" in profiles
        assert "custom" in profiles
        assert isinstance(profiles["presets"], dict)
        assert isinstance(profiles["custom"], dict)

    def test_list_profiles_includes_presets(self, config: Config) -> None:
        """Test that list_profiles includes built-in presets."""
        manager = ProfileManager(config)
        profiles = manager.list_profiles()

        # Should have at least one preset (from data/presets)
        assert len(profiles["presets"]) >= 1

    def test_load_profile_builtin(self, config: Config) -> None:
        """Test loading a built-in preset profile."""
        manager = ProfileManager(config)

        # Load python-dev preset (should exist)
        profile = manager.load_profile("python-dev")
        assert profile is not None
        assert profile["name"] == "python-dev"
        assert profile.get("preset", False) is True

    def test_load_profile_not_found(self, config: Config) -> None:
        """Test loading a non-existent profile returns None."""
        manager = ProfileManager(config)
        profile = manager.load_profile("non-existent-profile")
        assert profile is None

    def test_save_profile(self, config: Config, sample_profile_data: dict) -> None:
        """Test saving a custom profile."""
        manager = ProfileManager(config)
        path = manager.save_profile("my-test", sample_profile_data)

        assert path.exists()
        assert path.name == "my-test.yaml"

        # Load and verify
        loaded = manager.load_profile("my-test")
        assert loaded is not None
        assert loaded["name"] == "test-profile"

    def test_save_profile_removes_preset_flag(
        self, config: Config, preset_profile_data: dict
    ) -> None:
        """Test that saving a preset profile removes preset flag."""
        manager = ProfileManager(config)
        manager.save_profile("custom-save", preset_profile_data)

        loaded = manager.load_profile("custom-save")
        assert loaded is not None
        assert loaded.get("preset", True) is False

    def test_delete_profile(self, config: Config, sample_profile_data: dict) -> None:
        """Test deleting a custom profile."""
        manager = ProfileManager(config)
        manager.save_profile("to-delete", sample_profile_data)

        assert manager.profile_exists("to-delete")

        result = manager.delete_profile("to-delete")
        assert result is True
        assert not manager.profile_exists("to-delete")

    def test_delete_profile_not_found(self, config: Config) -> None:
        """Test deleting a non-existent profile returns False."""
        manager = ProfileManager(config)
        result = manager.delete_profile("non-existent")
        assert result is False

    def test_delete_preset_raises_error(self, config: Config, preset_profile_data: dict) -> None:
        """Test that deleting a preset profile raises an error."""
        manager = ProfileManager(config)

        # Save as preset in custom dir (simulating a preset)
        preset_profile_data["preset"] = True
        manager.save_profile("fake-preset", preset_profile_data)

        # Manually set preset flag back (save_profile removes it)
        import yaml

        profile_path = config.PROFILES_DIR / "fake-preset.yaml"
        with open(profile_path) as f:
            data = yaml.safe_load(f)
        data["preset"] = True
        with open(profile_path, "w") as f:
            yaml.dump(data, f)

        with pytest.raises(ValueError, match="Cannot delete preset"):
            manager.delete_profile("fake-preset")

    def test_clone_profile(self, config: Config) -> None:
        """Test cloning a profile."""
        manager = ProfileManager(config)

        # Clone built-in preset
        path = manager.clone_profile("python-dev", "my-python")

        assert path.exists()
        loaded = manager.load_profile("my-python")
        assert loaded is not None
        assert loaded["name"] == "my-python"
        assert loaded.get("preset", True) is False
        assert "Cloned from python-dev" in loaded.get("description", "")

    def test_clone_profile_not_found(self, config: Config) -> None:
        """Test cloning a non-existent profile raises error."""
        manager = ProfileManager(config)

        with pytest.raises(ValueError, match="Source profile not found"):
            manager.clone_profile("non-existent", "target")

    def test_profile_exists(self, config: Config, sample_profile_data: dict) -> None:
        """Test profile_exists method."""
        manager = ProfileManager(config)

        # Use UUID to avoid collision with other tests
        import uuid

        unique_name = f"profile-exists-{uuid.uuid4().hex[:8]}"
        assert not manager.profile_exists(unique_name)

        manager.save_profile(unique_name, sample_profile_data)
        assert manager.profile_exists(unique_name)

    def test_get_preset_profiles(self, config: Config) -> None:
        """Test getting list of preset profiles."""
        manager = ProfileManager(config)
        presets = manager.get_preset_profiles()

        assert isinstance(presets, list)
        assert "python-dev" in presets

    def test_create_backup(self, config: Config) -> None:
        """Test creating a backup."""
        manager = ProfileManager(config)

        # Create some files to backup
        agents_path = config.get_opencode_agents_path()
        agents_path.write_text("# Test AGENTS.md")

        config_path = config.get_opencode_config_path()
        config_path.write_text('{"test": true}')

        command_dir = config.get_opencode_command_dir()
        command_dir.mkdir(parents=True, exist_ok=True)
        (command_dir / "test.md").write_text("# Test command")

        # Create backup
        backup_dir = manager.create_backup()

        assert backup_dir.exists()
        assert (backup_dir / "AGENTS.md").exists()
        assert (backup_dir / "opencode.json").exists()
        assert (backup_dir / "command" / "test.md").exists()

    def test_create_backup_empty_config(self, config: Config) -> None:
        """Test creating a backup with no existing config."""
        manager = ProfileManager(config)

        # Ensure no files exist
        agents_path = config.get_opencode_agents_path()
        if agents_path.exists():
            agents_path.unlink()

        # Should still create backup dir
        backup_dir = manager.create_backup()
        assert backup_dir.exists()
