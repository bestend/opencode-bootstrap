"""Tests for new CLI commands: doctor, export, import, diff, init."""

from __future__ import annotations

import tempfile
import uuid
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from typer.testing import CliRunner

from opencode_bootstrap.cli import app

runner = CliRunner()


class TestDoctorCommand:
    """Test doctor command."""

    def test_doctor_runs(self, mock_home: Path) -> None:
        """Test doctor command runs without error."""
        result = runner.invoke(app, ["doctor"])
        assert result.exit_code == 0
        assert "OpenCode Bootstrap Doctor" in result.stdout

    def test_doctor_shows_checks(self, mock_home: Path) -> None:
        """Test doctor command shows configuration checks."""
        result = runner.invoke(app, ["doctor"])
        assert result.exit_code == 0
        # Should show some check results
        assert "✓" in result.stdout or "⚠" in result.stdout or "✗" in result.stdout


class TestExportCommand:
    """Test export command."""

    def test_export_preset(self, mock_home: Path) -> None:
        """Test exporting a preset profile."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "exported.yaml"
            result = runner.invoke(app, ["export", "python-dev", "-o", str(output_path)])
            assert result.exit_code == 0
            assert "exported" in result.stdout.lower()
            assert output_path.exists()

    def test_export_not_found(self, mock_home: Path) -> None:
        """Test exporting non-existent profile."""
        result = runner.invoke(app, ["export", "non-existent"])
        assert result.exit_code == 1
        assert "not found" in result.stdout.lower()

    def test_export_creates_valid_yaml(self, mock_home: Path) -> None:
        """Test exported file is valid YAML."""
        import yaml

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "exported.yaml"
            runner.invoke(app, ["export", "python-dev", "-o", str(output_path)])

            with open(output_path) as f:
                data = yaml.safe_load(f)

            assert data is not None
            assert "name" in data
            assert data["preset"] is False  # Should not be marked as preset


class TestImportCommand:
    """Test import command."""

    def test_import_profile(self, mock_home: Path) -> None:
        """Test importing a profile from file."""
        import yaml

        # Use unique name to avoid collision
        unique_name = f"test-import-{uuid.uuid4().hex[:8]}"

        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a profile file
            profile_path = Path(tmpdir) / "test-profile.yaml"
            profile_data = {
                "name": unique_name,
                "description": "Test import profile",
                "version": "1.0",
                "settings": {"language": "English"},
            }
            with open(profile_path, "w") as f:
                yaml.dump(profile_data, f)

            result = runner.invoke(app, ["import", str(profile_path)])
            assert result.exit_code == 0, f"Failed with: {result.stdout}"
            assert "imported" in result.stdout.lower()

    def test_import_with_custom_name(self, mock_home: Path) -> None:
        """Test importing with custom name."""
        import yaml

        # Use unique name to avoid collision
        unique_name = f"custom-name-{uuid.uuid4().hex[:8]}"

        with tempfile.TemporaryDirectory() as tmpdir:
            profile_path = Path(tmpdir) / "original.yaml"
            profile_data = {"name": "original", "version": "1.0", "settings": {}}
            with open(profile_path, "w") as f:
                yaml.dump(profile_data, f)

            result = runner.invoke(app, ["import", str(profile_path), "--name", unique_name])
            assert result.exit_code == 0, f"Failed with: {result.stdout}"
            assert unique_name in result.stdout

    def test_import_file_not_found(self, mock_home: Path) -> None:
        """Test importing non-existent file."""
        result = runner.invoke(app, ["import", "/non/existent/file.yaml"])
        assert result.exit_code == 1
        assert "not found" in result.stdout.lower()

    def test_import_invalid_yaml(self, mock_home: Path) -> None:
        """Test importing invalid YAML file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            invalid_path = Path(tmpdir) / "invalid.yaml"
            invalid_path.write_text("{{invalid: yaml: content")

            result = runner.invoke(app, ["import", str(invalid_path)])
            assert result.exit_code == 1


class TestDiffCommand:
    """Test diff command."""

    def test_diff_shows_changes(self, mock_home: Path) -> None:
        """Test diff command shows changes."""
        # First use a profile to create config
        runner.invoke(app, ["use", "python-dev"])

        result = runner.invoke(app, ["diff", "go-dev"])
        assert result.exit_code == 0
        assert "Changes for profile" in result.stdout

    def test_diff_not_found(self, mock_home: Path) -> None:
        """Test diff with non-existent profile."""
        result = runner.invoke(app, ["diff", "non-existent"])
        assert result.exit_code == 1
        assert "not found" in result.stdout.lower()


class TestExportImportRoundtrip:
    """Test export/import roundtrip."""

    def test_roundtrip(self, mock_home: Path) -> None:
        """Test that export -> import preserves profile data."""
        import yaml

        # Use unique name to avoid collision
        unique_name = f"roundtrip-{uuid.uuid4().hex[:8]}"

        with tempfile.TemporaryDirectory() as tmpdir:
            export_path = Path(tmpdir) / "roundtrip.yaml"

            # Export
            runner.invoke(app, ["export", "python-dev", "-o", str(export_path)])

            # Import with new name
            result = runner.invoke(app, ["import", str(export_path), "--name", unique_name])
            assert result.exit_code == 0, f"Failed with: {result.stdout}"

            # Verify profile exists and has correct data
            result = runner.invoke(app, ["info", unique_name])
            assert result.exit_code == 0
            assert unique_name in result.stdout
