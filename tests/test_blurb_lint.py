"""Tests for kdp_blurb_lint."""

import io
import json
from pathlib import Path
from unittest.mock import patch

from kdp_blurb_lint import Severity, lint_blurb
from kdp_blurb_lint.cli import main
from kdp_blurb_lint.llm import suggest_hook_rewrite


def test_clean_blurb_passes():
    blurb = (
        "<p><b>One nurse. One rogue AI. Zero margin for error.</b></p>"
        "<p>When Maya's hospital triage bot starts rewriting patient charts, "
        "she has 12 hours to pull the plug.</p>"
        "<ul><li>Fast-paced medical thriller</li><li>Grounded in real-world AI</li></ul>"
    )
    report = lint_blurb(blurb)
    assert report.passed is True
    assert report.error_count == 0
    assert report.warning_count == 0
    assert report.first_hook_length <= 180


def test_disallowed_html_tag_is_error():
    blurb = "<div class='box'><b>Hook!</b></div>"
    report = lint_blurb(blurb)
    codes = {i.code for i in report.issues}
    assert "HTML_DISALLOWED_TAG" in codes
    assert "HTML_TAG_ATTRIBUTES" in codes
    assert report.passed is False


def test_unclosed_and_mismatched_tags():
    blurb = "<b><i>Broken nesting</b></i>"
    report = lint_blurb(blurb)
    codes = {i.code for i in report.issues}
    assert "HTML_UNCLOSED_TAG" in codes
    assert "HTML_UNEXPECTED_CLOSING_TAG" in codes
    assert report.passed is False


def test_unexpected_closing_tag():
    blurb = "Just text.</p>"
    report = lint_blurb(blurb)
    assert any(i.code == "HTML_UNEXPECTED_CLOSING_TAG" for i in report.issues)
    assert report.passed is False


def test_max_chars_exceeded():
    blurb = "<b>Hi.</b>\n\n" + ("a" * 4005)
    report = lint_blurb(blurb, max_chars=4000)
    assert any(i.code == "KDP_MAX_CHARS_EXCEEDED" for i in report.issues)
    assert report.passed is False


def test_mobile_fold_and_weak_opener_warnings():
    blurb = (
        "In a world where every single citizen is tracked by an orbital satellite network "
        "and no one can speak freely without risking immediate exile to the outer colonies, "
        "one courier discovers a hidden frequency that could bring down the entire regime."
    )
    report = lint_blurb(blurb, fold_limit=180)
    codes = {i.code for i in report.issues}
    assert "MOBILE_FOLD_TOO_LONG" in codes
    assert "HOOK_WEAK_OPENER" in codes
    assert "HOOK_SENTENCE_TOO_LONG" in codes
    assert report.error_count == 0
    assert report.warning_count >= 3


def test_wall_of_text_warning():
    blurb = " ".join(["Word"] * 80) + "."
    report = lint_blurb(blurb)
    assert any(i.code == "BLURB_WALL_OF_TEXT" for i in report.issues)


def test_empty_blurb():
    report = lint_blurb("   <p>   </p>  ")
    assert any(i.code == "BLURB_EMPTY" for i in report.issues)
    assert report.passed is False


def test_cli_file_and_json_output(tmp_path: Path, capsys):
    blurb_file = tmp_path / "blurb.html"
    blurb_file.write_text("<p><b>Short hook.</b></p><p>Rest of blurb.</p>", encoding="utf-8")

    exit_code = main([str(blurb_file), "--json"])
    assert exit_code == 0
    captured = capsys.readouterr()
    data = json.loads(captured.out)
    assert data["passed"] is True
    assert data["error_count"] == 0


def test_cli_strict_fails_on_warning(tmp_path: Path):
    blurb_file = tmp_path / "blurb.txt"
    blurb_file.write_text("In a world where shadows rule.", encoding="utf-8")

    assert main([str(blurb_file)]) == 0
    assert main([str(blurb_file), "--strict"]) == 1


def test_cli_stdin(monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin", io.StringIO("<b>Clean hook.</b>"))
    exit_code = main(["-"])
    assert exit_code == 0
    out = capsys.readouterr().out
    assert "No issues found" in out


def test_cli_missing_file():
    assert main(["does_not_exist_12345.txt"]) == 2


def test_llm_suggest_mocked():
    fake_response = json.dumps(
        {"choices": [{"message": {"content": "<b>She has 12 hours to stop the AI.</b>"}}]}
    ).encode("utf-8")

    class _FakeResp:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return fake_response

    with patch("urllib.request.urlopen", return_value=_FakeResp()):
        result = suggest_hook_rewrite("Long boring blurb...")
        assert result == "<b>She has 12 hours to stop the AI.</b>"
