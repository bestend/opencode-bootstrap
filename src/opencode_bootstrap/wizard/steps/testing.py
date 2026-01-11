"""Testing configuration step."""

from __future__ import annotations

from typing import Any

import questionary

from opencode_bootstrap.questions import (
    WIZARD_STYLE,
    console,
    print_explanation,
)


def configure_testing(primary_lang: str) -> dict[str, Any]:
    """Configure testing settings."""
    print_explanation(
        "Configure your testing preferences.\n  This affects how OpenCode runs and suggests tests."
    )

    # Test framework based on language
    if primary_lang == "python":
        test_framework = questionary.select(
            "Test framework:",
            choices=[
                questionary.Choice("🧪 pytest (Recommended)", value="pytest"),
                questionary.Choice("🧪 unittest", value="unittest"),
                questionary.Choice("🧪 nose2", value="nose2"),
            ],
            style=WIZARD_STYLE,
        ).ask()
    elif primary_lang == "javascript":
        test_framework = questionary.select(
            "Test framework:",
            choices=[
                questionary.Choice("🧪 vitest (Recommended)", value="vitest"),
                questionary.Choice("🧪 jest", value="jest"),
                questionary.Choice("🧪 mocha", value="mocha"),
            ],
            style=WIZARD_STYLE,
        ).ask()
    elif primary_lang == "go":
        test_framework = "go test"
    elif primary_lang == "rust":
        test_framework = "cargo test"
    else:
        test_framework = questionary.select(
            "Test framework:",
            choices=[
                questionary.Choice("🧪 pytest (Python)", value="pytest"),
                questionary.Choice("🧪 vitest (JavaScript)", value="vitest"),
                questionary.Choice("🧪 go test (Go)", value="go test"),
                questionary.Choice("🧪 cargo test (Rust)", value="cargo test"),
            ],
            style=WIZARD_STYLE,
        ).ask()

    console.print(f"  [green]✓[/green] Test framework: [cyan]{test_framework}[/cyan]")

    # Coverage
    coverage = questionary.select(
        "Code coverage requirement:",
        choices=[
            questionary.Choice("📊 80% (Recommended)", value="80"),
            questionary.Choice("📊 90% (Strict)", value="90"),
            questionary.Choice("📊 70% (Lenient)", value="70"),
            questionary.Choice("📊 No requirement", value="none"),
        ],
        style=WIZARD_STYLE,
    ).ask()

    if coverage != "none":
        console.print(f"  [green]✓[/green] Coverage threshold: [cyan]{coverage}%[/cyan]")
    else:
        console.print("  [green]✓[/green] Coverage: [cyan]No threshold[/cyan]")

    # Test before commit
    test_before_commit = questionary.confirm(
        "Run tests before commit?",
        default=True,
        style=WIZARD_STYLE,
    ).ask()

    console.print(
        f"  [green]✓[/green] Test before commit: [cyan]{'Yes' if test_before_commit else 'No'}[/cyan]"
    )

    return {
        "framework": test_framework,
        "coverage_threshold": coverage if coverage != "none" else None,
        "test_before_commit": test_before_commit,
    }
