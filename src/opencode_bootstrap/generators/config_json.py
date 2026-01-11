import json
from pathlib import Path
from typing import Any


def _load_existing_config(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {}


def _merge_formatters(existing: dict[str, Any], new_formatters: dict[str, Any]) -> dict[str, Any]:
    result = existing.copy()
    for name, fmt_config in new_formatters.items():
        result[name] = {
            "command": fmt_config.get("command", ""),
            "extensions": fmt_config.get("extensions", []),
        }
    return result


def generate_opencode_json(profile_data: dict[str, Any], output_path: Path) -> None:
    settings = profile_data.get("settings", {})
    opencode_settings = settings.get("opencode", {})

    existing_config = _load_existing_config(output_path)

    config: dict[str, Any] = {
        "$schema": existing_config.get("$schema", "https://opencode.ai/config.json"),
        "theme": existing_config.get("theme", "opencode"),
        "autoupdate": existing_config.get("autoupdate", True),
    }

    for key, value in existing_config.items():
        if key not in config:
            config[key] = value

    formatters = opencode_settings.get("formatters", {})
    if formatters:
        config["formatter"] = _merge_formatters(config.get("formatter", {}), formatters)

    permissions = opencode_settings.get("permissions", {})
    if permissions:
        existing_permissions = config.get("permission", {})
        existing_permissions.update(permissions)
        config["permission"] = existing_permissions

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
        f.write("\n")
