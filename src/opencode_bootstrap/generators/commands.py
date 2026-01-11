from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader


def generate_commands(profile_data: dict[str, Any], output_dir: Path) -> list[Path]:
    settings = profile_data.get("settings", {})
    opencode_settings = settings.get("opencode", {})
    commands = opencode_settings.get("commands", [])

    if not commands:
        return []

    template_dir = Path(__file__).parent.parent / "templates"
    env = Environment(loader=FileSystemLoader(str(template_dir)))
    template = env.get_template("command.md.j2")

    output_dir.mkdir(parents=True, exist_ok=True)
    created_files = []

    for command in commands:
        command_name = command.get("name")
        if not command_name:
            continue

        context = {
            "description": command.get("description", ""),
            "agent": command.get("agent"),
            "model": command.get("model"),
            "subtask": command.get("subtask"),
            "template": command.get("template", ""),
        }

        rendered = template.render(**context)

        output_path = output_dir / f"{command_name}.md"
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(rendered)

        created_files.append(output_path)

    return created_files
