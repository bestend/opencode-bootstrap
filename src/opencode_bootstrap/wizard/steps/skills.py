"""Skills configuration step."""

from __future__ import annotations

from typing import Any

import questionary

from opencode_bootstrap.questions import (
    WIZARD_STYLE,
    console,
    print_explanation,
)
from opencode_bootstrap.skills.catalog import (
    SkillCategory,
    get_default_skills,
    get_skills_by_category,
)


def configure_skills(language: str) -> dict[str, Any]:
    """Configure skills to install from awesome-claude-skills."""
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
    add_more = questionary.confirm(
        "추가 스킬을 설치하시겠습니까?" if is_korean else "Install additional skills?",
        default=False,
        style=WIZARD_STYLE,
    ).ask()

    selected_skills = [s.name for s in default_skills]

    if add_more:
        # Group by category
        categories = [
            (SkillCategory.DEVELOPMENT, "개발 워크플로우" if is_korean else "Development"),
            (SkillCategory.TESTING, "테스팅" if is_korean else "Testing"),
            (SkillCategory.DOCUMENTATION, "문서 처리" if is_korean else "Documentation"),
            (SkillCategory.PRODUCTIVITY, "생산성" if is_korean else "Productivity"),
            (SkillCategory.BUSINESS, "비즈니스" if is_korean else "Business"),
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

            category_selected = questionary.checkbox(
                f"{category_name}:",
                choices=choices,
                style=WIZARD_STYLE,
            ).ask()

            if category_selected:
                selected_skills.extend(category_selected)
                for skill_name in category_selected:
                    console.print(f"  [green]✓[/green] {skill_name}")

    console.print(
        f"\n  [green]✓[/green] {'설치할 스킬' if is_korean else 'Skills to install'}: "
        f"[cyan]{len(selected_skills)} skills[/cyan]"
    )

    return {
        "selected": selected_skills,
        "auto_install": True,
    }
