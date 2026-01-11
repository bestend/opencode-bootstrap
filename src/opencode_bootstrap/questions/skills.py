"""Skills configuration questions."""

from __future__ import annotations

from typing import Any

import questionary

from opencode_bootstrap.questions.base import (
    ask_checkbox,
    ask_confirm,
    confirm_selection,
    console,
    print_explanation,
)
from opencode_bootstrap.skills.catalog import (
    SkillCategory,
    get_default_skills,
    get_skills_by_category,
)


def configure_skills(language: str = "Korean") -> dict[str, Any]:
    """Configure skills to install.

    Args:
        language: User's language preference

    Returns:
        Skills configuration dict
    """
    is_korean = language == "Korean"

    print_explanation(
        "스킬은 Claude의 기능을 확장합니다.\n"
        "  기본 스킬이 자동 설치되며, 추가 스킬을 선택할 수 있습니다."
        if is_korean
        else "Skills extend Claude's capabilities.\n"
        "  Default skills will be auto-installed, and you can select additional ones."
    )

    # Show default skills
    default_skills = get_default_skills()
    console.print("[bold]기본 설치 스킬:[/bold]" if is_korean else "[bold]Default skills:[/bold]")
    for skill in default_skills:
        desc = skill.description_ko if is_korean else skill.description
        console.print(f"  [green]✓[/green] [cyan]{skill.name}[/cyan]: [dim]{desc}[/dim]")
    console.print()

    # Ask if user wants additional skills
    add_more = ask_confirm(
        "추가 스킬을 설치하시겠습니까?"
        if is_korean
        else "Would you like to install additional skills?",
        default=False,
    )

    selected_skills = [s.name for s in default_skills]

    if add_more:
        selected_skills.extend(_select_additional_skills(is_korean))

    confirm_selection(
        f"{len(selected_skills)} skills",
        "설치할 스킬" if is_korean else "Skills to install",
    )

    return {
        "skills": selected_skills,
        "auto_install": True,
    }


def _select_additional_skills(is_korean: bool) -> list[str]:
    """Let user select additional skills by category."""
    selected: list[str] = []

    # Group by category
    categories = [
        (SkillCategory.DEVELOPMENT, "개발 워크플로우" if is_korean else "Development Workflow"),
        (SkillCategory.TESTING, "테스팅" if is_korean else "Testing"),
        (SkillCategory.DOCUMENTATION, "문서 처리" if is_korean else "Document Processing"),
        (SkillCategory.PRODUCTIVITY, "생산성" if is_korean else "Productivity"),
        (SkillCategory.BUSINESS, "비즈니스/마케팅" if is_korean else "Business/Marketing"),
    ]

    for category, category_name in categories:
        skills = [s for s in get_skills_by_category(category) if not s.default]
        if not skills:
            continue

        console.print(f"\n[bold cyan]{category_name}:[/bold cyan]")

        choices = []
        for skill in skills:
            desc = skill.description_ko if is_korean else skill.description
            label = f"{skill.name} - {desc}"
            choices.append(questionary.Choice(label, value=skill.name))

        category_selected = ask_checkbox(
            f"{category_name} 스킬 선택:" if is_korean else f"Select {category_name} skills:",
            choices=choices,
        )

        if category_selected:
            selected.extend(category_selected)
            for skill_name in category_selected:
                console.print(f"  [green]✓[/green] {skill_name}")

    return selected
