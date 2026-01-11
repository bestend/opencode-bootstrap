"""Custom exceptions for opencode-bootstrap."""

from __future__ import annotations


class BootstrapError(Exception):
    """Base exception for opencode-bootstrap."""

    def __init__(self, message: str, hint: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.hint = hint


class ProfileNotFoundError(BootstrapError):
    """Raised when a profile cannot be found."""

    def __init__(self, profile_name: str) -> None:
        super().__init__(
            f"Profile '{profile_name}' not found",
            hint="Run 'opencode-bootstrap list' to see available profiles",
        )
        self.profile_name = profile_name


class ProfileExistsError(BootstrapError):
    """Raised when trying to create a profile that already exists."""

    def __init__(self, profile_name: str) -> None:
        super().__init__(
            f"Profile '{profile_name}' already exists",
            hint="Use a different name or delete the existing profile first",
        )
        self.profile_name = profile_name


class PresetModificationError(BootstrapError):
    """Raised when trying to modify a preset profile."""

    def __init__(self, profile_name: str, action: str = "modify") -> None:
        super().__init__(
            f"Cannot {action} preset profile '{profile_name}'",
            hint="Clone the preset first with 'opencode-bootstrap clone'",
        )
        self.profile_name = profile_name


class BackupNotFoundError(BootstrapError):
    """Raised when a backup cannot be found."""

    def __init__(self, backup_name: str) -> None:
        super().__init__(
            f"Backup '{backup_name}' not found",
            hint="Run 'opencode-bootstrap backups' to see available backups",
        )
        self.backup_name = backup_name


class ConfigurationError(BootstrapError):
    """Raised when there's a configuration problem."""

    pass


class ValidationError(BootstrapError):
    """Raised when profile validation fails."""

    def __init__(self, message: str, errors: list[str] | None = None) -> None:
        hint = None
        if errors:
            hint = "Issues found:\n" + "\n".join(f"  - {e}" for e in errors)
        super().__init__(message, hint=hint)
        self.errors = errors or []
