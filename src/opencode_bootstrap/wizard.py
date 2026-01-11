
import questionary
from rich.console import Console
from rich.panel import Panel

from opencode_bootstrap.config import Config
from opencode_bootstrap.generators import (
    generate_agents,
    generate_agents_md,
    generate_commands,
    generate_opencode_json,
)
from opencode_bootstrap.profiles import ProfileManager, get_all_presets

console = Console()


def run_wizard(config: Config) -> None:
    console.clear()

    console.print(
        Panel.fit(
            "[bold cyan]Welcome to OpenCode Bootstrap Wizard![/bold cyan]\n\n"
            "This wizard will help you configure OpenCode\n"
            "for your development environment.",
            title="🚀 OpenCode Bootstrap",
            border_style="cyan",
        )
    )
    console.print()

    profile_manager = ProfileManager(config)

    presets = get_all_presets()
    preset_choices = [
        {"name": f"{info['icon']} {info['name']} - {info['description']}", "value": preset_name}
        for preset_name, info in presets.items()
    ]
    preset_choices.append(
        {"name": "🔧 Start from scratch (custom configuration)", "value": "custom"}
    )

    selected_preset = questionary.select("Choose a starting profile:", choices=preset_choices).ask()

    if selected_preset is None:
        console.print("[yellow]Setup cancelled.[/yellow]")
        return

    if selected_preset == "custom":
        console.print("[yellow]Custom configuration not yet implemented.[/yellow]")
        return

    profile_data = profile_manager.load_profile(selected_preset)
    if not profile_data:
        console.print(f"[red]Error: Could not load profile '{selected_preset}'[/red]")
        return

    console.print(f"\n✓ Loading profile: [cyan]{selected_preset}[/cyan]\n")

    save_profile = questionary.confirm("Save this configuration as a profile?", default=True).ask()

    profile_name = None
    if save_profile:
        profile_name = questionary.text("Profile name:", default=f"my-{selected_preset}").ask()

        if profile_name:
            profile_description = questionary.text(
                "Profile description:", default=f"My custom {selected_preset} setup"
            ).ask()

            if profile_description:
                profile_data["description"] = profile_description

    console.print("\n[cyan]═══════════════════════════════════════════════════════[/cyan]")
    console.print("  💾 Applying Configuration")
    console.print("[cyan]═══════════════════════════════════════════════════════[/cyan]\n")

    if config.backup_before_apply:
        backup_dir = profile_manager.create_backup()
        console.print(f"✓ Backup created: {backup_dir}")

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

        if profile_name:
            profile_manager.save_profile(profile_name, profile_data)
            config.current_profile = profile_name
            console.print(f"\n✓ Profile saved: [cyan]{profile_name}[/cyan]")

        console.print("\n[green]✓ Configuration applied successfully![/green]")

        console.print(
            Panel.fit(
                "[bold green]🎉 Setup Complete![/bold green]\n\n"
                "Next steps:\n"
                "  • Run 'opencode' in your project to start\n"
                "  • Switch profiles: opencode-bootstrap use <profile-name>\n"
                "  • List profiles: opencode-bootstrap list\n"
                "  • Create new profile: opencode-bootstrap wizard",
                border_style="green",
            )
        )

    except Exception as e:
        console.print(f"\n[red]Error applying configuration: {e}[/red]")
        raise
