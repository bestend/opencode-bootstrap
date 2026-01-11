"""Interactive wizard for OpenCode configuration - powerlevel10k style."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import questionary
from rich.panel import Panel

from opencode_bootstrap.profiles import ProfileManager, get_all_presets
from opencode_bootstrap.questions import (
    WIZARD_STYLE,
    console,
    print_choice_description,
    print_explanation,
    print_step,
)
from opencode_bootstrap.wizard.apply import apply_configuration
from opencode_bootstrap.wizard.steps import (
    configure_ai_style,
    configure_documentation,
    configure_git,
    configure_go,
    configure_javascript,
    configure_opencode_extensions,
    configure_python,
    configure_rust,
    configure_security,
    configure_skills,
    configure_testing,
)
from opencode_bootstrap.wizard.summary import print_summary

if TYPE_CHECKING:
    from opencode_bootstrap.config import Config

__all__ = ["run_wizard"]


def run_wizard(config: Config) -> None:
    """Run the interactive setup wizard."""
    console.clear()

    # Welcome banner
    console.print(
        Panel.fit(
            "[bold cyan]Welcome to OpenCode Bootstrap![/bold cyan]\n\n"
            "This wizard will guide you through setting up OpenCode\n"
            "for your development environment, step by step.\n\n"
            "[dim]Press Ctrl+C at any time to cancel.[/dim]",
            title="🚀 OpenCode Bootstrap",
            border_style="cyan",
        )
    )

    profile_manager = ProfileManager(config)

    # Ask: Quick start or custom?
    console.print()
    mode = questionary.select(
        "How would you like to configure OpenCode?",
        choices=[
            questionary.Choice(
                "⚡ Quick Start - Use a preset profile (recommended for beginners)",
                value="preset",
            ),
            questionary.Choice(
                "🔧 Custom Setup - Configure everything step by step",
                value="custom",
            ),
        ],
        style=WIZARD_STYLE,
    ).ask()

    if mode is None:
        console.print("\n[yellow]Setup cancelled.[/yellow]")
        return

    if mode == "preset":
        _run_preset_wizard(config, profile_manager)
    else:
        _run_custom_wizard(config, profile_manager)


def _run_preset_wizard(config: Config, profile_manager: ProfileManager) -> None:
    """Quick start with a preset profile."""
    presets = get_all_presets()
    preset_choices = [
        questionary.Choice(
            f"{info['icon']} {info['name']} - {info['description']}",
            value=preset_name,
        )
        for preset_name, info in presets.items()
    ]

    selected_preset = questionary.select(
        "Choose your development stack:",
        choices=preset_choices,
        style=WIZARD_STYLE,
    ).ask()

    if selected_preset is None:
        console.print("\n[yellow]Setup cancelled.[/yellow]")
        return

    profile_data = profile_manager.load_profile(selected_preset)
    if not profile_data:
        console.print(f"[red]Error: Could not load profile '{selected_preset}'[/red]")
        return

    # Allow customizing the preset
    customize = questionary.confirm(
        "Would you like to customize this preset?",
        default=False,
        style=WIZARD_STYLE,
    ).ask()

    if customize:
        profile_data = _customize_profile(profile_data)

    apply_configuration(config, profile_manager, profile_data, selected_preset)


def _run_custom_wizard(config: Config, profile_manager: ProfileManager) -> None:
    """Full custom wizard - step by step configuration."""
    total_steps = 11
    profile_data: dict[str, Any] = {
        "name": "custom",
        "description": "Custom configuration",
        "preset": False,
        "version": "1.0",
        "settings": {},
    }

    # Step 1: Language Preference
    print_step(1, total_steps, "Language & Communication")
    print_explanation(
        "Choose how OpenCode should communicate with you.\n"
        "  This affects the language of responses and instructions."
    )

    print_choice_description(
        {
            "Korean": "한국어로 응답합니다. 기술 용어는 영어를 사용할 수 있습니다.",
            "English": "Responses will be in English.",
        }
    )

    language = questionary.select(
        "What language should OpenCode use?",
        choices=[
            questionary.Choice("🇰🇷 Korean (한국어)", value="Korean"),
            questionary.Choice("🇺🇸 English", value="English"),
        ],
        style=WIZARD_STYLE,
    ).ask()

    if language is None:
        console.print("\n[yellow]Setup cancelled.[/yellow]")
        return

    profile_data["settings"]["language"] = language
    console.print(f"  [green]✓[/green] Language set to: [cyan]{language}[/cyan]")

    # Step 2: Primary Programming Language
    print_step(2, total_steps, "Programming Language")
    print_explanation(
        "Select your primary programming language.\n"
        "  OpenCode will be optimized for this language's ecosystem."
    )

    print_choice_description(
        {
            "Python": "uv/pip, ruff, mypy, pytest 등",
            "JavaScript/TypeScript": "npm/pnpm/yarn, ESLint, Prettier, Vitest 등",
            "Go": "go mod, gofmt, golangci-lint 등",
            "Rust": "cargo, rustfmt, clippy 등",
            "Multi": "여러 언어를 함께 사용",
        }
    )

    primary_lang = questionary.select(
        "Primary programming language:",
        choices=[
            questionary.Choice("🐍 Python", value="python"),
            questionary.Choice("📜 JavaScript/TypeScript", value="javascript"),
            questionary.Choice("🐹 Go", value="go"),
            questionary.Choice("🦀 Rust", value="rust"),
            questionary.Choice("🎯 Multi-language", value="multi"),
        ],
        style=WIZARD_STYLE,
    ).ask()

    if primary_lang is None:
        console.print("\n[yellow]Setup cancelled.[/yellow]")
        return

    console.print(f"  [green]✓[/green] Primary language: [cyan]{primary_lang}[/cyan]")

    # Step 3: Development Tools
    print_step(3, total_steps, "Development Tools")

    tool_config: dict[str, Any] = {}

    if primary_lang == "python":
        profile_data["settings"]["python"] = configure_python()
        tool_config = profile_data["settings"]["python"]
    elif primary_lang == "javascript":
        profile_data["settings"]["javascript"] = configure_javascript()
        tool_config = profile_data["settings"]["javascript"]
    elif primary_lang == "go":
        profile_data["settings"]["go"] = configure_go()
        tool_config = profile_data["settings"]["go"]
    elif primary_lang == "rust":
        profile_data["settings"]["rust"] = configure_rust()
        tool_config = profile_data["settings"]["rust"]
    elif primary_lang == "multi":
        # Multi-language: ask which to configure
        selected_langs = questionary.checkbox(
            "Select languages to configure:",
            choices=[
                questionary.Choice("🐍 Python", value="python"),
                questionary.Choice("📜 JavaScript/TypeScript", value="javascript"),
                questionary.Choice("🐹 Go", value="go"),
                questionary.Choice("🦀 Rust", value="rust"),
            ],
            style=WIZARD_STYLE,
        ).ask()

        if selected_langs:
            for lang in selected_langs:
                if lang == "python":
                    profile_data["settings"]["python"] = configure_python()
                    if not tool_config:
                        tool_config = profile_data["settings"]["python"]
                elif lang == "javascript":
                    profile_data["settings"]["javascript"] = configure_javascript()
                    if not tool_config:
                        tool_config = profile_data["settings"]["javascript"]
                elif lang == "go":
                    profile_data["settings"]["go"] = configure_go()
                    if not tool_config:
                        tool_config = profile_data["settings"]["go"]
                elif lang == "rust":
                    profile_data["settings"]["rust"] = configure_rust()
                    if not tool_config:
                        tool_config = profile_data["settings"]["rust"]

    # Step 4: Git & Commit Settings
    print_step(4, total_steps, "Git & Commit Settings")
    profile_data["settings"]["git"] = configure_git()

    # Step 5: OpenCode Extensions
    print_step(5, total_steps, "OpenCode Extensions")
    print_explanation(
        "OpenCode can be extended with custom commands and agents.\n"
        "  Commands are slash commands like /test, /lint, /format."
    )
    profile_data["settings"]["opencode"] = configure_opencode_extensions(primary_lang, tool_config)

    # Step 6: Testing Configuration
    print_step(6, total_steps, "Testing Configuration")
    profile_data["settings"]["testing"] = configure_testing(primary_lang)

    # Step 7: AI Response Style
    print_step(7, total_steps, "AI Response Style")
    profile_data["settings"]["ai_style"] = configure_ai_style()

    # Step 8: Documentation Style
    print_step(8, total_steps, "Documentation Style")
    profile_data["settings"]["documentation"] = configure_documentation()

    # Step 9: Security & Sensitive Data
    print_step(9, total_steps, "Security & Sensitive Data")
    profile_data["settings"]["security"] = configure_security()

    # Step 10: Claude Skills
    print_step(10, total_steps, "Claude Skills")
    profile_data["settings"]["skills"] = configure_skills(language)

    # Step 11: Summary & Confirmation
    print_step(11, total_steps, "Summary & Confirmation")
    print_summary(profile_data)

    confirm = questionary.confirm(
        "Apply this configuration?",
        default=True,
        style=WIZARD_STYLE,
    ).ask()

    if not confirm:
        console.print("\n[yellow]Setup cancelled.[/yellow]")
        return

    apply_configuration(config, profile_manager, profile_data, "custom")


def _customize_profile(profile_data: dict[str, Any]) -> dict[str, Any]:
    """Allow user to customize a preset profile."""
    console.print("\n[cyan]Customization options:[/cyan]\n")

    settings = profile_data.get("settings", {})

    # Language
    current_lang = settings.get("language", "Korean")
    change_lang = questionary.confirm(
        f"Change response language? (currently: {current_lang})",
        default=False,
        style=WIZARD_STYLE,
    ).ask()

    if change_lang:
        new_lang = questionary.select(
            "Response language:",
            choices=["Korean", "English"],
            style=WIZARD_STYLE,
        ).ask()
        if new_lang:
            settings["language"] = new_lang
            console.print(f"  [green]✓[/green] Language changed to: [cyan]{new_lang}[/cyan]")

    # Git settings
    git_settings = settings.get("git", {})
    change_git = questionary.confirm(
        f"Change git settings? (convention: {git_settings.get('commit_convention', 'conventional')})",
        default=False,
        style=WIZARD_STYLE,
    ).ask()

    if change_git:
        settings["git"] = configure_git()

    profile_data["settings"] = settings
    return profile_data
