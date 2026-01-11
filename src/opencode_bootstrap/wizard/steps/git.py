"""Git configuration step."""

from __future__ import annotations

from typing import Any

import questionary

from opencode_bootstrap.questions import (
    WIZARD_STYLE,
    console,
    print_choice_description,
    print_explanation,
)


def configure_git() -> dict[str, Any]:
    """Configure Git settings."""
    print_choice_description(
        {
            "Conventional": "feat:, fix:, docs: 등의 접두사 사용 (권장)",
            "Semantic": "Add, Fix, Update 등으로 시작",
            "Free": "자유 형식",
        }
    )

    convention = questionary.select(
        "Commit message convention:",
        choices=[
            questionary.Choice("📝 Conventional Commits (feat:, fix:, etc.)", value="conventional"),
            questionary.Choice("📝 Semantic (Add, Fix, Update)", value="semantic"),
            questionary.Choice("📝 Free form", value="free"),
        ],
        style=WIZARD_STYLE,
    ).ask()

    console.print(f"  [green]✓[/green] Commit convention: [cyan]{convention}[/cyan]")

    # Commit language
    print_explanation(
        "  Commit message language can be:\n"
        "    • Auto: Determined by remote URL (github.com → English, etc.)\n"
        "    • Korean: Always use Korean\n"
        "    • English: Always use English"
    )

    commit_lang = questionary.select(
        "Commit message language:",
        choices=[
            questionary.Choice("🌐 Auto (based on remote)", value="auto"),
            questionary.Choice("🇰🇷 Korean", value="korean"),
            questionary.Choice("🇺🇸 English", value="english"),
        ],
        style=WIZARD_STYLE,
    ).ask()

    console.print(f"  [green]✓[/green] Commit language: [cyan]{commit_lang}[/cyan]")

    return {
        "commit_convention": convention,
        "commit_language": commit_lang,
        "commit_language_rules": [
            {"pattern": "github.com", "language": "english"},
            {"pattern": "oss.navercorp.com", "language": "korean"},
        ],
    }
