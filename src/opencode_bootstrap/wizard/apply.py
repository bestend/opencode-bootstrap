"""Configuration application and skill installation."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import questionary
from rich.panel import Panel

from opencode_bootstrap.generators import (
    generate_agents,
    generate_agents_md,
    generate_commands,
    generate_opencode_json,
)
from opencode_bootstrap.questions import WIZARD_STYLE, console

if TYPE_CHECKING:
    from opencode_bootstrap.config import Config
    from opencode_bootstrap.profiles import ProfileManager


def install_selected_skills(config: Config, skill_names: list[str]) -> None:
    """Install selected skills from the catalog."""
    from opencode_bootstrap.skills.catalog import get_skill_by_name
    from opencode_bootstrap.skills.installer import SkillInstaller

    skill_dir = config.get_opencode_skill_dir()
    installer = SkillInstaller(skill_dir)

    installed = 0
    failed = 0

    for skill_name in skill_names:
        skill = get_skill_by_name(skill_name)
        if skill:
            if installer.install(skill, quiet=False):
                installed += 1
            else:
                failed += 1
        else:
            console.print(f"  [yellow]⚠[/yellow] Skill not found: {skill_name}")
            failed += 1

    if installed > 0:
        console.print(f"  [green]✓[/green] Installed {installed} skills")
    if failed > 0:
        console.print(f"  [yellow]⚠[/yellow] Failed to install {failed} skills")


def apply_configuration(
    config: Config,
    profile_manager: ProfileManager,
    profile_data: dict[str, Any],
    base_name: str,
) -> None:
    """Apply the configuration and save files."""
    console.print("\n[cyan]═══════════════════════════════════════════════════════[/cyan]")
    console.print("  💾 Applying Configuration")
    console.print("[cyan]═══════════════════════════════════════════════════════[/cyan]\n")

    # Ask for profile name
    save_profile = questionary.confirm(
        "Save this as a reusable profile?",
        default=True,
        style=WIZARD_STYLE,
    ).ask()

    profile_name = None
    if save_profile:
        profile_name = questionary.text(
            "Profile name:",
            default=f"my-{base_name}",
            style=WIZARD_STYLE,
        ).ask()

        if profile_name:
            profile_description = questionary.text(
                "Profile description:",
                default=f"My {base_name} configuration",
                style=WIZARD_STYLE,
            ).ask()

            if profile_description:
                profile_data["description"] = profile_description

    # Create backup
    if config.backup_before_apply:
        backup_dir = profile_manager.create_backup()
        if backup_dir:
            console.print(f"  [green]✓[/green] Backup created: {backup_dir}")

    # Apply configuration
    try:
        agents_path = config.get_opencode_agents_path()
        generate_agents_md(profile_data, agents_path)
        console.print(f"  📄 {agents_path}")

        config_path = config.get_opencode_config_path()
        generate_opencode_json(profile_data, config_path)
        console.print(f"  📄 {config_path}")

        command_dir = config.get_opencode_command_dir()
        command_files = generate_commands(profile_data, command_dir)
        for cmd_file in command_files:
            console.print(f"  📄 {cmd_file}")

        agent_dir = config.get_opencode_agent_dir()
        agent_files = generate_agents(profile_data, agent_dir)
        for agent_file in agent_files:
            console.print(f"  📄 {agent_file}")

        # Install skills if configured
        skills_config = profile_data.get("settings", {}).get("skills", {})
        if skills_config.get("auto_install") and skills_config.get("selected"):
            console.print("\n  📦 Installing Claude Skills...")
            install_selected_skills(config, skills_config["selected"])

        # Save profile
        if profile_name:
            profile_manager.save_profile(profile_name, profile_data)
            config.current_profile = profile_name
            console.print(f"\n  [green]✓[/green] Profile saved: [cyan]{profile_name}[/cyan]")

        console.print("\n[green]✓ Configuration applied successfully![/green]")

        # Success banner
        console.print(
            Panel.fit(
                "[bold green]🎉 Setup Complete![/bold green]\n\n"
                "Your OpenCode is now configured. Next steps:\n\n"
                "  [cyan]•[/cyan] Run [bold]opencode[/bold] in your project to start\n"
                "  [cyan]•[/cyan] Use [bold]/test[/bold], [bold]/lint[/bold], [bold]/format[/bold] commands\n"
                "  [cyan]•[/cyan] Run [bold]opencode-bootstrap list[/bold] to see profiles\n"
                "  [cyan]•[/cyan] Run [bold]opencode-bootstrap use <profile>[/bold] to switch",
                border_style="green",
            )
        )

    except Exception as e:
        console.print(f"\n[red]Error applying configuration: {e}[/red]")
        raise
