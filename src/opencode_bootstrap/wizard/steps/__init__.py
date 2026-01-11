"""Wizard step configuration modules."""

from opencode_bootstrap.wizard.steps.git import configure_git
from opencode_bootstrap.wizard.steps.language import (
    configure_go,
    configure_javascript,
    configure_python,
    configure_rust,
)
from opencode_bootstrap.wizard.steps.opencode import configure_opencode_extensions
from opencode_bootstrap.wizard.steps.security import configure_security
from opencode_bootstrap.wizard.steps.skills import configure_skills
from opencode_bootstrap.wizard.steps.style import configure_ai_style, configure_documentation
from opencode_bootstrap.wizard.steps.testing import configure_testing

__all__ = [
    "configure_git",
    "configure_go",
    "configure_javascript",
    "configure_python",
    "configure_rust",
    "configure_opencode_extensions",
    "configure_security",
    "configure_skills",
    "configure_ai_style",
    "configure_documentation",
    "configure_testing",
]
