from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader


def generate_agents_md(profile_data: dict[str, Any], output_path: Path) -> None:
    settings = profile_data.get("settings", {})

    template_dir = Path(__file__).parent.parent / "templates"
    env = Environment(
        loader=FileSystemLoader(str(template_dir)), trim_blocks=True, lstrip_blocks=True
    )
    template = env.get_template("AGENTS.md.j2")

    context = {
        "language": settings.get("language", "Korean"),
        "commit_convention": settings.get("git", {}).get("commit_convention", "conventional"),
        "commit_language": settings.get("git", {}).get("commit_language", "auto"),
        "commit_language_rules": settings.get("git", {}).get("commit_language_rules", []),
    }

    if "python" in settings:
        python_settings = settings["python"]
        context["python"] = python_settings
        if python_settings.get("pre_commit_checks", {}).get("enabled", False):
            context["pre_commit_checks"] = python_settings["pre_commit_checks"].get("commands", [])

    if "javascript" in settings:
        js_settings = settings["javascript"]
        context["javascript"] = js_settings
        if js_settings.get("pre_commit_checks", {}).get("enabled", False):
            context["pre_commit_checks"] = js_settings["pre_commit_checks"].get("commands", [])

    if "go" in settings:
        go_settings = settings["go"]
        context["go"] = go_settings
        if go_settings.get("pre_commit_checks", {}).get("enabled", False):
            context["pre_commit_checks"] = go_settings["pre_commit_checks"].get("commands", [])

    if "rust" in settings:
        rust_settings = settings["rust"]
        context["rust"] = rust_settings
        if rust_settings.get("pre_commit_checks", {}).get("enabled", False):
            context["pre_commit_checks"] = rust_settings["pre_commit_checks"].get("commands", [])

    rendered = template.render(**context)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(rendered)
