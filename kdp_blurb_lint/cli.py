"""Command-line interface for kdp-blurb-lint."""

import argparse
import json
import sys
from pathlib import Path

from .blurb_lint import lint_blurb
from .llm import DEFAULT_LLM_URL, DEFAULT_MODEL, suggest_hook_rewrite
from .models import LintReport


def _format_human(report: LintReport) -> str:
    lines = [
        "KDP Blurb Lint Report",
        f"  Raw HTML length : {report.raw_length} / {report.max_chars}",
        f"  Visible length  : {report.visible_length}",
        f"  Opening hook    : {report.first_hook_length} / {report.fold_limit} (mobile fold)",
        f"  Errors: {report.error_count} | Warnings: {report.warning_count}",
    ]
    if report.issues:
        lines.append("")
        for issue in report.issues:
            tag = "ERROR" if issue.severity.value == "error" else "WARN "
            lines.append(f"[{tag}] {issue.code}: {issue.message}")
            if issue.hint:
                lines.append(f"        Hint: {issue.hint}")
    else:
        lines.append("\nNo issues found. Your KDP blurb looks clean!")

    if report.suggestion:
        lines.append("\nSuggested Opening Hook (Local LLM):")
        lines.append(report.suggestion)

    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="kdp-blurb-lint",
        description="Lint Amazon KDP back-cover blurbs for mobile fold, hook clarity, and HTML safety.",
    )
    parser.add_argument(
        "input",
        help="Path to a blurb file (.txt or .html), or '-' to read from stdin.",
    )
    parser.add_argument(
        "--fold-limit",
        type=int,
        default=180,
        help="Max visible characters for the opening hook before mobile 'Read more' (default: 180).",
    )
    parser.add_argument(
        "--max-chars",
        type=int,
        default=4000,
        help="Max raw HTML characters allowed by KDP (default: 4000).",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with code 1 if any warnings are found (not just errors).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Output report as JSON.",
    )
    parser.add_argument(
        "--suggest",
        action="store_true",
        help="Request a punchier opening hook from a local Ollama/OpenAI-compatible endpoint.",
    )
    parser.add_argument(
        "--llm-url",
        default=DEFAULT_LLM_URL,
        help=f"Local OpenAI-compatible/Ollama URL (default: {DEFAULT_LLM_URL}).",
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help=f"Local model name for --suggest (default: {DEFAULT_MODEL}).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.input == "-":
        raw_blurb = sys.stdin.read()
    else:
        path = Path(args.input)
        if not path.is_file():
            print(f"Error: file not found: {args.input}", file=sys.stderr)
            return 2
        raw_blurb = path.read_text(encoding="utf-8")

    report = lint_blurb(
        raw_blurb,
        fold_limit=args.fold_limit,
        max_chars=args.max_chars,
    )

    if args.suggest:
        try:
            report.suggestion = suggest_hook_rewrite(
                raw_blurb,
                fold_limit=args.fold_limit,
                llm_url=args.llm_url,
                model=args.model,
            )
        except RuntimeError as exc:
            print(f"Warning: {exc}", file=sys.stderr)

    if args.as_json:
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print(_format_human(report))

    if report.error_count > 0:
        return 1
    if args.strict and report.warning_count > 0:
        return 1
    return 0
