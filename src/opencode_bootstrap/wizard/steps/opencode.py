"""OpenCode extensions configuration step."""

from __future__ import annotations

from typing import Any

import questionary

from opencode_bootstrap.questions import (
    WIZARD_STYLE,
    console,
)


def configure_opencode_extensions(primary_lang: str) -> dict[str, Any]:
    """Configure OpenCode extensions (commands, agents)."""
    # Default commands based on language
    default_commands = []

    if primary_lang in ("python", "multi"):
        default_commands.extend(
            [
                {
                    "name": "test",
                    "description": "Run tests with coverage",
                    "template": "Run pytest with coverage and suggest fixes for failures.",
                    "agent": "build",
                },
                {
                    "name": "lint",
                    "description": "Run linter and show issues",
                    "template": "Run ruff check and fix any issues.",
                    "agent": "build",
                },
                {
                    "name": "format",
                    "description": "Format code",
                    "template": "Format all Python files with ruff format.",
                    "agent": "build",
                },
            ]
        )

    if primary_lang in ("javascript", "multi"):
        default_commands.extend(
            [
                {
                    "name": "test",
                    "description": "Run tests",
                    "template": "Run vitest and suggest fixes for failures.",
                    "agent": "build",
                },
                {
                    "name": "lint",
                    "description": "Run ESLint",
                    "template": "Run eslint and fix any issues.",
                    "agent": "build",
                },
            ]
        )

    # Remove duplicates by name
    seen = set()
    unique_commands = []
    for cmd in default_commands:
        if cmd["name"] not in seen:
            seen.add(cmd["name"])
            unique_commands.append(cmd)
    default_commands = unique_commands

    # Ask about commands
    enable_commands = questionary.confirm(
        f"Enable default commands? ({', '.join('/' + c['name'] for c in default_commands[:3])}...)",
        default=True,
        style=WIZARD_STYLE,
    ).ask()

    if enable_commands:
        console.print(f"  [green]✓[/green] Commands: [cyan]{len(default_commands)} enabled[/cyan]")
    else:
        default_commands = []
        console.print("  [green]✓[/green] Commands: [cyan]None[/cyan]")

    # Default agents
    default_agents = [
        {
            "name": "code-reviewer",
            "description": "Reviews code for quality and best practices",
            "mode": "subagent",
            "model": "anthropic/claude-sonnet-4-20250514",
            "temperature": 0.1,
            "tools": {"write": False, "edit": False, "bash": False},
            "prompt": "You are a code reviewer. Focus on quality, bugs, performance, and security.",
        }
    ]

    enable_agents = questionary.confirm(
        "Enable code-reviewer agent? (Reviews your code for quality)",
        default=True,
        style=WIZARD_STYLE,
    ).ask()

    if enable_agents:
        console.print("  [green]✓[/green] Agents: [cyan]code-reviewer enabled[/cyan]")
    else:
        default_agents = []
        console.print("  [green]✓[/green] Agents: [cyan]None[/cyan]")

    return {
        "commands": default_commands if enable_commands else [],
        "agents": default_agents if enable_agents else [],
        "skills": [],
        "formatters": {},
    }
