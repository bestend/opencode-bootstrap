"""Skills management module."""

from opencode_bootstrap.skills.catalog import (
    SKILL_CATALOG,
    SkillCategory,
    SkillInfo,
    get_default_skills,
    get_skill_by_name,
    get_skills_by_category,
)
from opencode_bootstrap.skills.installer import SkillInstaller

__all__ = [
    "SKILL_CATALOG",
    "SkillCategory",
    "SkillInfo",
    "SkillInstaller",
    "get_default_skills",
    "get_skill_by_name",
    "get_skills_by_category",
]
