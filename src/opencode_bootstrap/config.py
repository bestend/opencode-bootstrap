from pathlib import Path
from typing import Any

import yaml


class Config:
    OPENCODE_DIR = Path.home() / ".config" / "opencode"
    BOOTSTRAP_DIR = Path.home() / ".config" / "opencode-bootstrap"
    PROFILES_DIR = BOOTSTRAP_DIR / "profiles"
    TEMPLATES_DIR = BOOTSTRAP_DIR / "templates"
    BACKUPS_DIR = BOOTSTRAP_DIR / "backups"

    def __init__(self) -> None:
        self._ensure_directories()
        self.config_file = self.BOOTSTRAP_DIR / "config.yaml"
        self._config: dict[str, Any] = self._load_config()

    def _ensure_directories(self) -> None:
        self.BOOTSTRAP_DIR.mkdir(parents=True, exist_ok=True)
        self.PROFILES_DIR.mkdir(exist_ok=True)
        self.TEMPLATES_DIR.mkdir(exist_ok=True)
        self.BACKUPS_DIR.mkdir(exist_ok=True)
        self.OPENCODE_DIR.mkdir(parents=True, exist_ok=True)

    def _load_config(self) -> dict[str, Any]:
        if not self.config_file.exists():
            default_config = {
                "version": "1.0",
                "current_profile": None,
                "profile_dir": "profiles",
                "settings": {
                    "auto_apply_on_cd": False,
                    "backup_before_apply": True,
                },
            }
            self._save_config(default_config)
            return default_config

        with open(self.config_file, encoding="utf-8") as f:
            return yaml.safe_load(f) or {}

    def _save_config(self, config: dict[str, Any]) -> None:
        with open(self.config_file, "w", encoding="utf-8") as f:
            yaml.dump(config, f, default_flow_style=False, allow_unicode=True)

    @property
    def current_profile(self) -> str | None:
        return self._config.get("current_profile")

    @current_profile.setter
    def current_profile(self, profile_name: str | None) -> None:
        self._config["current_profile"] = profile_name
        self._save_config(self._config)

    @property
    def backup_before_apply(self) -> bool:
        settings = self._config.get("settings", {})
        result = settings.get("backup_before_apply", True)
        return bool(result)

    def get_opencode_agents_path(self) -> Path:
        return self.OPENCODE_DIR / "AGENTS.md"

    def get_opencode_config_path(self) -> Path:
        return self.OPENCODE_DIR / "opencode.json"

    def get_opencode_command_dir(self) -> Path:
        return self.OPENCODE_DIR / "command"

    def get_opencode_agent_dir(self) -> Path:
        return self.OPENCODE_DIR / "agent"

    def get_opencode_skill_dir(self) -> Path:
        return self.OPENCODE_DIR / "skill"


def get_config() -> Config:
    return Config()
