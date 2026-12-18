"""KDP Back-Cover Blurb Linter."""

from .models import Issue, LintReport, Severity
from .blurb_lint import lint_blurb

__all__ = ["Issue", "LintReport", "Severity", "lint_blurb"]
__version__ = "0.1.0"
