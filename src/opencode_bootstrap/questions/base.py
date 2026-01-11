"""Base question utilities and shared styles for wizard."""

from __future__ import annotations

from typing import Any

import questionary
from questionary import Style
from rich.console import Console

console = Console()

# Custom style for questionary (powerlevel10k-inspired)
WIZARD_STYLE = Style(
    [
        ("qmark", "fg:cyan bold"),
        ("question", "bold"),
        ("answer", "fg:cyan bold"),
        ("pointer", "fg:cyan bold"),
        ("highlighted", "fg:cyan bold"),
        ("selected", "fg:green"),
        ("separator", "fg:gray"),
        ("instruction", "fg:gray italic"),
    ]
)


def print_step(step: int, total: int, title: str) -> None:
    """Print step header."""
    console.print()
    console.print("[dim]───────────────────────────────────────────────────────[/dim]")
    console.print(f"  [cyan bold]Step {step}/{total}[/cyan bold]: {title}")
    console.print("[dim]───────────────────────────────────────────────────────[/dim]")
    console.print()


def print_explanation(text: str) -> None:
    """Print explanation text."""
    console.print(f"  [dim]{text}[/dim]")
    console.print()


def print_choice_description(choices: dict[str, str]) -> None:
    """Print description for each choice."""
    for choice, desc in choices.items():
        console.print(f"    [cyan]{choice}[/cyan]: [dim]{desc}[/dim]")
    console.print()


def confirm_selection(value: str, label: str) -> None:
    """Print confirmation of a selection."""
    console.print(f"  [green]✓[/green] {label}: [cyan]{value}[/cyan]")


def ask_select(
    question: str,
    choices: list[questionary.Choice],
    **kwargs: Any,
) -> Any:
    """Wrapper for questionary.select with consistent styling."""
    return questionary.select(
        question,
        choices=choices,
        style=WIZARD_STYLE,
        **kwargs,
    ).ask()


def ask_checkbox(
    question: str,
    choices: list[questionary.Choice],
    **kwargs: Any,
) -> list[Any] | None:
    """Wrapper for questionary.checkbox with consistent styling."""
    return questionary.checkbox(
        question,
        choices=choices,
        style=WIZARD_STYLE,
        **kwargs,
    ).ask()


def ask_confirm(
    question: str,
    default: bool = True,
    **kwargs: Any,
) -> bool | None:
    """Wrapper for questionary.confirm with consistent styling."""
    return questionary.confirm(
        question,
        default=default,
        style=WIZARD_STYLE,
        **kwargs,
    ).ask()


def ask_text(
    question: str,
    default: str = "",
    **kwargs: Any,
) -> str | None:
    """Wrapper for questionary.text with consistent styling."""
    return questionary.text(
        question,
        default=default,
        style=WIZARD_STYLE,
        **kwargs,
    ).ask()
