"""Summary display functions."""

from __future__ import annotations

from typing import Any

from rich.panel import Panel

from opencode_bootstrap.questions import console


def print_summary(profile_data: dict[str, Any]) -> None:
    """Print configuration summary."""
    settings = profile_data.get("settings", {})

    console.print(
        Panel(
            build_summary_text(settings),
            title="📋 Configuration Summary",
            border_style="cyan",
        )
    )


def build_summary_text(settings: dict[str, Any]) -> str:
    """Build summary text for display."""
    lines = []

    # General
    lines.append(f"[bold]Language:[/bold] {settings.get('language', 'Korean')}")

    # Git
    git = settings.get("git", {})
    if git:
        lines.append(f"[bold]Git Convention:[/bold] {git.get('commit_convention', 'conventional')}")
        lines.append(f"[bold]Commit Language:[/bold] {git.get('commit_language', 'auto')}")

    # Python
    if "python" in settings:
        py = settings["python"]
        lines.append("")
        lines.append("[bold cyan]Python:[/bold cyan]")
        lines.append(f"  Package Manager: {py.get('package_manager', 'uv')}")
        lines.append(f"  Formatter: {py.get('formatter', 'ruff')}")
        lines.append(f"  Linter: {py.get('linter', 'ruff')}")
        lines.append(f"  Type Checker: {py.get('type_checker', 'mypy')}")

    # JavaScript
    if "javascript" in settings:
        js = settings["javascript"]
        lines.append("")
        lines.append("[bold yellow]JavaScript/TypeScript:[/bold yellow]")
        lines.append(f"  Package Manager: {js.get('package_manager', 'pnpm')}")
        lines.append(f"  Formatter: {js.get('formatter', 'prettier')}")
        lines.append(f"  Linter: {js.get('linter', 'eslint')}")

    # Go
    if "go" in settings:
        go = settings["go"]
        lines.append("")
        lines.append("[bold blue]Go:[/bold blue]")
        lines.append(f"  Linter: {go.get('linter', 'golangci-lint')}")

    # Rust
    if "rust" in settings:
        lines.append("")
        lines.append("[bold red]Rust:[/bold red]")
        lines.append("  Using rustfmt + clippy")

    # OpenCode extensions
    opencode = settings.get("opencode", {})
    if opencode:
        commands = opencode.get("commands", [])
        agents = opencode.get("agents", [])
        lines.append("")
        lines.append("[bold green]OpenCode Extensions:[/bold green]")
        if commands:
            cmd_names = ", ".join(f"/{c['name']}" for c in commands[:5])
            lines.append(f"  Commands: {cmd_names}")
        if agents:
            agent_names = ", ".join(a["name"] for a in agents)
            lines.append(f"  Agents: {agent_names}")

    # Testing
    testing = settings.get("testing", {})
    if testing:
        lines.append("")
        lines.append("[bold magenta]Testing:[/bold magenta]")
        lines.append(f"  Framework: {testing.get('framework', 'N/A')}")
        if testing.get("coverage_threshold"):
            lines.append(f"  Coverage: {testing.get('coverage_threshold')}%")
        lines.append(
            f"  Test before commit: {'Yes' if testing.get('test_before_commit') else 'No'}"
        )

    # AI Style
    ai_style = settings.get("ai_style", {})
    if ai_style:
        lines.append("")
        lines.append("[bold white]AI Style:[/bold white]")
        lines.append(f"  Verbosity: {ai_style.get('verbosity', 'balanced')}")
        lines.append(f"  Code comments: {ai_style.get('code_comments', 'moderate')}")
        lines.append(f"  Proactive: {'Yes' if ai_style.get('proactive_suggestions') else 'No'}")

    # Documentation
    docs = settings.get("documentation", {})
    if docs:
        lines.append("")
        lines.append("[bold cyan]Documentation:[/bold cyan]")
        lines.append(f"  Docstring: {docs.get('docstring_format', 'google')}")
        lines.append(f"  Type hints: {'Yes' if docs.get('type_hints') else 'No'}")
        lines.append(f"  README style: {docs.get('readme_style', 'standard')}")

    # Security
    security = settings.get("security", {})
    if security:
        lines.append("")
        lines.append("[bold red]Security:[/bold red]")
        patterns_count = len(security.get("sensitive_patterns", []))
        lines.append(f"  Sensitive patterns: {patterns_count}")
        lines.append(f"  Secret scanning: {'Yes' if security.get('scan_for_secrets') else 'No'}")
        lines.append(f"  Env handling: {security.get('env_handling', 'never')}")

    # Skills
    skills_config = settings.get("skills", {})
    if skills_config:
        selected = skills_config.get("selected", [])
        if selected:
            lines.append("")
            lines.append("[bold magenta]Claude Skills:[/bold magenta]")
            lines.append(f"  Skills to install: {len(selected)}")
            skill_names = ", ".join(selected[:5])
            if len(selected) > 5:
                skill_names += f" (+{len(selected) - 5} more)"
            lines.append(f"  {skill_names}")

    return "\n".join(lines)
