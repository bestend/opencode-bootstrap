"""Tests for skills module."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

from opencode_bootstrap.skills.catalog import (
    SKILL_CATALOG,
    SkillCategory,
    SkillInfo,
    get_default_skills,
    get_skill_by_name,
    get_skills_by_category,
)
from opencode_bootstrap.skills.installer import SkillInstaller


class TestSkillInfo:
    """Tests for SkillInfo dataclass."""

    def test_skill_info_creation(self) -> None:
        """Test creating a SkillInfo instance."""
        skill = SkillInfo(
            name="test-skill",
            description="Test skill description",
            description_ko="테스트 스킬 설명",
            source="github:test/repo/skill",
            category=SkillCategory.ESSENTIAL,
            default=True,
            tags=["test", "example"],
        )

        assert skill.name == "test-skill"
        assert skill.description == "Test skill description"
        assert skill.description_ko == "테스트 스킬 설명"
        assert skill.source == "github:test/repo/skill"
        assert skill.category == SkillCategory.ESSENTIAL
        assert skill.default is True
        assert skill.tags == ["test", "example"]

    def test_skill_info_default_tags(self) -> None:
        """Test that tags defaults to empty list."""
        skill = SkillInfo(
            name="no-tags-skill",
            description="Skill without tags",
            description_ko="태그 없는 스킬",
            source="github:test/repo",
            category=SkillCategory.DEVELOPMENT,
        )

        assert skill.tags == []


class TestSkillCatalog:
    """Tests for skill catalog functions."""

    def test_catalog_not_empty(self) -> None:
        """Test that skill catalog has entries."""
        assert len(SKILL_CATALOG) > 0

    def test_get_default_skills(self) -> None:
        """Test getting default skills."""
        defaults = get_default_skills()

        assert len(defaults) > 0
        for skill in defaults:
            assert skill.default is True

    def test_default_skills_are_essential(self) -> None:
        """Test that all default skills are in ESSENTIAL category."""
        defaults = get_default_skills()

        for skill in defaults:
            assert skill.category == SkillCategory.ESSENTIAL

    def test_get_skills_by_category_essential(self) -> None:
        """Test getting skills by ESSENTIAL category."""
        essential = get_skills_by_category(SkillCategory.ESSENTIAL)

        assert len(essential) > 0
        for skill in essential:
            assert skill.category == SkillCategory.ESSENTIAL

    def test_get_skills_by_category_development(self) -> None:
        """Test getting skills by DEVELOPMENT category."""
        dev_skills = get_skills_by_category(SkillCategory.DEVELOPMENT)

        assert len(dev_skills) >= 0  # May be empty in some cases
        for skill in dev_skills:
            assert skill.category == SkillCategory.DEVELOPMENT

    def test_get_skill_by_name_found(self) -> None:
        """Test finding a skill by name."""
        # Use first skill from catalog
        first_skill = SKILL_CATALOG[0]
        found = get_skill_by_name(first_skill.name)

        assert found is not None
        assert found.name == first_skill.name

    def test_get_skill_by_name_not_found(self) -> None:
        """Test searching for non-existent skill."""
        found = get_skill_by_name("non-existent-skill-xyz")

        assert found is None

    def test_known_default_skills_exist(self) -> None:
        """Test that known default skills exist."""
        expected_defaults = [
            "webapp-testing",
            "mcp-builder",
            "skill-creator",
            "changelog-generator",
        ]

        for name in expected_defaults:
            skill = get_skill_by_name(name)
            assert skill is not None, f"Default skill '{name}' should exist"
            assert skill.default is True, f"Skill '{name}' should be marked as default"

    def test_all_skills_have_required_fields(self) -> None:
        """Test that all skills have required fields populated."""
        for skill in SKILL_CATALOG:
            assert skill.name, "Skill must have a name"
            assert skill.description, "Skill must have a description"
            assert skill.description_ko, "Skill must have a Korean description"
            assert skill.source, "Skill must have a source"
            assert skill.category is not None, "Skill must have a category"


class TestSkillInstaller:
    """Tests for SkillInstaller class."""

    def test_installer_creates_directory(self, temp_dir: Path) -> None:
        """Test that installer creates skill directory."""
        skill_dir = temp_dir / "skills"
        assert not skill_dir.exists()

        installer = SkillInstaller(skill_dir)

        assert skill_dir.exists()
        assert installer.skill_dir == skill_dir

    def test_is_installed_returns_false_for_missing(self, temp_dir: Path) -> None:
        """Test is_installed returns False for non-existent skill."""
        installer = SkillInstaller(temp_dir / "skills")

        assert installer.is_installed("non-existent") is False

    def test_is_installed_returns_true_for_skill_with_md(self, temp_dir: Path) -> None:
        """Test is_installed returns True when skill has .md file."""
        skill_dir = temp_dir / "skills"
        skill_path = skill_dir / "test-skill"
        skill_path.mkdir(parents=True)
        (skill_path / "SKILL.md").write_text("# Test Skill")

        installer = SkillInstaller(skill_dir)

        assert installer.is_installed("test-skill") is True

    def test_is_installed_returns_true_for_any_md(self, temp_dir: Path) -> None:
        """Test is_installed returns True when skill has any .md file."""
        skill_dir = temp_dir / "skills"
        skill_path = skill_dir / "test-skill"
        skill_path.mkdir(parents=True)
        (skill_path / "README.md").write_text("# README")

        installer = SkillInstaller(skill_dir)

        assert installer.is_installed("test-skill") is True

    def test_list_installed_empty(self, temp_dir: Path) -> None:
        """Test list_installed returns empty list when no skills."""
        installer = SkillInstaller(temp_dir / "skills")

        assert installer.list_installed() == []

    def test_list_installed_with_skills(self, temp_dir: Path) -> None:
        """Test list_installed returns installed skills."""
        skill_dir = temp_dir / "skills"

        # Create two skills
        for name in ["skill-a", "skill-b"]:
            skill_path = skill_dir / name
            skill_path.mkdir(parents=True)
            (skill_path / "SKILL.md").write_text(f"# {name}")

        installer = SkillInstaller(skill_dir)
        installed = installer.list_installed()

        assert "skill-a" in installed
        assert "skill-b" in installed
        assert len(installed) == 2

    def test_uninstall_removes_skill(self, temp_dir: Path) -> None:
        """Test uninstall removes skill directory."""
        skill_dir = temp_dir / "skills"
        skill_path = skill_dir / "test-skill"
        skill_path.mkdir(parents=True)
        (skill_path / "SKILL.md").write_text("# Test")

        installer = SkillInstaller(skill_dir)
        assert installer.is_installed("test-skill") is True

        result = installer.uninstall("test-skill")

        assert result is True
        assert installer.is_installed("test-skill") is False

    def test_uninstall_returns_false_for_missing(self, temp_dir: Path) -> None:
        """Test uninstall returns False for non-existent skill."""
        installer = SkillInstaller(temp_dir / "skills")

        result = installer.uninstall("non-existent")

        assert result is False

    def test_install_unknown_source_type(self, temp_dir: Path) -> None:
        """Test install returns False for unknown source type."""
        skill = SkillInfo(
            name="unknown-source",
            description="Test",
            description_ko="테스트",
            source="ftp://some/path",  # Unknown source type
            category=SkillCategory.DEVELOPMENT,
        )

        installer = SkillInstaller(temp_dir / "skills")
        result = installer.install(skill, quiet=True)

        assert result is False

    def test_has_gh_cli_returns_bool(self, temp_dir: Path) -> None:
        """Test _has_gh_cli returns boolean."""
        installer = SkillInstaller(temp_dir / "skills")

        result = installer._has_gh_cli()

        assert isinstance(result, bool)

    @patch("subprocess.run")
    def test_has_gh_cli_true_when_available(self, mock_run: MagicMock, temp_dir: Path) -> None:
        """Test _has_gh_cli returns True when gh is available."""
        mock_run.return_value = MagicMock(returncode=0)

        installer = SkillInstaller(temp_dir / "skills")
        result = installer._has_gh_cli()

        assert result is True

    @patch("subprocess.run")
    def test_has_gh_cli_false_when_not_available(self, mock_run: MagicMock, temp_dir: Path) -> None:
        """Test _has_gh_cli returns False when gh is not available."""
        mock_run.side_effect = FileNotFoundError()

        installer = SkillInstaller(temp_dir / "skills")
        result = installer._has_gh_cli()

        assert result is False


class TestSkillCategories:
    """Tests for SkillCategory enum."""

    def test_all_categories_exist(self) -> None:
        """Test that all expected categories exist."""
        expected = [
            "ESSENTIAL",
            "DEVELOPMENT",
            "TESTING",
            "DOCUMENTATION",
            "PRODUCTIVITY",
            "BUSINESS",
        ]

        for name in expected:
            assert hasattr(SkillCategory, name)

    def test_category_values(self) -> None:
        """Test category enum values."""
        assert SkillCategory.ESSENTIAL.value == "essential"
        assert SkillCategory.DEVELOPMENT.value == "development"
        assert SkillCategory.TESTING.value == "testing"
        assert SkillCategory.DOCUMENTATION.value == "documentation"
        assert SkillCategory.PRODUCTIVITY.value == "productivity"
        assert SkillCategory.BUSINESS.value == "business"
