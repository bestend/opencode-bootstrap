"""Language-specific configuration steps."""

from __future__ import annotations

from typing import Any

import questionary

from opencode_bootstrap.questions import (
    WIZARD_STYLE,
    console,
    print_choice_description,
    print_explanation,
)


def configure_python() -> dict[str, Any]:
    """Configure Python-specific settings."""
    print_explanation(
        "Let's configure your Python development environment.\n"
        "  Choose the tools you prefer for each task."
    )

    # Package Manager
    print_choice_description(
        {
            "uv": "최신 고속 패키지 매니저 (권장)",
            "pip": "기본 패키지 매니저",
            "poetry": "의존성 관리 + 패키징",
            "pipenv": "가상환경 + 의존성 관리",
        }
    )

    pkg_manager = questionary.select(
        "Package manager:",
        choices=[
            questionary.Choice("📦 uv (Recommended - Fast & Modern)", value="uv"),
            questionary.Choice("📦 pip (Standard)", value="pip"),
            questionary.Choice("📦 poetry", value="poetry"),
            questionary.Choice("📦 pipenv", value="pipenv"),
        ],
        style=WIZARD_STYLE,
    ).ask()

    console.print(f"  [green]✓[/green] Package manager: [cyan]{pkg_manager}[/cyan]")

    # Formatter
    print_choice_description(
        {
            "ruff": "초고속 Python 린터/포매터 (권장)",
            "black": "인기 있는 코드 포매터",
            "autopep8": "PEP8 스타일 포매터",
        }
    )

    formatter = questionary.select(
        "Code formatter:",
        choices=[
            questionary.Choice("✨ ruff format (Recommended - Fastest)", value="ruff"),
            questionary.Choice("✨ black", value="black"),
            questionary.Choice("✨ autopep8", value="autopep8"),
        ],
        style=WIZARD_STYLE,
    ).ask()

    console.print(f"  [green]✓[/green] Formatter: [cyan]{formatter}[/cyan]")

    # Linter
    linter = questionary.select(
        "Linter:",
        choices=[
            questionary.Choice("🔍 ruff (Recommended - All-in-one)", value="ruff"),
            questionary.Choice("🔍 flake8", value="flake8"),
            questionary.Choice("🔍 pylint", value="pylint"),
        ],
        style=WIZARD_STYLE,
    ).ask()

    console.print(f"  [green]✓[/green] Linter: [cyan]{linter}[/cyan]")

    # Type Checker
    type_checker = questionary.select(
        "Type checker:",
        choices=[
            questionary.Choice("🔎 mypy (Recommended)", value="mypy"),
            questionary.Choice("🔎 pyright (Fast, VS Code integrated)", value="pyright"),
            questionary.Choice("🔎 ty (Astral - Extremely fast, experimental)", value="ty"),
            questionary.Choice("❌ None", value="none"),
        ],
        style=WIZARD_STYLE,
    ).ask()

    console.print(f"  [green]✓[/green] Type checker: [cyan]{type_checker}[/cyan]")

    # Pre-commit checks
    pre_commit = questionary.confirm(
        "Enable pre-commit checks? (format → lint → type check before commit)",
        default=True,
        style=WIZARD_STYLE,
    ).ask()

    console.print(
        f"  [green]✓[/green] Pre-commit: [cyan]{'Enabled' if pre_commit else 'Disabled'}[/cyan]"
    )

    # Build pre-commit commands based on selections
    pre_commit_commands = []
    if pre_commit:
        if pkg_manager == "uv":
            if formatter == "ruff":
                pre_commit_commands.append("uvx ruff format .")
            elif formatter == "black":
                pre_commit_commands.append("uvx black .")
            if linter == "ruff":
                pre_commit_commands.append("uvx ruff check --fix .")
            elif linter == "flake8":
                pre_commit_commands.append("uvx flake8 .")
            if type_checker == "mypy":
                pre_commit_commands.append("uvx mypy .")
            elif type_checker == "pyright":
                pre_commit_commands.append("uvx pyright .")
            elif type_checker == "ty":
                pre_commit_commands.append("uvx ty check .")

    return {
        "version": "3.12",
        "package_manager": pkg_manager,
        "formatter": formatter,
        "linter": linter,
        "type_checker": type_checker,
        "pre_commit_checks": {
            "enabled": pre_commit,
            "commands": pre_commit_commands,
        },
        "test_framework": "pytest",
    }


def configure_javascript() -> dict[str, Any]:
    """Configure JavaScript/TypeScript settings."""
    print_explanation(
        "Let's configure your JavaScript/TypeScript environment.\n"
        "  Choose the tools you prefer for each task."
    )

    # Package Manager
    print_choice_description(
        {
            "pnpm": "빠르고 효율적인 패키지 매니저 (권장)",
            "npm": "기본 패키지 매니저",
            "yarn": "Facebook의 패키지 매니저",
            "bun": "초고속 JavaScript 런타임 + 패키지 매니저",
        }
    )

    pkg_manager = questionary.select(
        "Package manager:",
        choices=[
            questionary.Choice("📦 pnpm (Recommended - Fast & Efficient)", value="pnpm"),
            questionary.Choice("📦 npm (Standard)", value="npm"),
            questionary.Choice("📦 yarn", value="yarn"),
            questionary.Choice("📦 bun (Fast runtime)", value="bun"),
        ],
        style=WIZARD_STYLE,
    ).ask()

    console.print(f"  [green]✓[/green] Package manager: [cyan]{pkg_manager}[/cyan]")

    # Formatter
    formatter = questionary.select(
        "Code formatter:",
        choices=[
            questionary.Choice("✨ prettier (Recommended)", value="prettier"),
            questionary.Choice("✨ biome (Fast)", value="biome"),
        ],
        style=WIZARD_STYLE,
    ).ask()

    console.print(f"  [green]✓[/green] Formatter: [cyan]{formatter}[/cyan]")

    # Linter
    linter = questionary.select(
        "Linter:",
        choices=[
            questionary.Choice("🔍 eslint (Recommended)", value="eslint"),
            questionary.Choice("🔍 biome (Fast, all-in-one)", value="biome"),
        ],
        style=WIZARD_STYLE,
    ).ask()

    console.print(f"  [green]✓[/green] Linter: [cyan]{linter}[/cyan]")

    # TypeScript
    use_typescript = questionary.confirm(
        "Use TypeScript?",
        default=True,
        style=WIZARD_STYLE,
    ).ask()

    console.print(
        f"  [green]✓[/green] TypeScript: [cyan]{'Enabled' if use_typescript else 'Disabled'}[/cyan]"
    )

    return {
        "package_manager": pkg_manager,
        "formatter": formatter,
        "linter": linter,
        "typescript": use_typescript,
        "test_framework": "vitest",
    }


def configure_go() -> dict[str, Any]:
    """Configure Go settings."""
    print_explanation(
        "Let's configure your Go development environment.\n"
        "  Go has standardized tools, so configuration is minimal."
    )

    # Linter
    linter = questionary.select(
        "Linter:",
        choices=[
            questionary.Choice(
                "🔍 golangci-lint (Recommended - All-in-one)", value="golangci-lint"
            ),
            questionary.Choice("🔍 staticcheck", value="staticcheck"),
            questionary.Choice("🔍 go vet (Built-in)", value="go-vet"),
        ],
        style=WIZARD_STYLE,
    ).ask()

    console.print(f"  [green]✓[/green] Linter: [cyan]{linter}[/cyan]")

    return {
        "formatter": "gofmt",
        "linter": linter,
        "test_framework": "go test",
    }


def configure_rust() -> dict[str, Any]:
    """Configure Rust settings."""
    print_explanation(
        "Rust uses standardized tools: rustfmt for formatting and clippy for linting.\n"
        "  No additional configuration needed."
    )

    console.print("  [green]✓[/green] Formatter: [cyan]rustfmt[/cyan]")
    console.print("  [green]✓[/green] Linter: [cyan]clippy[/cyan]")

    return {
        "formatter": "rustfmt",
        "linter": "clippy",
        "test_framework": "cargo test",
    }
