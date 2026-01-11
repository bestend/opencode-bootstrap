"""Skill catalog - curated list of awesome Claude skills."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class SkillCategory(Enum):
    """Skill category enum."""

    ESSENTIAL = "essential"  # 개발자 필수
    DEVELOPMENT = "development"  # 개발 워크플로우
    TESTING = "testing"  # 테스트
    DOCUMENTATION = "documentation"  # 문서화
    PRODUCTIVITY = "productivity"  # 생산성
    BUSINESS = "business"  # 비즈니스/마케팅


@dataclass
class SkillInfo:
    """Skill information."""

    name: str
    description: str
    description_ko: str
    source: str  # github:user/repo/path or URL
    category: SkillCategory
    default: bool = False  # 기본 설치 여부
    tags: list[str] | None = None

    def __post_init__(self) -> None:
        if self.tags is None:
            self.tags = []


# Curated skill catalog from awesome-claude-skills
SKILL_CATALOG: list[SkillInfo] = [
    # ===== Essential Skills (기본 설치) =====
    SkillInfo(
        name="webapp-testing",
        description="Test local web apps with Playwright - verify frontend, debug UI, screenshots",
        description_ko="Playwright로 웹앱 테스트 - 프론트엔드 검증, UI 디버깅, 스크린샷",
        source="github:ComposioHQ/awesome-claude-skills/webapp-testing",
        category=SkillCategory.ESSENTIAL,
        default=True,
        tags=["testing", "playwright", "web"],
    ),
    SkillInfo(
        name="mcp-builder",
        description="Guide for creating MCP servers to integrate external APIs with LLMs",
        description_ko="외부 API를 LLM과 연동하는 MCP 서버 빌드 가이드",
        source="github:ComposioHQ/awesome-claude-skills/mcp-builder",
        category=SkillCategory.ESSENTIAL,
        default=True,
        tags=["mcp", "api", "integration"],
    ),
    SkillInfo(
        name="skill-creator",
        description="Guide for creating effective Claude Skills with workflows and integrations",
        description_ko="워크플로우와 통합을 갖춘 효과적인 Claude 스킬 생성 가이드",
        source="github:ComposioHQ/awesome-claude-skills/skill-creator",
        category=SkillCategory.ESSENTIAL,
        default=True,
        tags=["skill", "meta"],
    ),
    SkillInfo(
        name="changelog-generator",
        description="Auto-create user-facing changelogs from git commits",
        description_ko="git commit에서 사용자용 changelog 자동 생성",
        source="github:ComposioHQ/awesome-claude-skills/changelog-generator",
        category=SkillCategory.ESSENTIAL,
        default=True,
        tags=["git", "changelog", "release"],
    ),
    # ===== Development Skills =====
    SkillInfo(
        name="test-driven-development",
        description="TDD workflow - write tests before implementation",
        description_ko="TDD 워크플로우 - 구현 전 테스트 작성",
        source="github:obra/superpowers/skills/test-driven-development",
        category=SkillCategory.DEVELOPMENT,
        default=False,
        tags=["tdd", "testing", "workflow"],
    ),
    SkillInfo(
        name="finishing-a-development-branch",
        description="Guides completion of development work with clear options",
        description_ko="명확한 옵션으로 개발 작업 완료 가이드",
        source="github:obra/superpowers/skills/finishing-a-development-branch",
        category=SkillCategory.DEVELOPMENT,
        default=False,
        tags=["git", "workflow", "branch"],
    ),
    SkillInfo(
        name="using-git-worktrees",
        description="Create isolated git worktrees with smart directory selection",
        description_ko="스마트 디렉토리 선택으로 격리된 git worktree 생성",
        source="github:obra/superpowers/skills/using-git-worktrees",
        category=SkillCategory.DEVELOPMENT,
        default=False,
        tags=["git", "worktree"],
    ),
    SkillInfo(
        name="software-architecture",
        description="Clean Architecture, SOLID principles, and design patterns",
        description_ko="Clean Architecture, SOLID 원칙, 디자인 패턴",
        source="github:NeoLabHQ/context-engineering-kit/plugins/ddd/skills/software-architecture",
        category=SkillCategory.DEVELOPMENT,
        default=False,
        tags=["architecture", "solid", "patterns"],
    ),
    SkillInfo(
        name="systematic-debugging",
        description="Systematic approach to debugging with root cause analysis",
        description_ko="근본 원인 분석을 통한 체계적 디버깅 접근법",
        source="github:obra/superpowers/skills/systematic-debugging",
        category=SkillCategory.DEVELOPMENT,
        default=False,
        tags=["debugging", "errors"],
    ),
    SkillInfo(
        name="prompt-engineering",
        description="Prompt engineering techniques and Anthropic best practices",
        description_ko="프롬프트 엔지니어링 기법과 Anthropic 베스트 프랙티스",
        source="github:NeoLabHQ/context-engineering-kit/plugins/customaize-agent/skills/prompt-engineering",
        category=SkillCategory.DEVELOPMENT,
        default=False,
        tags=["prompt", "ai"],
    ),
    SkillInfo(
        name="artifacts-builder",
        description="Create elaborate React/Tailwind/shadcn HTML artifacts",
        description_ko="React/Tailwind/shadcn HTML 아티팩트 생성",
        source="github:anthropics/skills/web-artifacts-builder",
        category=SkillCategory.DEVELOPMENT,
        default=False,
        tags=["react", "tailwind", "ui"],
    ),
    SkillInfo(
        name="playwright-browser-automation",
        description="Model-invoked Playwright automation for web testing",
        description_ko="웹 테스트를 위한 모델 호출 Playwright 자동화",
        source="github:lackeyjb/playwright-skill",
        category=SkillCategory.TESTING,
        default=False,
        tags=["playwright", "automation", "testing"],
    ),
    SkillInfo(
        name="d3js-visualization",
        description="Create D3 charts and interactive data visualizations",
        description_ko="D3 차트 및 인터랙티브 데이터 시각화 생성",
        source="github:chrisvoncsefalvay/claude-d3js-skill",
        category=SkillCategory.DEVELOPMENT,
        default=False,
        tags=["d3", "visualization", "charts"],
    ),
    # ===== Documentation Skills =====
    SkillInfo(
        name="docx",
        description="Create, edit, analyze Word docs with tracked changes",
        description_ko="변경 추적 기능으로 Word 문서 생성, 편집, 분석",
        source="github:anthropics/skills/skills/docx",
        category=SkillCategory.DOCUMENTATION,
        default=False,
        tags=["word", "documents"],
    ),
    SkillInfo(
        name="pdf",
        description="Extract text, tables, metadata, merge & annotate PDFs",
        description_ko="PDF에서 텍스트, 표, 메타데이터 추출 및 병합, 주석",
        source="github:anthropics/skills/skills/pdf",
        category=SkillCategory.DOCUMENTATION,
        default=False,
        tags=["pdf", "documents"],
    ),
    SkillInfo(
        name="pptx",
        description="Read, generate, and adjust PowerPoint slides",
        description_ko="PowerPoint 슬라이드 읽기, 생성, 조정",
        source="github:anthropics/skills/skills/pptx",
        category=SkillCategory.DOCUMENTATION,
        default=False,
        tags=["powerpoint", "slides"],
    ),
    SkillInfo(
        name="xlsx",
        description="Spreadsheet manipulation: formulas, charts, data transforms",
        description_ko="스프레드시트 조작: 수식, 차트, 데이터 변환",
        source="github:anthropics/skills/skills/xlsx",
        category=SkillCategory.DOCUMENTATION,
        default=False,
        tags=["excel", "spreadsheet"],
    ),
    # ===== Business/Marketing Skills =====
    SkillInfo(
        name="internal-comms",
        description="Write internal communications using company-specific formats",
        description_ko="회사 형식에 맞는 내부 커뮤니케이션 작성",
        source="github:ComposioHQ/awesome-claude-skills/internal-comms",
        category=SkillCategory.BUSINESS,
        default=False,
        tags=["communication", "business"],
    ),
    SkillInfo(
        name="brand-guidelines",
        description="Apply brand colors and typography for consistent visual identity",
        description_ko="일관된 시각적 아이덴티티를 위한 브랜드 색상 및 타이포그래피 적용",
        source="github:ComposioHQ/awesome-claude-skills/brand-guidelines",
        category=SkillCategory.BUSINESS,
        default=False,
        tags=["brand", "design"],
    ),
    SkillInfo(
        name="content-research-writer",
        description="Research, add citations, improve hooks for quality content",
        description_ko="리서치, 인용 추가, 고품질 콘텐츠를 위한 훅 개선",
        source="github:ComposioHQ/awesome-claude-skills/content-research-writer",
        category=SkillCategory.BUSINESS,
        default=False,
        tags=["content", "writing"],
    ),
    # ===== Productivity Skills =====
    SkillInfo(
        name="file-organizer",
        description="Intelligently organize files, find duplicates, suggest structures",
        description_ko="지능적 파일 정리, 중복 찾기, 구조 제안",
        source="github:ComposioHQ/awesome-claude-skills/file-organizer",
        category=SkillCategory.PRODUCTIVITY,
        default=False,
        tags=["files", "organization"],
    ),
    SkillInfo(
        name="tailored-resume-generator",
        description="Generate tailored resumes for job applications",
        description_ko="취업 지원을 위한 맞춤형 이력서 생성",
        source="github:ComposioHQ/awesome-claude-skills/tailored-resume-generator",
        category=SkillCategory.PRODUCTIVITY,
        default=False,
        tags=["resume", "career"],
    ),
    SkillInfo(
        name="video-downloader",
        description="Download videos from YouTube and other platforms",
        description_ko="YouTube 및 기타 플랫폼에서 비디오 다운로드",
        source="github:ComposioHQ/awesome-claude-skills/video-downloader",
        category=SkillCategory.PRODUCTIVITY,
        default=False,
        tags=["video", "download"],
    ),
]


def get_default_skills() -> list[SkillInfo]:
    """Get skills marked as default for installation."""
    return [s for s in SKILL_CATALOG if s.default]


def get_skills_by_category(category: SkillCategory) -> list[SkillInfo]:
    """Get skills by category."""
    return [s for s in SKILL_CATALOG if s.category == category]


def get_skill_by_name(name: str) -> SkillInfo | None:
    """Get skill by name."""
    for skill in SKILL_CATALOG:
        if skill.name == name:
            return skill
    return None
