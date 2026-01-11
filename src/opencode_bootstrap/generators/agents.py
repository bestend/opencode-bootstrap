from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader


def generate_agents(profile_data: dict[str, Any], output_dir: Path) -> list[Path]:
    settings = profile_data.get("settings", {})
    opencode_settings = settings.get("opencode", {})
    agents = opencode_settings.get("agents", [])

    if not agents:
        return []

    template_dir = Path(__file__).parent.parent / "templates"
    env = Environment(loader=FileSystemLoader(str(template_dir)))
    template = env.get_template("agent.md.j2")

    output_dir.mkdir(parents=True, exist_ok=True)
    created_files = []

    for agent in agents:
        agent_name = agent.get("name")
        if not agent_name:
            continue

        context = {
            "description": agent.get("description", ""),
            "mode": agent.get("mode", "subagent"),
            "model": agent.get("model"),
            "temperature": agent.get("temperature"),
            "tools": agent.get("tools", {}),
            "prompt": agent.get("prompt", ""),
        }

        rendered = template.render(**context)

        output_path = output_dir / f"{agent_name}.md"
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(rendered)

        created_files.append(output_path)

    return created_files
