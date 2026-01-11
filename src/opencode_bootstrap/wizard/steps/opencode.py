"""OpenCode extensions configuration step."""

from __future__ import annotations

from typing import Any

import questionary

from opencode_bootstrap.questions import (
    WIZARD_STYLE,
    console,
)


def _build_test_command(tool_config: dict[str, Any]) -> dict[str, Any]:
    """Build test command based on selected tools."""
    framework = tool_config.get("test_framework", "pytest")
    pkg_manager = tool_config.get("package_manager", "uv")

    if framework == "pytest":
        if pkg_manager == "uv":
            cov_cmd = "uv run pytest --cov=. --cov-report=term-missing"
        else:
            cov_cmd = "pytest --cov=. --cov-report=term-missing"

        template = f"""Run the test suite with coverage.

**Command**: `{cov_cmd}`

## Instructions

1. Run tests with coverage enabled
2. If tests fail:
   - Analyze the failure output carefully
   - Identify the root cause (code bug vs test bug)
   - Suggest minimal fix without changing unrelated code
3. If tests pass:
   - Report coverage summary
   - Highlight any files with low coverage (<80%)

## Common Issues

- **Import errors**: Check if dependencies are installed (`{pkg_manager} sync`)
- **Fixture not found**: Verify conftest.py is in correct location
- **Async test failures**: Ensure pytest-asyncio is installed and configured
"""
    elif framework == "vitest":
        template = """Run the test suite with coverage.

**Command**: `pnpm test` or `npm test`

## Instructions

1. Run vitest with coverage enabled
2. If tests fail:
   - Analyze the failure output
   - Check for async/timing issues
   - Suggest minimal fix
3. Report coverage summary

## Common Issues

- **Module not found**: Run `pnpm install` first
- **Timeout errors**: Check for unresolved promises
- **Mock issues**: Verify mock setup in test file
"""
    elif framework == "jest":
        template = """Run the test suite with coverage.

**Command**: `pnpm test -- --coverage` or `npm test -- --coverage`

## Instructions

1. Run jest with coverage enabled
2. If tests fail:
   - Analyze the failure output
   - Check for snapshot mismatches
   - Suggest minimal fix
3. Report coverage summary
"""
    elif framework == "go":
        template = """Run the test suite with coverage.

**Command**: `go test -v -cover ./...`

## Instructions

1. Run all tests with verbose output and coverage
2. If tests fail:
   - Analyze the failure output
   - Check table-driven test cases
   - Suggest minimal fix
3. Report coverage percentage
"""
    elif framework == "cargo":
        template = """Run the test suite.

**Command**: `cargo test`

## Instructions

1. Run all tests including doc tests
2. If tests fail:
   - Analyze the failure output
   - Check assertion messages
   - Suggest minimal fix
3. For coverage, suggest using cargo-tarpaulin
"""
    else:
        template = f"""Run the test suite.

Detected framework: {framework}

1. Run tests with coverage if available
2. Analyze any failures and suggest fixes
3. Report test summary
"""

    return {
        "name": "test",
        "description": "Run tests with coverage",
        "template": template,
        "agent": "build",
    }


def _build_lint_command(tool_config: dict[str, Any]) -> dict[str, Any]:
    """Build lint command based on selected linter."""
    linter = tool_config.get("linter", "ruff")
    pkg_manager = tool_config.get("package_manager", "uv")

    if linter == "ruff":
        if pkg_manager == "uv":
            cmd = "uvx ruff check ."
            fix_cmd = "uvx ruff check --fix ."
        else:
            cmd = "ruff check ."
            fix_cmd = "ruff check --fix ."

        template = f"""Run linter and fix issues.

**Commands**:
- Check: `{cmd}`
- Auto-fix: `{fix_cmd}`

## Instructions

1. Run ruff check first to see all issues
2. Apply auto-fix for safe fixes
3. For remaining issues:
   - Explain what the rule means
   - Show how to fix manually
   - Or suggest adding to ignore if intentional

## Common Rules

- **F401**: Unused import - remove or use the import
- **E501**: Line too long - break into multiple lines
- **I001**: Import order - ruff can auto-fix this
- **UP**: Pyupgrade rules - modernize syntax
"""
    elif linter == "eslint":
        template = """Run ESLint and fix issues.

**Commands**:
- Check: `pnpm eslint .` or `npx eslint .`
- Auto-fix: `pnpm eslint --fix .`

## Instructions

1. Run eslint to see all issues
2. Apply auto-fix for safe fixes
3. For remaining issues:
   - Explain what the rule means
   - Show how to fix manually

## Common Rules

- **no-unused-vars**: Remove or use the variable
- **@typescript-eslint/no-explicit-any**: Add proper types
- **react-hooks/exhaustive-deps**: Fix dependency array
"""
    elif linter == "golangci-lint":
        template = """Run golangci-lint.

**Command**: `golangci-lint run`

## Instructions

1. Run linter with default configuration
2. For each issue:
   - Explain the linter rule
   - Show how to fix
3. Suggest adding .golangci.yml if not present
"""
    elif linter == "clippy":
        template = """Run Clippy linter.

**Command**: `cargo clippy -- -W clippy::pedantic`

## Instructions

1. Run clippy with pedantic warnings
2. For each warning:
   - Explain what the lint catches
   - Show the idiomatic fix
3. Use `#[allow(clippy::...)]` only when justified
"""
    else:
        template = f"""Run linter: {linter}

1. Run the linter
2. Analyze issues found
3. Apply fixes or suggest manual changes
"""

    return {
        "name": "lint",
        "description": "Run linter and fix issues",
        "template": template,
        "agent": "build",
    }


def _build_format_command(tool_config: dict[str, Any]) -> dict[str, Any]:
    """Build format command based on selected formatter."""
    formatter = tool_config.get("formatter", "ruff")
    pkg_manager = tool_config.get("package_manager", "uv")

    if formatter == "ruff":
        if pkg_manager == "uv":
            cmd = "uvx ruff format ."
        else:
            cmd = "ruff format ."

        template = f"""Format all code files.

**Command**: `{cmd}`

## Instructions

1. Run ruff format on all Python files
2. Report which files were modified
3. If formatting conflicts with linting, prioritize lint rules

## Configuration

Ruff format respects `pyproject.toml` settings:
- `line-length`: Default 88 (Black compatible)
- `quote-style`: "double" (default) or "single"
- `indent-style`: "space" (default) or "tab"
"""
    elif formatter == "black":
        template = """Format all code files with Black.

**Command**: `black .`

## Instructions

1. Run black on all Python files
2. Report which files were modified
3. Black is opinionated - minimal configuration needed

## Configuration

Black uses `pyproject.toml`:
- `line-length`: Default 88
- `target-version`: Python version(s) to support
"""
    elif formatter == "prettier":
        template = """Format all code files with Prettier.

**Command**: `pnpm prettier --write .` or `npx prettier --write .`

## Instructions

1. Run prettier on all supported files
2. Report which files were modified
3. Respect .prettierignore for exclusions

## Configuration

Prettier uses `.prettierrc` or `package.json`:
- `tabWidth`: Default 2
- `semi`: Default true
- `singleQuote`: Default false
"""
    elif formatter == "gofmt":
        template = """Format all Go files.

**Command**: `gofmt -w .` or `go fmt ./...`

## Instructions

1. Run gofmt on all Go files
2. Report which files were modified
3. gofmt is the standard - no configuration needed
"""
    elif formatter == "rustfmt":
        template = """Format all Rust files.

**Command**: `cargo fmt`

## Instructions

1. Run rustfmt on all Rust files
2. Report which files were modified
3. Respect rustfmt.toml if present
"""
    else:
        template = f"""Format code with: {formatter}

1. Run the formatter
2. Report which files were modified
"""

    return {
        "name": "format",
        "description": "Format code",
        "template": template,
        "agent": "build",
    }


def _build_typecheck_command(tool_config: dict[str, Any]) -> dict[str, Any] | None:
    """Build type-check command based on selected type checker."""
    type_checker = tool_config.get("type_checker")
    pkg_manager = tool_config.get("package_manager", "uv")

    if not type_checker or type_checker == "none":
        return None

    if type_checker == "mypy":
        if pkg_manager == "uv":
            cmd = "uvx mypy ."
        else:
            cmd = "mypy ."

        template = f"""Run type checker.

**Command**: `{cmd}`

## Instructions

1. Run mypy on all Python files
2. For type errors:
   - Explain what the error means
   - Show how to add proper type hints
   - Avoid `# type: ignore` unless truly necessary
3. Report summary of errors/warnings

## Common Errors

- **Missing return type**: Add `-> ReturnType` to function
- **Incompatible types**: Check if cast or type guard needed
- **Missing type stubs**: Install stubs or add `py.typed`
- **Any type**: Add specific type annotation
"""
    elif type_checker == "pyright":
        template = """Run Pyright type checker.

**Command**: `pyright` or `npx pyright`

## Instructions

1. Run pyright on all Python files
2. For type errors:
   - Explain what the error means
   - Show how to fix with proper types
3. Report summary

Pyright is stricter than mypy by default.
"""
    elif type_checker == "ty":
        if pkg_manager == "uv":
            cmd = "uvx ty check ."
        else:
            cmd = "ty check ."

        template = f"""Run ty type checker.

**Command**: `{cmd}`

## Instructions

1. Run ty on all Python files
2. For type errors:
   - Explain what the error means
   - Show how to fix with proper types
3. Report summary

ty is a fast type checker from the ruff team.
"""
    elif type_checker == "tsc":
        template = """Run TypeScript compiler for type checking.

**Command**: `pnpm tsc --noEmit` or `npx tsc --noEmit`

## Instructions

1. Run tsc in check-only mode (no output files)
2. For type errors:
   - Explain what the error means
   - Show how to fix (type annotation, type guard, etc.)
3. Report summary

## Common Errors

- **TS2322**: Type mismatch - check assigned value
- **TS2339**: Property doesn't exist - check object type
- **TS7006**: Parameter has implicit any - add type annotation
"""
    else:
        return None

    return {
        "name": "typecheck",
        "description": "Run type checker",
        "template": template,
        "agent": "build",
    }


def _build_review_command() -> dict[str, Any]:
    """Build code review command."""
    template = """Review recent code changes.

## Instructions

1. Get recent changes:
   - `git diff HEAD~1` for last commit
   - `git diff --staged` for staged changes
   - `git diff` for unstaged changes

2. Review for:
   - **Correctness**: Logic errors, edge cases, off-by-one errors
   - **Security**: SQL injection, XSS, hardcoded secrets, path traversal
   - **Performance**: N+1 queries, unnecessary loops, memory leaks
   - **Maintainability**: Code duplication, unclear naming, missing tests
   - **Best Practices**: Error handling, logging, type safety

3. Provide feedback:
   - Be specific with line numbers
   - Explain WHY something is problematic
   - Suggest concrete improvements
   - Praise good patterns when found

## Output Format

For each issue:
```
📍 file.py:42
⚠️ [Category] Brief description
   Explanation of the problem
   → Suggested fix
```
"""

    return {
        "name": "review",
        "description": "Review code changes",
        "template": template,
        "agent": "build",
    }


def _build_precommit_command(tool_config: dict[str, Any]) -> dict[str, Any]:
    """Build pre-commit check command."""
    pkg_manager = tool_config.get("package_manager", "uv")
    formatter = tool_config.get("formatter", "ruff")
    linter = tool_config.get("linter", "ruff")
    type_checker = tool_config.get("type_checker")

    if pkg_manager == "uv":
        fmt_cmd = f"uvx {formatter} format ." if formatter == "ruff" else f"{formatter} ."
        lint_cmd = f"uvx {linter} check --fix ." if linter == "ruff" else f"{linter} ."
        type_cmd = f"uvx {type_checker} ." if type_checker and type_checker != "none" else None
    else:
        fmt_cmd = f"{formatter} format ." if formatter == "ruff" else f"{formatter} ."
        lint_cmd = f"{linter} check --fix ." if linter == "ruff" else f"{linter} ."
        type_cmd = f"{type_checker} ." if type_checker and type_checker != "none" else None

    commands_list = [f"1. Format: `{fmt_cmd}`", f"2. Lint: `{lint_cmd}`"]
    if type_cmd:
        commands_list.append(f"3. Type check: `{type_cmd}`")

    commands_str = "\n".join(commands_list)

    template = f"""Run pre-commit checks before committing.

## Commands (in order)

{commands_str}

## Instructions

1. Run each check in order
2. Stop if any check fails
3. Fix issues before proceeding
4. Only after ALL checks pass, the code is ready to commit

## Important

- Format FIRST (may fix some lint issues)
- Lint SECOND (may have auto-fixes)
- Type check LAST (after code is clean)

If all checks pass, report: "✅ Ready to commit"
If any check fails, report what needs to be fixed.
"""

    return {
        "name": "precommit",
        "description": "Run pre-commit checks",
        "template": template,
        "agent": "build",
    }


def configure_opencode_extensions(
    primary_lang: str,
    tool_config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Configure OpenCode extensions (commands, agents).

    Args:
        primary_lang: Primary programming language
        tool_config: Tool configuration from language setup (formatter, linter, etc.)
    """
    if tool_config is None:
        tool_config = _get_default_tool_config(primary_lang)

    commands = [
        _build_test_command(tool_config),
        _build_lint_command(tool_config),
        _build_format_command(tool_config),
        _build_review_command(),
        _build_precommit_command(tool_config),
    ]

    typecheck_cmd = _build_typecheck_command(tool_config)
    if typecheck_cmd:
        commands.insert(3, typecheck_cmd)

    enable_commands = questionary.confirm(
        f"Enable default commands? (/{', /'.join(c['name'] for c in commands[:4])}...)",
        default=True,
        style=WIZARD_STYLE,
    ).ask()

    if enable_commands:
        console.print(f"  [green]✓[/green] Commands: [cyan]{len(commands)} enabled[/cyan]")
    else:
        commands = []
        console.print("  [green]✓[/green] Commands: [cyan]None[/cyan]")

    default_agents = [
        {
            "name": "code-reviewer",
            "description": "Reviews code for quality and best practices",
            "mode": "subagent",
            "model": "anthropic/claude-sonnet-4-20250514",
            "temperature": 0.1,
            "tools": {"write": False, "edit": False, "bash": False},
            "prompt": """You are a senior code reviewer. Review code for:

1. **Correctness**: Logic errors, edge cases, race conditions
2. **Security**: Injection attacks, auth issues, data exposure
3. **Performance**: Inefficient algorithms, memory issues
4. **Maintainability**: SOLID principles, clean code, DRY
5. **Testing**: Test coverage, edge case coverage

Be constructive. Explain WHY, not just WHAT. Suggest specific fixes.""",
        }
    ]

    enable_agents = questionary.confirm(
        "Enable code-reviewer agent?",
        default=True,
        style=WIZARD_STYLE,
    ).ask()

    if enable_agents:
        console.print("  [green]✓[/green] Agents: [cyan]code-reviewer enabled[/cyan]")
    else:
        default_agents = []
        console.print("  [green]✓[/green] Agents: [cyan]None[/cyan]")

    return {
        "commands": commands if enable_commands else [],
        "agents": default_agents if enable_agents else [],
        "skills": [],
        "formatters": {},
    }


def _get_default_tool_config(lang: str) -> dict[str, Any]:
    """Get default tool configuration for a language."""
    configs = {
        "python": {
            "package_manager": "uv",
            "formatter": "ruff",
            "linter": "ruff",
            "type_checker": "mypy",
            "test_framework": "pytest",
        },
        "javascript": {
            "package_manager": "pnpm",
            "formatter": "prettier",
            "linter": "eslint",
            "type_checker": "tsc",
            "test_framework": "vitest",
        },
        "go": {
            "formatter": "gofmt",
            "linter": "golangci-lint",
            "test_framework": "go",
        },
        "rust": {
            "formatter": "rustfmt",
            "linter": "clippy",
            "test_framework": "cargo",
        },
    }
    return configs.get(lang, configs["python"])
