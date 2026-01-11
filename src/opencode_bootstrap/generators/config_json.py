from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader


def generate_opencode_json(profile_data: dict[str, Any], output_path: Path) -> None:
    settings = profile_data.get("settings", {})
    opencode_settings = settings.get("opencode", {})

    template_dir = Path(__file__).parent.parent / "templates"
    env = Environment(loader=FileSystemLoader(str(template_dir)))
    template = env.get_template("opencode.json.j2")

    context = {
        "formatters": opencode_settings.get("formatters", {}),
        "permissions": {},
    }

    rendered = template.render(**context)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(rendered)
