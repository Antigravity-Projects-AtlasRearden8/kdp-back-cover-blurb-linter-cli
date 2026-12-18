"""Core KDP blurb linting for mobile fold length, hook clarity, and HTML safety."""

import re
from .html_lint import lint_html
from .models import Issue, LintReport, Severity

WEAK_OPENERS = (
    "in a world where",
    "this book is about",
    "have you ever wondered",
    "welcome to",
    "in this book",
)


def _extract_first_paragraph(visible_text: str) -> str:
    """Return the first non-empty paragraph/line from visible text."""
    for block in re.split(r"\n\s*\n|\n", visible_text.strip()):
        cleaned = " ".join(block.split())
        if cleaned:
            return cleaned
    return ""


def _extract_first_sentence(text: str) -> str:
    """Return the first sentence from a paragraph."""
    match = re.match(r"(.+?[.!?])(?:\s|$)", text)
    if match:
        return match.group(1).strip()
    return text.strip()


def lint_blurb(
    raw_blurb: str,
    *,
    fold_limit: int = 180,
    max_chars: int = 4000,
) -> LintReport:
    """Lint a KDP back-cover blurb and return a structured LintReport."""
    issues, visible_text, has_block_breaks = lint_html(raw_blurb)

    raw_length = len(raw_blurb)
    normalized_visible = " ".join(visible_text.split())
    visible_length = len(normalized_visible)
    first_hook = _extract_first_paragraph(visible_text)
    first_hook_length = len(first_hook)

    if visible_length == 0:
        issues.append(
            Issue(
                code="BLURB_EMPTY",
                severity=Severity.ERROR,
                message="Blurb has no visible text.",
                hint="Add a compelling hook and book description.",
            )
        )
        return LintReport(
            raw_length=raw_length,
            visible_length=0,
            first_hook_length=0,
            fold_limit=fold_limit,
            max_chars=max_chars,
            issues=issues,
        )

    if raw_length > max_chars:
        issues.append(
            Issue(
                code="KDP_MAX_CHARS_EXCEEDED",
                severity=Severity.ERROR,
                message=f"Raw HTML length ({raw_length}) exceeds KDP's {max_chars}-character limit.",
                hint="Trim copy or remove unnecessary HTML tags.",
            )
        )

    if first_hook_length > fold_limit:
        issues.append(
            Issue(
                code="MOBILE_FOLD_TOO_LONG",
                severity=Severity.WARNING,
                message=(
                    f"Opening hook is {first_hook_length} visible characters, "
                    f"exceeding the {fold_limit}-character mobile fold."
                ),
                hint="Shorten your opening paragraph so the main stakes land before 'Read more'.",
            )
        )

    lower_hook = first_hook.lower()
    for opener in WEAK_OPENERS:
        if lower_hook.startswith(opener):
            issues.append(
                Issue(
                    code="HOOK_WEAK_OPENER",
                    severity=Severity.WARNING,
                    message=f"Opening hook starts with cliché/passive phrasing ('{opener}...').",
                    hint="Lead with a specific character, conflict, or high-stakes question.",
                )
            )
            break

    first_sentence = _extract_first_sentence(first_hook)
    word_count = len(first_sentence.split())
    if word_count > 30:
        issues.append(
            Issue(
                code="HOOK_SENTENCE_TOO_LONG",
                severity=Severity.WARNING,
                message=f"First sentence is {word_count} words long (recommended <= 30).",
                hint="Split the opener into punchier sentences for mobile skimmers.",
            )
        )

    if visible_length > 300 and not has_block_breaks and "\n" not in visible_text.strip():
        issues.append(
            Issue(
                code="BLURB_WALL_OF_TEXT",
                severity=Severity.WARNING,
                message="Long blurb has no paragraph or list breaks.",
                hint="Use <p>, <br>, or <ul><li> tags to break up text for mobile readers.",
            )
        )

    return LintReport(
        raw_length=raw_length,
        visible_length=visible_length,
        first_hook_length=first_hook_length,
        fold_limit=fold_limit,
        max_chars=max_chars,
        issues=issues,
    )
