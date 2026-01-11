"""AI style and documentation configuration steps."""

from __future__ import annotations

from typing import Any

import questionary

from opencode_bootstrap.questions import (
    WIZARD_STYLE,
    console,
    print_choice_description,
    print_explanation,
)


def configure_ai_style() -> dict[str, Any]:
    """Configure AI response style preferences."""
    print_explanation(
        "Configure how the AI should respond to you.\n"
        "  This affects verbosity, code comments, and explanation depth."
    )

    # Verbosity
    print_choice_description(
        {
            "concise": "짧고 간결한 응답. 요점만 전달.",
            "balanced": "적절한 설명과 함께 응답 (권장).",
            "verbose": "자세한 설명과 추가 컨텍스트 제공.",
        }
    )

    verbosity = questionary.select(
        "Response style:",
        choices=[
            questionary.Choice("💬 Concise - Short and to the point", value="concise"),
            questionary.Choice("💬 Balanced (Recommended)", value="balanced"),
            questionary.Choice("💬 Verbose - Detailed explanations", value="verbose"),
        ],
        style=WIZARD_STYLE,
    ).ask()

    console.print(f"  [green]✓[/green] Response style: [cyan]{verbosity}[/cyan]")

    # Code comments
    code_comments = questionary.select(
        "Code comment level:",
        choices=[
            questionary.Choice("📝 Minimal - Only complex logic", value="minimal"),
            questionary.Choice(
                "📝 Moderate - Key functions and logic (Recommended)", value="moderate"
            ),
            questionary.Choice("📝 Extensive - Detailed comments throughout", value="extensive"),
        ],
        style=WIZARD_STYLE,
    ).ask()

    console.print(f"  [green]✓[/green] Code comments: [cyan]{code_comments}[/cyan]")

    # Explanation preference
    explain_changes = questionary.confirm(
        "Always explain code changes?",
        default=True,
        style=WIZARD_STYLE,
    ).ask()

    console.print(
        f"  [green]✓[/green] Explain changes: [cyan]{'Yes' if explain_changes else 'No'}[/cyan]"
    )

    # Proactive suggestions
    proactive = questionary.confirm(
        "Allow proactive suggestions (refactoring, improvements)?",
        default=True,
        style=WIZARD_STYLE,
    ).ask()

    console.print(
        f"  [green]✓[/green] Proactive suggestions: [cyan]{'Yes' if proactive else 'No'}[/cyan]"
    )

    return {
        "verbosity": verbosity,
        "code_comments": code_comments,
        "explain_changes": explain_changes,
        "proactive_suggestions": proactive,
    }


def configure_documentation() -> dict[str, Any]:
    """Configure documentation style preferences."""
    print_explanation(
        "Configure documentation preferences.\n  This affects how the AI writes docs and comments."
    )

    # Docstring format
    print_choice_description(
        {
            "google": "Google 스타일 docstring (권장)",
            "numpy": "NumPy 스타일 docstring",
            "sphinx": "Sphinx reStructuredText 스타일",
            "none": "특별한 형식 없음",
        }
    )

    docstring_format = questionary.select(
        "Docstring format:",
        choices=[
            questionary.Choice("📖 Google style (Recommended)", value="google"),
            questionary.Choice("📖 NumPy style", value="numpy"),
            questionary.Choice("📖 Sphinx/reST", value="sphinx"),
            questionary.Choice("📖 No specific format", value="none"),
        ],
        style=WIZARD_STYLE,
    ).ask()

    console.print(f"  [green]✓[/green] Docstring format: [cyan]{docstring_format}[/cyan]")

    # Type hints
    type_hints = questionary.confirm(
        "Always include type hints? (Python)",
        default=True,
        style=WIZARD_STYLE,
    ).ask()

    console.print(f"  [green]✓[/green] Type hints: [cyan]{'Yes' if type_hints else 'No'}[/cyan]")

    # README generation
    readme_style = questionary.select(
        "README style preference:",
        choices=[
            questionary.Choice("📄 Minimal - Just the basics", value="minimal"),
            questionary.Choice(
                "📄 Standard - Installation, usage, examples (Recommended)", value="standard"
            ),
            questionary.Choice(
                "📄 Comprehensive - Full docs with badges, contributing, etc.",
                value="comprehensive",
            ),
        ],
        style=WIZARD_STYLE,
    ).ask()

    console.print(f"  [green]✓[/green] README style: [cyan]{readme_style}[/cyan]")

    return {
        "docstring_format": docstring_format,
        "type_hints": type_hints,
        "readme_style": readme_style,
    }
