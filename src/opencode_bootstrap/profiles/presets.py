PRESET_PROFILES = {
    "python-dev": {
        "name": "Python Developer",
        "description": "Python 개발자를 위한 기본 프로필 (uv + ruff + mypy + pytest)",
        "icon": "🐍",
    },
    "fullstack-js": {
        "name": "Full-stack JavaScript",
        "description": "Full-stack JavaScript/TypeScript 개발자 (pnpm + prettier + eslint + vitest)",
        "icon": "⚡",
    },
    "go-dev": {
        "name": "Go Developer",
        "description": "Go 개발자를 위한 프로필 (gofmt + golangci-lint + testing)",
        "icon": "🔷",
    },
    "rust-dev": {
        "name": "Rust Developer",
        "description": "Rust 개발자를 위한 프로필 (cargo + rustfmt + clippy)",
        "icon": "🦀",
    },
}


def get_preset_info(preset_name: str) -> dict[str, str]:
    return PRESET_PROFILES.get(preset_name, {})


def get_all_presets() -> dict[str, dict[str, str]]:
    return PRESET_PROFILES
