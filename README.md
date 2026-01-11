# OpenCode Bootstrap

> **powerlevel10k for OpenCode** - A beautiful, interactive setup wizard that makes configuring your AI coding assistant effortless.

Interactive CLI tool for configuring [OpenCode](https://github.com/opencode-ai/opencode). Provides pre-configured profiles, automatic skill installation, and easy profile management with automatic backups.

## Features

- **Interactive Setup Wizard** - Step-by-step configuration with powerlevel10k-style interface
- **Pre-configured Profiles** - Python, JavaScript, Go, Rust out of the box
- **Claude Skills** - Install curated skills from [awesome-claude-skills](https://github.com/anthropics/awesome-claude-skills)
- **Smart Commands** - Auto-generated `/test`, `/lint`, `/format`, `/typecheck`, `/review`, `/precommit` based on your tools
- **Profile Management** - List, switch, clone, delete profiles
- **Automatic Backups** - Never lose your configuration
- **Marketplace** - Install profiles from GitHub, Gist, or URLs

## Installation

```bash
# From source (recommended for now)
git clone https://github.com/code-yeongyu/opencode-bootstrap.git
cd opencode-bootstrap
uv sync

# Run
uv run opencode-bootstrap
```

## Quick Start

```bash
opencode-bootstrap
```

The wizard guides you through:
1. Choosing Quick Start (preset) or Custom Setup
2. Selecting your programming language
3. Configuring tools (formatter, linter, type checker)
4. Setting up git commit conventions
5. Installing Claude Skills
6. Generating OpenCode configuration

### Generated Files

```
~/.config/opencode/
├── AGENTS.md              # Global instructions
├── opencode.json          # Core config (preserved on updates)
├── command/               # Slash commands
│   ├── test.md           # /test - run tests with coverage
│   ├── lint.md           # /lint - run linter
│   ├── format.md         # /format - format code
│   ├── typecheck.md      # /typecheck - run type checker
│   ├── review.md         # /review - code review
│   └── precommit.md      # /precommit - all checks before commit
├── agent/                 # Custom agents
│   └── code-reviewer.md
└── skill/                 # Claude Skills
    ├── webapp-testing/
    ├── mcp-builder/
    └── ...
```

## Commands

```bash
# Wizard
opencode-bootstrap              # Interactive wizard

# Profile Management
opencode-bootstrap list         # List profiles
opencode-bootstrap use <name>   # Switch profile
opencode-bootstrap info <name>  # Show profile details
opencode-bootstrap clone <src> <dst>  # Clone profile
opencode-bootstrap remove <name>      # Delete profile

# Backup & Restore
opencode-bootstrap backup             # Create backup
opencode-bootstrap backups            # List backups
opencode-bootstrap restore <backup>   # Restore from backup

# Marketplace
opencode-bootstrap install github:user/repo   # Install from GitHub
opencode-bootstrap install gist:abc123        # Install from Gist
opencode-bootstrap installed                  # List installed
opencode-bootstrap uninstall <name>           # Uninstall

# Project-local Config
opencode-bootstrap init         # Initialize .opencode/ in current dir
```

## Built-in Presets

| Preset | Package Manager | Formatter | Linter | Type Checker | Test |
|--------|-----------------|-----------|--------|--------------|------|
| `python-dev` | uv | ruff | ruff | mypy | pytest |
| `fullstack-js` | pnpm | prettier | eslint | tsc | vitest |
| `go-dev` | go mod | gofmt | golangci-lint | - | go test |
| `rust-dev` | cargo | rustfmt | clippy | - | cargo test |

## Claude Skills

The wizard can install curated Claude Skills:

**Essential (installed by default):**
- `webapp-testing` - Playwright-based web testing
- `mcp-builder` - Build MCP servers
- `skill-creator` - Create Claude Skills
- `changelog-generator` - Auto-generate changelogs

**Development:**
- `test-driven-development` - TDD workflow
- `systematic-debugging` - Root cause analysis
- `software-architecture` - Clean Architecture, SOLID

**Documentation:**
- `docx`, `pdf`, `pptx`, `xlsx` - Document manipulation

Browse all: [awesome-claude-skills](https://github.com/anthropics/awesome-claude-skills)

## Smart Commands

Commands are generated based on your tool selection:

### `/test`
```markdown
Run the test suite with coverage.

**Command**: `uv run pytest --cov=. --cov-report=term-missing`

## Instructions
1. Run tests with coverage enabled
2. If tests fail: analyze, identify root cause, suggest fix
3. If tests pass: report coverage summary
```

### `/lint`
```markdown
Run linter and fix issues.

**Commands**:
- Check: `uvx ruff check .`
- Auto-fix: `uvx ruff check --fix .`
```

### `/precommit`
```markdown
Run pre-commit checks before committing.

## Commands (in order)
1. Format: `uvx ruff format .`
2. Lint: `uvx ruff check --fix .`
3. Type check: `uvx mypy .`
```

## Configuration Preservation

When you run the wizard again, your existing `opencode.json` settings are preserved:
- Theme, plugins, providers
- Permission settings
- Custom configurations

Only formatter/permission settings from the profile are merged in.

## Project Structure

```
src/opencode_bootstrap/
├── cli.py                 # Typer CLI
├── config.py              # Configuration paths
├── wizard/                # Interactive wizard
│   ├── __init__.py       # Main wizard flow
│   ├── apply.py          # Apply configuration
│   ├── summary.py        # Summary display
│   └── steps/            # Individual wizard steps
│       ├── language.py   # Python/JS/Go/Rust config
│       ├── git.py        # Git settings
│       ├── opencode.py   # Commands & agents
│       ├── skills.py     # Skill selection
│       └── ...
├── skills/                # Skill management
│   ├── catalog.py        # Curated skill list
│   └── installer.py      # Download & install
├── registry/              # Marketplace
│   ├── client.py         # Install/search
│   └── github.py         # GitHub API
├── generators/            # File generation
│   ├── agents_md.py      # AGENTS.md
│   ├── config_json.py    # opencode.json (with merge)
│   ├── commands.py       # Command files
│   └── agents.py         # Agent files
├── profiles/              # Profile management
│   ├── manager.py        # CRUD operations
│   └── presets.py        # Built-in presets
└── questions/             # Reusable question UI
    ├── base.py           # Shared styles
    └── skills.py         # Skill selection UI
```

## Development

```bash
# Setup
git clone https://github.com/code-yeongyu/opencode-bootstrap.git
cd opencode-bootstrap
uv sync

# Test
uv run pytest

# Lint & Format
uvx ruff format .
uvx ruff check --fix .
uvx basedpyright .
```

## License

MIT
