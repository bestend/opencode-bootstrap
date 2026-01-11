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

    console.print("\nRestore a backup with: [cyan]opencode-bootstrap restore <backup-name>[/cyan]")


@app.command("doctor")
def doctor() -> None:
    """Diagnose common configuration issues."""
    config = get_config()
    profile_manager = ProfileManager(config)
    issues: list[tuple[str, str, str]] = []  # (level, message, hint)

    console.print("\n[bold]OpenCode Bootstrap Doctor[/bold]\n")
    console.print("Checking configuration...\n")

    # Check 1: OpenCode directory exists
    if not config.OPENCODE_DIR.exists():
        issues.append(
            (
                "warning",
                "OpenCode config directory not found",
                "Run 'opencode-bootstrap use <profile>' to create it",
            )
        )
    else:
        console.print("  ✓ OpenCode config directory exists")

    # Check 2: AGENTS.md exists
    agents_path = config.get_opencode_agents_path()
    if not agents_path.exists():
        issues.append(
            (
                "warning",
                "AGENTS.md not found",
                "Run 'opencode-bootstrap use <profile>' to generate it",
            )
        )
    else:
        console.print("  ✓ AGENTS.md exists")

    # Check 3: opencode.json exists
    config_path = config.get_opencode_config_path()
    if not config_path.exists():
        issues.append(
            (
                "warning",
                "opencode.json not found",
                "Run 'opencode-bootstrap use <profile>' to generate it",
            )
        )
    else:
        console.print("  ✓ opencode.json exists")
        # Validate JSON
        import json

        try:
            with open(config_path) as f:
                json.load(f)
            console.print("  ✓ opencode.json is valid JSON")
        except json.JSONDecodeError as e:
            issues.append(("error", f"opencode.json is invalid: {e}", "Check the JSON syntax"))

    # Check 4: Current profile
    current = config.current_profile
    if current:
        if profile_manager.profile_exists(current):
            console.print(f"  ✓ Current profile '{current}' exists")
        else:
            issues.append(
                (
                    "error",
                    f"Current profile '{current}' not found",
                    "Run 'opencode-bootstrap use <profile>' to set a valid profile",
                )
            )
    else:
        issues.append(
            (
                "info",
                "No profile currently active",
                "Run 'opencode-bootstrap use <profile>' to activate one",
            )
        )

    # Check 5: Custom profiles directory
    custom_profiles = list(config.PROFILES_DIR.glob("*.yaml"))
    if custom_profiles:
        console.print(f"  ✓ Found {len(custom_profiles)} custom profile(s)")
    else:
        console.print("  ℹ No custom profiles (using presets only)")

    # Check 6: Backups
    if config.BACKUPS_DIR.exists():
        backups = [
            d for d in config.BACKUPS_DIR.iterdir() if d.is_dir() and not d.name.startswith(".")
        ]
        if backups:
            console.print(f"  ✓ Found {len(backups)} backup(s)")
        else:
            console.print("  ℹ No backups found")

    # Print summary
    console.print()
    if issues:
        console.print("[bold]Issues found:[/bold]\n")
        for level, message, hint in issues:
            if level == "error":
                console.print(f"  [red]✗ {message}[/red]")
            elif level == "warning":
                console.print(f"  [yellow]⚠ {message}[/yellow]")
            else:
                console.print(f"  [blue]ℹ {message}[/blue]")
            console.print(f"    → {hint}")
        console.print()

        errors = [i for i in issues if i[0] == "error"]
        if errors:
            console.print(f"[red]Found {len(errors)} error(s) that need attention[/red]")
        else:
            console.print("[yellow]Found some issues, but nothing critical[/yellow]")
    else:
        console.print("[green]✓ All checks passed! Your configuration looks good.[/green]")


@app.command("export")
def export_profile(
    profile_name: str,
    output: str = typer.Option(
        None, "--output", "-o", help="Output file path (default: <profile>.yaml)"
    ),
) -> None:
    """Export a profile to a shareable YAML file."""
    config = get_config()
    profile_manager = ProfileManager(config)

    profile_data = profile_manager.load_profile(profile_name)
    if not profile_data:
        console.print(f"[red]Error: Profile '{profile_name}' not found[/red]")
        raise typer.Exit(1)

    from pathlib import Path

    import yaml

    output_path = Path(output) if output else Path(f"{profile_name}.yaml")

    # Remove preset flag for export
    export_data = profile_data.copy()
    export_data["preset"] = False
    export_data["exported_from"] = "opencode-bootstrap"
    export_data["export_version"] = "1.0"

    with open(output_path, "w", encoding="utf-8") as f:
        yaml.dump(export_data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)

    console.print(f"[green]✓ Profile exported to: {output_path}[/green]")
    console.print("\nShare this file with others who can import it with:")
    console.print(f"  [cyan]opencode-bootstrap import {output_path}[/cyan]")


@app.command("import")
def import_profile(
    file_path: str,
    name: str = typer.Option(None, "--name", "-n", help="Name for the imported profile"),
    force: bool = typer.Option(False, "--force", "-f", help="Overwrite existing profile"),
) -> None:
    """Import a profile from a YAML file."""
    from pathlib import Path

    import yaml

    config = get_config()
    profile_manager = ProfileManager(config)

    input_path = Path(file_path)
    if not input_path.exists():
        console.print(f"[red]Error: File not found: {file_path}[/red]")
        raise typer.Exit(1)

    try:
        with open(input_path, encoding="utf-8") as f:
            profile_data = yaml.safe_load(f)
    except yaml.YAMLError as e:
        console.print(f"[red]Error: Invalid YAML file: {e}[/red]")
        raise typer.Exit(1)

    if not profile_data or not isinstance(profile_data, dict):
        console.print("[red]Error: Invalid profile format[/red]")
        raise typer.Exit(1)

    # Determine profile name
    profile_name = name or profile_data.get("name") or input_path.stem

    # Check if exists
    if profile_manager.profile_exists(profile_name) and not force:
        console.print(f"[red]Error: Profile '{profile_name}' already exists[/red]")
        console.print("Use --force to overwrite or --name to specify a different name")
        raise typer.Exit(1)

    # Ensure it's not marked as preset
    profile_data["preset"] = False
    profile_data["name"] = profile_name

    profile_manager.save_profile(profile_name, profile_data)
    console.print(f"[green]✓ Profile imported as '{profile_name}'[/green]")
    console.print("\nActivate it with:")
    console.print(f"  [cyan]opencode-bootstrap use {profile_name}[/cyan]")


@app.command("diff")
def diff_profile(profile_name: str) -> None:
    """Show what changes would be made by switching to a profile."""
    config = get_config()
    profile_manager = ProfileManager(config)

    profile_data = profile_manager.load_profile(profile_name)
    if not profile_data:
        console.print(f"[red]Error: Profile '{profile_name}' not found[/red]")
        raise typer.Exit(1)

    import difflib
    import tempfile
    from pathlib import Path

    from opencode_bootstrap.generators import (
        generate_agents_md,
        generate_opencode_json,
    )

    console.print(f"\n[bold]Changes for profile: {profile_name}[/bold]\n")

    has_changes = False

    # Compare AGENTS.md
    agents_path = config.get_opencode_agents_path()
    with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False) as f:
        temp_agents = Path(f.name)
    generate_agents_md(profile_data, temp_agents)

    if agents_path.exists():
        old_content = agents_path.read_text().splitlines(keepends=True)
        new_content = temp_agents.read_text().splitlines(keepends=True)
        diff = list(
            difflib.unified_diff(
                old_content, new_content, fromfile="current/AGENTS.md", tofile="new/AGENTS.md"
            )
        )
        if diff:
            has_changes = True
            console.print("[bold]AGENTS.md:[/bold]")
            for line in diff[:30]:  # Limit output
                if line.startswith("+") and not line.startswith("+++"):
                    console.print(f"[green]{line.rstrip()}[/green]")
                elif line.startswith("-") and not line.startswith("---"):
                    console.print(f"[red]{line.rstrip()}[/red]")
                else:
                    console.print(line.rstrip())
            if len(diff) > 30:
                console.print(f"  ... and {len(diff) - 30} more lines")
            console.print()
    else:
        has_changes = True
        console.print("[yellow]AGENTS.md: Will be created[/yellow]\n")

    temp_agents.unlink()

    # Compare opencode.json
    config_path = config.get_opencode_config_path()
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        temp_config = Path(f.name)
    generate_opencode_json(profile_data, temp_config)

    if config_path.exists():
        old_content = config_path.read_text().splitlines(keepends=True)
        new_content = temp_config.read_text().splitlines(keepends=True)
        diff = list(
            difflib.unified_diff(
                old_content,
                new_content,
                fromfile="current/opencode.json",
                tofile="new/opencode.json",
            )
        )
        if diff:
            has_changes = True
            console.print("[bold]opencode.json:[/bold]")
            for line in diff[:20]:
                if line.startswith("+") and not line.startswith("+++"):
                    console.print(f"[green]{line.rstrip()}[/green]")
                elif line.startswith("-") and not line.startswith("---"):
                    console.print(f"[red]{line.rstrip()}[/red]")
                else:
                    console.print(line.rstrip())
            if len(diff) > 20:
                console.print(f"  ... and {len(diff) - 20} more lines")
            console.print()
    else:
        has_changes = True
        console.print("[yellow]opencode.json: Will be created[/yellow]\n")

    temp_config.unlink()

    if not has_changes:
        console.print("[green]No changes - configuration is already up to date[/green]")
    else:
        console.print(
            f"Apply these changes with: [cyan]opencode-bootstrap use {profile_name}[/cyan]"
        )


@app.command("init")
def init_project(
    profile_name: str = typer.Option(None, "--profile", "-p", help="Profile to use"),
) -> None:
    """Initialize project-local OpenCode configuration."""
    from pathlib import Path

    project_dir = Path.cwd()
    opencode_dir = project_dir / ".opencode"

    if opencode_dir.exists():
        console.print("[yellow]Warning: .opencode directory already exists[/yellow]")
        import questionary

        if not questionary.confirm("Overwrite existing configuration?").ask():
            console.print("[yellow]Cancelled.[/yellow]")
            return

    config = get_config()
    profile_manager = ProfileManager(config)

    # Select profile if not specified
    if not profile_name:
        profiles = profile_manager.list_profiles()
        choices = []
        for name in profiles["presets"]:
            choices.append(f"{name} (preset)")
        for name in profiles["custom"]:
            choices.append(f"{name} (custom)")

        import questionary

        selected = questionary.select(
            "Select a profile for this project:",
            choices=choices,
        ).ask()

        if not selected:
            console.print("[yellow]Cancelled.[/yellow]")
            return

        profile_name = selected.split(" ")[0]

    profile_data = profile_manager.load_profile(profile_name)
    if not profile_data:
        console.print(f"[red]Error: Profile '{profile_name}' not found[/red]")
        raise typer.Exit(1)

    # Create project-local config
    opencode_dir.mkdir(exist_ok=True)

    from opencode_bootstrap.generators import (
        generate_agents,
        generate_agents_md,
        generate_commands,
        generate_opencode_json,
    )

    console.print(f"\n[yellow]Initializing project with profile: {profile_name}[/yellow]\n")

    agents_path = opencode_dir / "AGENTS.md"
    generate_agents_md(profile_data, agents_path)
    console.print(f"  📄 {agents_path}")

    config_path = opencode_dir / "opencode.json"
    generate_opencode_json(profile_data, config_path)
    console.print(f"  📄 {config_path}")

    command_dir = opencode_dir / "command"
    command_files = generate_commands(profile_data, command_dir)
    for cmd_file in command_files:
        console.print(f"  📄 {cmd_file}")

    agent_dir = opencode_dir / "agent"
    agent_files = generate_agents(profile_data, agent_dir)
    for agent_file in agent_files:
        console.print(f"  📄 {agent_file}")

    console.print("\n[green]✓ Project initialized successfully![/green]")
    console.print("\nOpenCode will now use project-local configuration when in this directory.")
    console.print("\nAdd to .gitignore if you don't want to share:")
    console.print("  [dim]echo '.opencode/' >> .gitignore[/dim]")
