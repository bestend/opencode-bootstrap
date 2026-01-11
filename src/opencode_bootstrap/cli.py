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


# =============================================================================
# Marketplace Commands
# =============================================================================


@app.command("install")
def install_profile(
    source: str,
    name: str = typer.Option(None, "--name", "-n", help="Name for the installed profile"),
    force: bool = typer.Option(False, "--force", "-f", help="Overwrite existing profile"),
) -> None:
    """Install profile(s) from GitHub, Gist, or URL.

    Examples:
        opencode-bootstrap install github:user/repo
        opencode-bootstrap install github:user/repo/profiles/python.yaml
        opencode-bootstrap install gist:abc123def456
        opencode-bootstrap install https://example.com/profile.yaml
        opencode-bootstrap install @official/python-ml
    """
    from opencode_bootstrap.registry import RegistryClient

    config = get_config()
    client = RegistryClient(config)

    console.print(f"\n[yellow]Installing from: {source}[/yellow]\n")

    try:
        installed = client.install(source, name=name, force=force)

        if not installed:
            console.print("[red]No profiles found at source[/red]")
            raise typer.Exit(1)

        console.print("[green]✓ Installed profiles:[/green]")
        for profile in installed:
            console.print(f"  • {profile.name} (from {profile.source_type.value})")

        console.print("\nActivate a profile with:")
        for profile in installed:
            console.print(f"  [cyan]opencode-bootstrap use {profile.name}[/cyan]")

    except ValueError as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command("uninstall")
def uninstall_profile(
    profile_name: str,
    force: bool = typer.Option(False, "--force", "-f", help="Skip confirmation"),
) -> None:
    """Uninstall a remotely-installed profile."""
    from opencode_bootstrap.registry import RegistryClient

    config = get_config()
    client = RegistryClient(config)

    if not force:
        import questionary

        confirmed = questionary.confirm(f"Uninstall profile '{profile_name}'?").ask()
        if not confirmed:
            console.print("[yellow]Cancelled.[/yellow]")
            return

    if client.uninstall(profile_name):
        console.print(f"[green]✓ Uninstalled '{profile_name}'[/green]")
    else:
        console.print(f"[red]Profile '{profile_name}' not found in installed profiles[/red]")
        raise typer.Exit(1)


@app.command("search")
def search_profiles(
    query: str,
    tag: list[str] = typer.Option([], "--tag", "-t", help="Filter by tag"),
) -> None:
    """Search for profiles in the online registry.

    Examples:
        opencode-bootstrap search python
        opencode-bootstrap search ml --tag machine-learning
    """
    from opencode_bootstrap.registry import RegistryClient

    config = get_config()
    client = RegistryClient(config)

    console.print(f"\n[yellow]Searching for: {query}[/yellow]\n")

    results = client.search(query, tags=list(tag) if tag else None)

    if not results:
        console.print("[yellow]No profiles found matching your query.[/yellow]")
        console.print("\nTry searching on GitHub directly:")
        console.print("  [cyan]opencode-bootstrap install github:user/repo[/cyan]")
        return

    console.print(f"[bold]Found {len(results)} profile(s):[/bold]\n")

    for entry in results:
        tags_str = ", ".join(entry.tags) if entry.tags else ""
        console.print(f"  [cyan]@{entry.name}[/cyan]")
        console.print(f"    {entry.description}")
        if tags_str:
            console.print(f"    [dim]Tags: {tags_str}[/dim]")
        if entry.author:
            console.print(f"    [dim]Author: {entry.author}[/dim]")
        console.print()

    console.print("Install a profile with:")
    console.print("  [cyan]opencode-bootstrap install @<name>[/cyan]")


@app.command("publish")
def publish_profile(
    profile_name: str,
    description: str = typer.Option("", "--description", "-d", help="Gist description"),
    private: bool = typer.Option(False, "--private", "-p", help="Create private gist"),
) -> None:
    """Publish a profile to GitHub Gist.

    Requires GITHUB_TOKEN environment variable to be set.

    Examples:
        opencode-bootstrap publish my-profile
        opencode-bootstrap publish my-profile --description "My Python setup"
        opencode-bootstrap publish my-profile --private
    """
    import os

    from opencode_bootstrap.registry import RegistryClient

    if not os.environ.get("GITHUB_TOKEN"):
        console.print("[red]Error: GITHUB_TOKEN environment variable required[/red]")
        console.print("\nCreate a token at: https://github.com/settings/tokens")
        console.print("Then set it: export GITHUB_TOKEN=your_token")
        raise typer.Exit(1)

    config = get_config()
    client = RegistryClient(config)

    console.print(f"\n[yellow]Publishing profile: {profile_name}[/yellow]\n")

    result = client.publish(profile_name, description=description, public=not private)

    if result.success:
        console.print("[green]✓ Profile published successfully![/green]")
        console.print(f"\nGist URL: [cyan]{result.url}[/cyan]")
        console.print(f"Gist ID: {result.gist_id}")
        console.print("\nOthers can install it with:")
        console.print(f"  [cyan]opencode-bootstrap install gist:{result.gist_id}[/cyan]")
    else:
        console.print(f"[red]Error: {result.error}[/red]")
        raise typer.Exit(1)


@app.command("installed")
def list_installed() -> None:
    """List all remotely-installed profiles."""
    from opencode_bootstrap.registry import RegistryClient

    config = get_config()
    client = RegistryClient(config)

    installed = client.list_installed()

    if not installed:
        console.print("[yellow]No remotely-installed profiles found.[/yellow]")
        console.print("\nInstall profiles with:")
        console.print("  [cyan]opencode-bootstrap install github:user/repo[/cyan]")
        return

    console.print(f"\n[bold]Installed profiles ({len(installed)}):[/bold]\n")

    for profile in installed:
        console.print(f"  [cyan]{profile.name}[/cyan]")
        console.print(f"    Source: {profile.source}")
        console.print(f"    Version: {profile.version}")
        console.print(f"    Installed: {profile.installed_at.strftime('%Y-%m-%d %H:%M')}")
        console.print()


@app.command("upgrade")
def upgrade_profile(
    profile_name: str = typer.Argument(None, help="Profile to upgrade (or 'all')"),
    check_only: bool = typer.Option(False, "--check", "-c", help="Only check for updates"),
) -> None:
    """Check for and apply updates to installed profiles.

    Examples:
        opencode-bootstrap upgrade --check        # Check all for updates
        opencode-bootstrap upgrade my-profile     # Upgrade specific profile
        opencode-bootstrap upgrade all            # Upgrade all profiles
    """
    from opencode_bootstrap.registry import RegistryClient

    config = get_config()
    client = RegistryClient(config)

    if check_only or profile_name is None:
        console.print("\n[yellow]Checking for updates...[/yellow]\n")
        updates = client.check_updates(profile_name if profile_name != "all" else None)

        if not updates:
            console.print("[green]✓ All profiles are up to date![/green]")
            return

        console.print(f"[bold]Updates available ({len(updates)}):[/bold]\n")
        for profile, new_sha in updates:
            console.print(f"  [cyan]{profile.name}[/cyan]")
            console.print(f"    Current: {profile.sha[:8] if profile.sha else 'unknown'}")
            console.print(f"    Latest: {new_sha[:8]}")
            console.print()

        console.print("Upgrade with:")
        console.print("  [cyan]opencode-bootstrap upgrade <profile-name>[/cyan]")
        console.print("  [cyan]opencode-bootstrap upgrade all[/cyan]")
        return

    # Perform upgrade
    if profile_name == "all":
        updates = client.check_updates()
        if not updates:
            console.print("[green]✓ All profiles are up to date![/green]")
            return

        console.print(f"\n[yellow]Upgrading {len(updates)} profile(s)...[/yellow]\n")
        for profile, _ in updates:
            result = client.upgrade(profile.name)
            if result:
                console.print(f"  ✓ Upgraded {profile.name}")
            else:
                console.print(f"  ✗ Failed to upgrade {profile.name}")
    else:
        console.print(f"\n[yellow]Upgrading: {profile_name}[/yellow]\n")
        result = client.upgrade(profile_name)
        if result:
            console.print(f"[green]✓ Upgraded '{profile_name}' to version {result.version}[/green]")
        else:
            console.print(f"[red]Profile '{profile_name}' not found or upgrade failed[/red]")
            raise typer.Exit(1)


@app.command("sync")
def sync_profiles(
    output: str = typer.Option(None, "--output", "-o", help="Output file path"),
) -> None:
    """Sync installed profiles to AGENTS.md.

    Updates AGENTS.md to include all installed profile skills/agents.

    Examples:
        opencode-bootstrap sync
        opencode-bootstrap sync --output ./custom-AGENTS.md
    """
    from pathlib import Path

    from opencode_bootstrap.generators import generate_agents_md
    from opencode_bootstrap.profiles import ProfileManager
    from opencode_bootstrap.registry import RegistryClient

    config = get_config()
    client = RegistryClient(config)
    profile_manager = ProfileManager(config)

    installed = client.list_installed()

    if not installed:
        console.print("[yellow]No installed profiles to sync.[/yellow]")
        return

    # Get current profile or use first installed
    current = config.current_profile
    if not current and installed:
        current = installed[0].name

    if not current:
        console.print("[red]No active profile. Run 'opencode-bootstrap use <profile>' first.[/red]")
        raise typer.Exit(1)

    profile_data = profile_manager.load_profile(current)
    if not profile_data:
        console.print(f"[red]Could not load profile: {current}[/red]")
        raise typer.Exit(1)

    # Merge agents from all installed profiles
    all_agents = profile_data.get("settings", {}).get("opencode", {}).get("agents", [])
    all_commands = profile_data.get("settings", {}).get("opencode", {}).get("commands", [])

    for inst in installed:
        if inst.name == current:
            continue  # Skip current profile
        other_data = profile_manager.load_profile(inst.name)
        if other_data:
            other_agents = other_data.get("settings", {}).get("opencode", {}).get("agents", [])
            other_commands = other_data.get("settings", {}).get("opencode", {}).get("commands", [])
            # Add unique agents
            existing_names = {a["name"] for a in all_agents}
            for agent in other_agents:
                if agent["name"] not in existing_names:
                    all_agents.append(agent)
            # Add unique commands
            existing_cmd_names = {c["name"] for c in all_commands}
            for cmd in other_commands:
                if cmd["name"] not in existing_cmd_names:
                    all_commands.append(cmd)

    # Update profile data with merged agents/commands
    if "settings" not in profile_data:
        profile_data["settings"] = {}
    if "opencode" not in profile_data["settings"]:
        profile_data["settings"]["opencode"] = {}
    profile_data["settings"]["opencode"]["agents"] = all_agents
    profile_data["settings"]["opencode"]["commands"] = all_commands

    # Generate output
    output_path = Path(output) if output else config.get_opencode_agents_path()
    generate_agents_md(profile_data, output_path)

    console.print(f"\n[green]✓ Synced AGENTS.md with {len(installed)} installed profile(s)[/green]")
    console.print(f"  📄 {output_path}")
    console.print(f"  Agents: {len(all_agents)}")
    console.print(f"  Commands: {len(all_commands)}")
