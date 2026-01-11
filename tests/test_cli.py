"""Tests for CLI commands."""

from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from opencode_bootstrap.cli import app

runner = CliRunner()


class TestCLI:
    """Test CLI commands."""

    def test_help(self) -> None:
        """Test --help shows usage."""
        result = runner.invoke(app, ["--help"])
        assert result.exit_code == 0
        assert "opencode-bootstrap" in result.stdout or "Usage" in result.stdout

    def test_list_command(self, mock_home: Path) -> None:
        """Test list command runs without error."""
        result = runner.invoke(app, ["list"])
        assert result.exit_code == 0
        assert "Available profiles" in result.stdout or "profiles" in result.stdout.lower()

    def test_info_command_preset(self, mock_home: Path) -> None:
        """Test info command on preset profile."""
        result = runner.invoke(app, ["info", "python-dev"])
        assert result.exit_code == 0
        assert "python-dev" in result.stdout
        assert "Preset" in result.stdout

    def test_info_command_not_found(self, mock_home: Path) -> None:
        """Test info command on non-existent profile."""
        result = runner.invoke(app, ["info", "non-existent"])
        assert result.exit_code == 1
        assert "not found" in result.stdout.lower()

    def test_clone_command(self, mock_home: Path) -> None:
        """Test clone command."""
        result = runner.invoke(app, ["clone", "python-dev", "my-python"])
        assert result.exit_code == 0
        assert "Cloned" in result.stdout

        # Verify the profile exists
        result = runner.invoke(app, ["info", "my-python"])
        assert result.exit_code == 0

    def test_clone_command_not_found(self, mock_home: Path) -> None:
        """Test clone command with non-existent source."""
        result = runner.invoke(app, ["clone", "non-existent", "target"])
        assert result.exit_code == 1
        assert "Error" in result.stdout

    def test_use_command(self, mock_home: Path) -> None:
        """Test use command switches profile."""
        result = runner.invoke(app, ["use", "python-dev"])
        assert result.exit_code == 0
        assert "switched" in result.stdout.lower() or "Switching" in result.stdout

    def test_use_command_not_found(self, mock_home: Path) -> None:
        """Test use command with non-existent profile."""
        result = runner.invoke(app, ["use", "non-existent"])
        assert result.exit_code == 1
        assert "not found" in result.stdout.lower()

    def test_remove_command_force(self, mock_home: Path) -> None:
        """Test remove command with --force flag."""
        # First clone a profile
        runner.invoke(app, ["clone", "python-dev", "to-delete"])

        # Then remove it
        result = runner.invoke(app, ["remove", "--force", "to-delete"])
        assert result.exit_code == 0
        assert "deleted" in result.stdout.lower()

    def test_remove_command_not_found(self, mock_home: Path) -> None:
        """Test remove command with non-existent profile."""
        result = runner.invoke(app, ["remove", "--force", "non-existent"])
        assert result.exit_code == 1
        assert "not found" in result.stdout.lower()

    def test_backup_command(self, mock_home: Path) -> None:
        """Test backup command creates backup."""
        # First create some config
        runner.invoke(app, ["use", "python-dev"])

        result = runner.invoke(app, ["backup"])
        assert result.exit_code == 0
        assert "Backup created" in result.stdout

    def test_backups_command_empty(self, mock_home: Path) -> None:
        """Test backups command when no backups exist."""
        result = runner.invoke(app, ["backups"])
        # Either shows "No backups" or empty list
        assert result.exit_code == 0

    def test_restore_command_not_found(self, mock_home: Path) -> None:
        """Test restore command with non-existent backup."""
        result = runner.invoke(app, ["restore", "--yes", "non-existent-backup"])
        assert result.exit_code == 1
        assert "not found" in result.stdout.lower()

    def test_full_workflow(self, mock_home: Path) -> None:
        """Test complete workflow: use -> backup -> restore."""
        # 1. Use a profile
        result = runner.invoke(app, ["use", "python-dev"])
        assert result.exit_code == 0

        # 2. Create backup
        result = runner.invoke(app, ["backup"])
        assert result.exit_code == 0

        # 3. List backups
        result = runner.invoke(app, ["backups"])
        assert result.exit_code == 0
        assert "Available backups" in result.stdout

        # Extract backup name from output
        import re

        match = re.search(r"(\d{8}_\d{6})", result.stdout)
        assert match is not None
        backup_name = match.group(1)

        # 4. Restore from backup
        result = runner.invoke(app, ["restore", "--yes", backup_name])
        assert result.exit_code == 0
        assert "restored" in result.stdout.lower()
