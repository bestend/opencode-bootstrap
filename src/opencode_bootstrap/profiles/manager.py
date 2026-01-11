from datetime import datetime
from pathlib import Path
from typing import Any

import yaml

from opencode_bootstrap.config import Config


class ProfileManager:
    def __init__(self, config: Config) -> None:
        self.config = config
        self.profiles_dir = config.PROFILES_DIR

    def list_profiles(self) -> dict[str, dict[str, Any]]:
        profiles = {"presets": {}, "custom": {}}

        builtin_dir = Path(__file__).parent.parent / "data" / "presets"
        if builtin_dir.exists():
            for profile_file in builtin_dir.glob("*.yaml"):
                profile_data = self.load_profile(profile_file.stem)
                if profile_data:
                    profiles["presets"][profile_file.stem] = profile_data

        for profile_file in self.profiles_dir.glob("*.yaml"):
            profile_data = self.load_profile(profile_file.stem)
            if profile_data:
                if profile_data.get("preset", False):
                    profiles["presets"][profile_file.stem] = profile_data
                else:
                    profiles["custom"][profile_file.stem] = profile_data

        return profiles

    def load_profile(self, profile_name: str) -> dict[str, Any] | None:
        profile_path = self.profiles_dir / f"{profile_name}.yaml"

        if not profile_path.exists():
            builtin_path = (
                Path(__file__).parent.parent / "data" / "presets" / f"{profile_name}.yaml"
            )
            if builtin_path.exists():
                profile_path = builtin_path
            else:
                return None

        with open(profile_path, encoding="utf-8") as f:
            return yaml.safe_load(f)

    def save_profile(self, profile_name: str, profile_data: dict[str, Any]) -> Path:
        profile_path = self.profiles_dir / f"{profile_name}.yaml"

        if "preset" in profile_data and profile_data["preset"]:
            profile_data["preset"] = False

        with open(profile_path, "w", encoding="utf-8") as f:
            yaml.dump(profile_data, f, default_flow_style=False, allow_unicode=True)

        return profile_path

    def delete_profile(self, profile_name: str) -> bool:
        profile_path = self.profiles_dir / f"{profile_name}.yaml"

        if not profile_path.exists():
            return False

        profile_data = self.load_profile(profile_name)
        if profile_data and profile_data.get("preset", False):
            raise ValueError(f"Cannot delete preset profile: {profile_name}")

        profile_path.unlink()
        return True

    def clone_profile(self, source_name: str, target_name: str) -> Path:
        source_data = self.load_profile(source_name)
        if not source_data:
            raise ValueError(f"Source profile not found: {source_name}")

        source_data["name"] = target_name
        source_data["preset"] = False

        if "description" in source_data:
            source_data["description"] = f"Cloned from {source_name}"

        return self.save_profile(target_name, source_data)

    def profile_exists(self, profile_name: str) -> bool:
        return self.load_profile(profile_name) is not None

    def get_preset_profiles(self) -> list[str]:
        presets = []
        preset_dir = Path(__file__).parent.parent / "data" / "presets"

        if preset_dir.exists():
            presets = [f.stem for f in preset_dir.glob("*.yaml")]

        return presets

    def create_backup(self) -> Path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = self.config.BACKUPS_DIR / timestamp
        backup_dir.mkdir(parents=True, exist_ok=True)

        import shutil

        agents_md = self.config.get_opencode_agents_path()
        if agents_md.exists():
            shutil.copy2(agents_md, backup_dir / "AGENTS.md")

        config_json = self.config.get_opencode_config_path()
        if config_json.exists():
            shutil.copy2(config_json, backup_dir / "opencode.json")

        command_dir = self.config.get_opencode_command_dir()
        if command_dir.exists():
            shutil.copytree(command_dir, backup_dir / "command", dirs_exist_ok=True)

        agent_dir = self.config.get_opencode_agent_dir()
        if agent_dir.exists():
            shutil.copytree(agent_dir, backup_dir / "agent", dirs_exist_ok=True)

        skill_dir = self.config.get_opencode_skill_dir()
        if skill_dir.exists():
            shutil.copytree(skill_dir, backup_dir / "skill", dirs_exist_ok=True)

        return backup_dir
