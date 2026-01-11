# OpenCode Bootstrap

> Think of it as **powerlevel10k for OpenCode** - a beautiful, interactive setup wizard that makes configuring your AI coding assistant effortless.

Interactive CLI tool for configuring [OpenCode](https://github.com/opencode-ai/opencode), an AI coding assistant. Provides pre-configured profiles for different languages and frameworks, with easy profile management and automatic backups.

## Why This Exists

Configuring OpenCode from scratch requires:
- Understanding OpenCode's configuration schema
- Writing YAML profiles with language-specific settings
- Managing git commit conventions, formatters, linters
- Creating custom commands and agents
- Maintaining consistency across projects

**opencode-bootstrap** handles all of this for you with a single command.

## Features

- 🎨 **Interactive Setup Wizard** - Beautiful questionary-based interface
- 📦 **Pre-configured Profiles** - Python, JavaScript, Go, Rust out of the box
- 🔧 **Profile Management** - List, switch, clone, delete profiles easily
- 💾 **Automatic Backups** - Never lose your configuration
- 🌐 **Multilingual Support** - Korean, English, and more
- ⚙️ **Fully Customizable** - Commit conventions, formatters, linters, pre-commit checks
- 🎯 **Custom Commands & Agents** - Extend OpenCode's capabilities

## Installation

### From PyPI (Coming Soon)

```bash
pip install opencode-bootstrap
# or with uv (recommended)
uv pip install opencode-bootstrap
```

### From Source

```bash
git clone https://github.com/yourusername/opencode-bootstrap.git
cd opencode-bootstrap
uv sync  # or: pip install -e .
```

## Quick Start

### 1. Run the Interactive Wizard

```bash
opencode-bootstrap
```

The wizard will guide you through:
1. Selecting a profile preset (Python, JavaScript, Go, Rust)
2. Choosing language preference (Korean/English)
3. Configuring git commit conventions
4. Setting up formatters, linters, type checkers
5. Generating OpenCode configuration files

### 2. Your Configuration is Ready!

The wizard generates:
```
~/.config/opencode/
├── AGENTS.md              # Global instructions for OpenCode
├── opencode.json          # OpenCode core configuration
├── command/               # Custom slash commands
│   ├── lint.md
│   ├── format.md
│   ├── test.md
│   └── ...
└── agent/                 # Custom agents
    ├── code-reviewer.md
    ├── security-auditor.md
    └── ...
```

### 3. Start Using OpenCode

```bash
# Your OpenCode is now configured!
# Use custom commands like:
opencode /lint
opencode /format
opencode /test
```

## Usage

### Commands Overview

```bash
opencode-bootstrap              # Run interactive wizard (default)
opencode-bootstrap list         # List available profiles
opencode-bootstrap use <name>   # Switch to a different profile
opencode-bootstrap info <name>  # Show profile details
opencode-bootstrap clone <src> <dst>  # Clone a profile
opencode-bootstrap remove <name>      # Delete a profile
opencode-bootstrap backup             # Create manual backup
opencode-bootstrap backups            # List all backups
opencode-bootstrap restore <backup>   # Restore from backup
```

### Profile Management

#### List Available Profiles

```bash
$ opencode-bootstrap list

Available profiles:

Preset Profiles:
  python-dev      - Python development with uv + ruff + mypy
  fullstack-js    - Full-stack JavaScript/TypeScript with pnpm
  go-dev          - Go development with standard tools
  rust-dev        - Rust development with cargo

Custom Profiles:
  my-custom       - My custom configuration
```

#### Switch Profiles

```bash
$ opencode-bootstrap use python-dev
✓ Profile switched to: python-dev
✓ OpenCode configuration updated
```

#### Clone and Customize

```bash
# Clone a preset to create your own
$ opencode-bootstrap clone python-dev my-python

# Edit the profile
$ code ~/.config/opencode-bootstrap/profiles/my-python.yaml

# Use your custom profile
$ opencode-bootstrap use my-python
```

#### View Profile Details

```bash
$ opencode-bootstrap info python-dev

Profile: python-dev
Description: Python development with uv + ruff + mypy
Type: Preset
Version: 1.0

Settings:
  Language: Korean
  Python Version: 3.12
  Package Manager: uv
  Formatter: ruff
  Linter: ruff
  Type Checker: mypy

Commands: 5
  • lint - Run linter and show issues
  • format - Format code using ruff
  • test - Run tests with coverage
  ...
```

### Backup & Restore

#### Automatic Backups

Backups are created automatically before:
- Switching profiles
- Running the wizard
- Any configuration changes

#### Manual Backup

```bash
$ opencode-bootstrap backup
✓ Backup created: /Users/you/.config/opencode-bootstrap/backups/20260111_213824

Backed up files:
  📄 opencode.json
  📄 AGENTS.md
  📄 command/lint.md
  ...
```

#### List Backups

```bash
$ opencode-bootstrap backups

Available backups: (/Users/you/.config/opencode-bootstrap/backups)

  20260111_213824  (2026-01-11 21:38:24)
  20260110_154523  (2026-01-10 15:45:23)

Restore a backup with: opencode-bootstrap restore <backup-name>
```

#### Restore from Backup

```bash
# Interactive (asks for confirmation)
$ opencode-bootstrap restore 20260111_213824

# Skip confirmation
$ opencode-bootstrap restore --yes 20260111_213824
```

## Profile System

### Built-in Presets

#### `python-dev` (Python 3.10+)
- **Package Manager**: uv
- **Formatter**: ruff
- **Linter**: ruff
- **Type Checker**: mypy
- **Test Framework**: pytest
- **Pre-commit Checks**: Format → Lint → Type check

#### `fullstack-js` (JavaScript/TypeScript)
- **Package Manager**: pnpm
- **Formatter**: prettier
- **Linter**: eslint
- **Type Checker**: TypeScript
- **Test Framework**: vitest
- **Pre-commit Checks**: Format → Lint → Test

#### `go-dev` (Go)
- **Formatter**: gofmt
- **Linter**: golangci-lint
- **Test Framework**: go test
- **Pre-commit Checks**: Format → Lint → Test

#### `rust-dev` (Rust)
- **Formatter**: rustfmt
- **Linter**: clippy
- **Test Framework**: cargo test
- **Pre-commit Checks**: Format → Clippy → Test

### Custom Profiles

Profiles are YAML files stored in `~/.config/opencode-bootstrap/profiles/`.

#### Profile Structure

```yaml
name: my-profile
description: "My custom OpenCode configuration"
preset: false
version: "1.0"

settings:
  language: Korean  # or English
  
  git:
    commit_convention: conventional  # conventional, semantic, custom
    commit_language: auto            # auto, korean, english
    commit_language_rules:
      - "github.com repos: English"
      - "oss.navercorp.com repos: Korean"
  
  python:  # Language-specific settings
    version: "3.12"
    package_manager: uv
    formatter: {command: "uvx ruff format ."}
    linter: {command: "uvx ruff check --fix ."}
    type_checker: {command: "uvx mypy ."}
    pre_commit_checks:
      - "uvx ruff format ."
      - "uvx ruff check --fix ."
      - "uvx mypy ."
  
  opencode:
    commands:  # Custom slash commands
      - name: lint
        description: "Run linter and show issues"
        template: "command/lint.md"
        agent: build
      
      - name: format
        description: "Format code using project formatter"
        template: "command/format.md"
        agent: build
    
    agents:  # Custom agents
      - name: code-reviewer
        description: "Reviews code for quality"
        mode: agent
        model: gpt-4
        temperature: 0.7
        tools: [read, edit, bash]
        prompt: "You are an expert code reviewer..."
    
    formatters:  # File formatters
      ruff:
        command: "uvx ruff format {file_path}"
        extensions: [".py"]
```

#### Creating Custom Profiles

**Method 1: Clone and Modify**

```bash
# Start from a preset
opencode-bootstrap clone python-dev my-project

# Edit the YAML
code ~/.config/opencode-bootstrap/profiles/my-project.yaml

# Use it
opencode-bootstrap use my-project
```

**Method 2: Create from Scratch**

```bash
# Create a new YAML file
cat > ~/.config/opencode-bootstrap/profiles/my-profile.yaml << EOF
name: my-profile
description: "My custom configuration"
preset: false
version: "1.0"
settings:
  # ... your settings
EOF

# Use it
opencode-bootstrap use my-profile
```

## Architecture

### How It Works

1. **Profile Selection** - User selects/creates a profile
2. **Template Rendering** - Jinja2 templates filled with profile data
3. **File Generation** - Creates AGENTS.md, opencode.json, commands, agents
4. **Backup** - Automatically backs up previous configuration
5. **Deployment** - Writes to `~/.config/opencode/`

### Directory Structure

```
~/.config/
├── opencode/                      # OpenCode reads from here
│   ├── AGENTS.md                 # Generated global instructions
│   ├── opencode.json             # Generated OpenCode config
│   ├── command/*.md              # Generated commands
│   └── agent/*.md                # Generated agents
│
└── opencode-bootstrap/           # Bootstrap's own config
    ├── config.yaml               # Bootstrap settings
    ├── profiles/                 # User's custom profiles
    │   └── my-profile.yaml
    └── backups/                  # Timestamped backups
        └── 20260111_213824/
            ├── AGENTS.md
            ├── opencode.json
            ├── command/
            └── agent/
```

### Code Structure

```
src/opencode_bootstrap/
├── cli.py                 # Typer-based CLI
├── wizard.py              # Interactive questionary wizard
├── config.py              # Configuration management
├── profiles/
│   └── manager.py         # Profile CRUD operations
├── generators/
│   ├── agents.py          # AGENTS.md generator
│   ├── config.py          # opencode.json generator
│   ├── commands.py        # Command markdown generators
│   └── agents_md.py       # Agent markdown generators
├── questions/             # Wizard question modules
│   ├── language.py
│   ├── git.py
│   └── python.py
├── data/
│   ├── presets/           # Built-in profile presets
│   │   ├── python-dev.yaml
│   │   ├── fullstack-js.yaml
│   │   ├── go-dev.yaml
│   │   └── rust-dev.yaml
│   └── templates/         # Jinja2 templates
│       ├── AGENTS.md.j2
│       ├── opencode.json.j2
│       └── ...
└── utils.py               # Helper functions
```

## Examples

### Scenario 1: Python Project Setup

```bash
# Start wizard
$ opencode-bootstrap

? Select a profile preset: python-dev
? Language preference: Korean
? Python version: 3.12
? Package manager: uv (Recommended)
? Formatter: ruff
? Linter: ruff
? Type checker: mypy
? Enable pre-commit checks? Yes

✓ Configuration generated successfully!
✓ Profile saved as: python-dev
```

Now your OpenCode has:
- Korean language instructions
- uv for package management
- ruff for formatting and linting
- mypy for type checking
- Pre-commit hooks configured
- Custom `/lint`, `/format`, `/test` commands

### Scenario 2: Multi-Language Team

```bash
# Team lead sets up profiles
$ opencode-bootstrap clone python-dev team-python
$ opencode-bootstrap clone fullstack-js team-frontend

# Backend dev
$ opencode-bootstrap use team-python

# Frontend dev
$ opencode-bootstrap use team-frontend

# Share profiles via git
$ cp ~/.config/opencode-bootstrap/profiles/team-* ./configs/
$ git add configs/ && git commit -m "Add team OpenCode profiles"
```

### Scenario 3: Experiment Safely

```bash
# Try a new configuration
$ opencode-bootstrap use experimental-profile

# Broke something? Restore instantly
$ opencode-bootstrap backups
$ opencode-bootstrap restore 20260111_213824

# Or switch back
$ opencode-bootstrap use python-dev
```

## Troubleshooting

### Configuration Not Applied

**Problem**: Changes don't appear in OpenCode

**Solution**: OpenCode reads from `~/.config/opencode/`. Verify files exist:
```bash
ls ~/.config/opencode/
# Should show: AGENTS.md, opencode.json, command/, agent/
```

### Profiles Not Found

**Problem**: Custom profiles not showing in `list`

**Solution**: Check profile location and format:
```bash
ls ~/.config/opencode-bootstrap/profiles/
cat ~/.config/opencode-bootstrap/profiles/my-profile.yaml
# Verify YAML syntax is correct
```

### Backup Restore Failed

**Problem**: Restore command fails

**Solution**: Check backup exists and permissions:
```bash
opencode-bootstrap backups
ls -la ~/.config/opencode-bootstrap/backups/
# Ensure backup directory is readable
```

### Wizard Errors

**Problem**: Wizard crashes or hangs

**Solution**: Run with debug output:
```bash
uv run opencode-bootstrap
# Check for error messages
# Verify terminal supports interactive prompts
```

### Import Errors in IDE

**Problem**: IDE shows import errors for typer, questionary, etc.

**Solution**: These are false positives. Install in dev environment:
```bash
uv sync
# Or activate virtualenv
source .venv/bin/activate
```

## Contributing

Contributions welcome! Areas to improve:

- [ ] Add more language presets (Ruby, PHP, Java, C++, etc.)
- [ ] Web UI for profile editing
- [ ] Profile import/export functionality
- [ ] Template validation
- [ ] Test coverage
- [ ] More question modules for wizard customization
- [ ] Integration tests

### Development Setup

```bash
git clone https://github.com/yourusername/opencode-bootstrap.git
cd opencode-bootstrap

# Install with uv (recommended)
uv sync

# Or with pip
pip install -e .

# Run tests (coming soon)
uv run pytest

# Format and lint
uvx ruff format .
uvx ruff check --fix .
uvx mypy .
```

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Credits

Created by [Your Name](https://github.com/yourusername)

Inspired by [powerlevel10k](https://github.com/romkatv/powerlevel10k) - the best terminal configuration tool.

---

**Made with ❤️ for the OpenCode community**
