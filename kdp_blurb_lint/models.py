"""Data models for KDP blurb linting results."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Severity(str, Enum):
    """Severity level for a lint issue."""

    ERROR = "error"
    WARNING = "warning"


@dataclass
class Issue:
    """A single lint finding."""

    code: str
    severity: Severity
    message: str
    hint: str = ""

    def to_dict(self) -> dict[str, str]:
        return {
            "code": self.code,
            "severity": self.severity.value,
            "message": self.message,
            "hint": self.hint,
        }


@dataclass
class LintReport:
    """Aggregated lint report for a KDP blurb."""

    raw_length: int
    visible_length: int
    first_hook_length: int
    fold_limit: int
    max_chars: int
    issues: list[Issue] = field(default_factory=list)
    suggestion: str | None = None

    @property
    def error_count(self) -> int:
        return sum(1 for issue in self.issues if issue.severity == Severity.ERROR)

    @property
    def warning_count(self) -> int:
        return sum(1 for issue in self.issues if issue.severity == Severity.WARNING)

    @property
    def passed(self) -> bool:
        return self.error_count == 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "passed": self.passed,
            "raw_length": self.raw_length,
            "visible_length": self.visible_length,
            "first_hook_length": self.first_hook_length,
            "fold_limit": self.fold_limit,
            "max_chars": self.max_chars,
            "error_count": self.error_count,
            "warning_count": self.warning_count,
            "issues": [issue.to_dict() for issue in self.issues],
            "suggestion": self.suggestion,
        }
