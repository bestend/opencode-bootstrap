import typer
from rich.console import Console

from opencode_bootstrap.config import get_config
from opencode_bootstrap.profiles import ProfileManager
from opencode_bootstrap.wizard import run_wizard

app = typer.Typer(
    name="opencode-bootstrap", help="Interactive setup wizard for OpenCode", add_completion=False
)
console = Console()


@app.command()
def wizard() -> None:
    config = get_config()
    run_wizard(config)


@app.command("list")
def list_profiles() -> None:
    config = get_config()
    profile_manager = ProfileManager(config)
    profiles = profile_manager.list_profiles()

    console.print("\n[bold]Available profiles:[/bold]\n")

    if profiles["presets"]:
        console.print("[bold cyan]PRESETS (built-in):[/bold cyan]")
        for name, data in profiles["presets"].items():
            console.print(f"  [cyan]{name}[/cyan]  {data.get('description', '')}")
        console.print()

    if profiles["custom"]:
        console.print("[bold green]CUSTOM (user-created):[/bold green]")
        current = config.current_profile
        for name, data in profiles["custom"].items():
            marker = "★ " if name == current else "  "
            active_marker = " (currently active)" if name == current else ""
            console.print(
                f"{marker}[green]{name}[/green]  {data.get('description', '')}{active_marker}"
            )
        console.print()
    elif not profiles["presets"]:
        console.print(
            "[yellow]No profiles found. Run 'opencode-bootstrap wizard' to create one.[/yellow]"
        )


@app.command("use")
def use_profile(profile_name: str) -> None:
    config = get_config()
    profile_manager = ProfileManager(config)

    if not profile_manager.profile_exists(profile_name):
        console.print(f"[red]Error: Profile '{profile_name}' not found[/red]")
        console.print("Run 'opencode-bootstrap list' to see available profiles")
        raise typer.Exit(1)

    profile_data = profile_manager.load_profile(profile_name)
    if not profile_data:
        console.print(f"[red]Error: Could not load profile '{profile_name}'[/red]")
        raise typer.Exit(1)

    from opencode_bootstrap.generators import (
        generate_agents,
        generate_agents_md,
        generate_commands,
        generate_opencode_json,
    )

    console.print(f"\n[yellow]Switching to profile: {profile_name}[/yellow]\n")

    if config.backup_before_apply:
        backup_dir = profile_manager.create_backup()
        console.print(f"✓ Backup created: {backup_dir}\n")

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

    config.current_profile = profile_name
    console.print("\n[green]✓ Profile switched successfully![/green]")


@app.command("clone")
def clone_profile(source: str, target: str) -> None:
    config = get_config()
    profile_manager = ProfileManager(config)

    try:
        profile_path = profile_manager.clone_profile(source, target)
        console.print(f"[green]✓ Cloned '{source}' → '{target}'[/green]")
        console.print(f"\nYou can now edit: {profile_path}")
    except ValueError as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command("remove")
def remove_profile(profile_name: str, force: bool = typer.Option(False, "--force", "-f")) -> None:
    config = get_config()
    profile_manager = ProfileManager(config)

    if not force:
        import questionary

        confirmed = questionary.confirm(f"Are you sure you want to delete '{profile_name}'?").ask()

        if not confirmed:
            console.print("[yellow]Cancelled.[/yellow]")
            return

    try:
        if profile_manager.delete_profile(profile_name):
            console.print(f"[green]✓ Profile '{profile_name}' deleted[/green]")
        else:
            console.print(f"[red]Error: Profile '{profile_name}' not found[/red]")
            raise typer.Exit(1)
    except ValueError as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command("info")
def info_profile(profile_name: str) -> None:
    config = get_config()
    profile_manager = ProfileManager(config)

    profile_data = profile_manager.load_profile(profile_name)
    if not profile_data:
        console.print(f"[red]Error: Profile '{profile_name}' not found[/red]")
        raise typer.Exit(1)

    console.print(f"\n[bold]Profile: {profile_name}[/bold]")
    console.print(f"Description: {profile_data.get('description', 'N/A')}")
    console.print(f"Type: {'Preset' if profile_data.get('preset') else 'Custom'}")
    console.print(f"Version: {profile_data.get('version', 'N/A')}")

    settings = profile_data.get("settings", {})
    console.print("\n[bold]Settings:[/bold]")
    console.print(f"  Language: {settings.get('language', 'N/A')}")

    git = settings.get("git", {})
    console.print(f"  Commit convention: {git.get('commit_convention', 'N/A')}")
    console.print(f"  Commit language: {git.get('commit_language', 'N/A')}")

    for lang in ["python", "javascript", "go", "rust"]:
        if lang in settings:
            lang_settings = settings[lang]
            console.print(f"  {lang.capitalize()}: ", end="")
            tools = []
            if "package_manager" in lang_settings:
                tools.append(lang_settings["package_manager"])
            if "formatter" in lang_settings:
                tools.append(lang_settings["formatter"])
            if "linter" in lang_settings:
                tools.append(lang_settings["linter"])
            console.print(" + ".join(tools))

    opencode = settings.get("opencode", {})
    console.print("\n[bold]Extensions:[/bold]")
    commands = opencode.get("commands", [])
    agents = opencode.get("agents", [])
    console.print(f"  Commands: {', '.join([c['name'] for c in commands]) if commands else 'None'}")
    console.print(f"  Agents: {', '.join([a['name'] for a in agents]) if agents else 'None'}")
    console.print()


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is None:
        wizard()


if __name__ == "__main__":
    app()


@app.command("backup")
def backup_config() -> None:
    """Create a manual backup of current OpenCode configuration."""
    config = get_config()
    profile_manager = ProfileManager(config)

    backup_dir = profile_manager.create_backup()
    console.print(f"\n[green]✓ Backup created:[/green] {backup_dir}")
    console.print("\nBacked up files:")

    import os

    for root, dirs, files in os.walk(backup_dir):
        for file in files:
            rel_path = os.path.relpath(os.path.join(root, file), backup_dir)
            console.print(f"  📄 {rel_path}")


@app.command("restore")
def restore_config(
    backup_name: str,
    yes: bool = typer.Option(False, "--yes", "-y", help="Skip confirmation prompt"),
) -> None:
    """Restore OpenCode configuration from a backup."""
    config = get_config()
    backups_dir = config.BACKUPS_DIR
    backup_dir = backups_dir / backup_name

    if not backup_dir.exists():
        console.print(f"[red]Error: Backup '{backup_name}' not found[/red]")
        console.print(f"\nAvailable backups in {backups_dir}:")
        for backup in sorted(backups_dir.iterdir(), reverse=True):
            if backup.is_dir() and not backup.name.startswith("."):
                console.print(f"  {backup.name}")
        raise typer.Exit(1)

    if not yes:
        import questionary

        confirmed = questionary.confirm(
            f"Restore from backup '{backup_name}'? This will overwrite current configuration."
        ).ask()

        if not confirmed:
            console.print("[yellow]Cancelled.[/yellow]")
            return

    import shutil

    console.print(f"\n[bold]Restoring from backup: {backup_name}[/bold]\n")

    agents_md = backup_dir / "AGENTS.md"
    if agents_md.exists():
        shutil.copy2(agents_md, config.get_opencode_agents_path())
        console.print("  ✓ Restored AGENTS.md")

    config_json = backup_dir / "opencode.json"
    if config_json.exists():
        shutil.copy2(config_json, config.get_opencode_config_path())
        console.print("  ✓ Restored opencode.json")

    command_backup = backup_dir / "command"
    if command_backup.exists():
        command_dir = config.get_opencode_command_dir()
        if command_dir.exists():
            shutil.rmtree(command_dir)
        shutil.copytree(command_backup, command_dir)
        console.print("  ✓ Restored commands")

    agent_backup = backup_dir / "agent"
    if agent_backup.exists():
        agent_dir = config.get_opencode_agent_dir()
        if agent_dir.exists():
            shutil.rmtree(agent_dir)
        shutil.copytree(agent_backup, agent_dir)
        console.print("  ✓ Restored agents")

    console.print(f"\n[green]✓ Configuration restored from backup: {backup_name}[/green]")


@app.command("backups")
def list_backups() -> None:
    """List all available backups."""
    config = get_config()
    backups_dir = config.BACKUPS_DIR

    if not backups_dir.exists() or not any(backups_dir.iterdir()):
        console.print("[yellow]No backups found.[/yellow]")
        return

    console.print(f"\n[bold]Available backups:[/bold] ({backups_dir})\n")

    from datetime import datetime

    backups = []
    for backup in backups_dir.iterdir():
        if backup.is_dir() and not backup.name.startswith("."):
            try:
                timestamp = datetime.strptime(backup.name, "%Y%m%d_%H%M%S")
                formatted = timestamp.strftime("%Y-%m-%d %H:%M:%S")
                backups.append((backup.name, formatted))
            except ValueError:
                backups.append((backup.name, "Unknown date"))

    backups.sort(reverse=True)

    for backup_name, formatted_date in backups:
        console.print(f"  {backup_name}  ({formatted_date})")

    console.print(f"\nRestore a backup with: [cyan]opencode-bootstrap restore <backup-name>[/cyan]")
