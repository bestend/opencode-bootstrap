"""Security configuration step."""

from __future__ import annotations

from typing import Any

import questionary

from opencode_bootstrap.questions import (
    WIZARD_STYLE,
    console,
    print_explanation,
)


def configure_security() -> dict[str, Any]:
    """Configure security and sensitive data handling."""
    print_explanation(
        "Configure security and sensitive data handling.\n"
        "  This helps prevent accidental exposure of secrets."
    )

    # Files to never commit
    print_explanation(
        "  Common sensitive files:\n"
        "    • .env, .env.local - Environment variables\n"
        "    • credentials.json, secrets.yaml - API keys\n"
        "    • *.pem, *.key - Private keys"
    )

    sensitive_patterns = questionary.checkbox(
        "Warn when these files are staged:",
        choices=[
            questionary.Choice(".env files", value=".env*", checked=True),
            questionary.Choice("Credential files", value="*credentials*", checked=True),
            questionary.Choice("Secret files", value="*secret*", checked=True),
            questionary.Choice("Key files", value="*.pem,*.key", checked=True),
            questionary.Choice("Config with passwords", value="*password*", checked=True),
        ],
        style=WIZARD_STYLE,
    ).ask()

    if sensitive_patterns:
        console.print(
            f"  [green]✓[/green] Sensitive patterns: [cyan]{len(sensitive_patterns)} patterns[/cyan]"
        )
    else:
        sensitive_patterns = []
        console.print("  [green]✓[/green] Sensitive patterns: [cyan]None[/cyan]")

    # Secret scanning
    scan_for_secrets = questionary.confirm(
        "Scan for hardcoded secrets in code?",
        default=True,
        style=WIZARD_STYLE,
    ).ask()

    console.print(
        f"  [green]✓[/green] Secret scanning: [cyan]{'Enabled' if scan_for_secrets else 'Disabled'}[/cyan]"
    )

    # Environment variable handling
    env_handling = questionary.select(
        "How to handle environment variables in instructions:",
        choices=[
            questionary.Choice("🔒 Never include values (Recommended)", value="never"),
            questionary.Choice("🔒 Placeholder only (e.g., ${API_KEY})", value="placeholder"),
            questionary.Choice("⚠️ Allow with warning", value="warn"),
        ],
        style=WIZARD_STYLE,
    ).ask()

    console.print(f"  [green]✓[/green] Env handling: [cyan]{env_handling}[/cyan]")

    return {
        "sensitive_patterns": sensitive_patterns,
        "scan_for_secrets": scan_for_secrets,
        "env_handling": env_handling,
    }
