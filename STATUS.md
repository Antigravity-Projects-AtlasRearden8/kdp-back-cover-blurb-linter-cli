# Status

## What Was Built
- `kdp_blurb_lint/html_lint.py`: KDP HTML tag safety linter (allowed tags, attribute warnings, unclosed/mismatched/unexpected closing tags, visible text extraction).
- `kdp_blurb_lint/blurb_lint.py`: Mobile fold length check (`--fold-limit`), KDP 4,000-character raw HTML check (`--max-chars`), and hook clarity heuristics (weak openers, long opening sentences, walls of text).
- `kdp_blurb_lint/llm.py`: Optional local Ollama / OpenAI-compatible rewrite helper (`--suggest`, `--llm-url`, `--model`) using stdlib `urllib.request` with no API keys.
- `kdp_blurb_lint/cli.py` & `kdp_blurb_lint/__main__.py`: CLI supporting file or stdin (`-`), `--json`, `--strict`, `--fold-limit`, `--max-chars`, and `--suggest`.
- `tests/test_blurb_lint.py`: 13 offline `pytest` unit and CLI tests.
- `idea.md`, `LICENSE` (MIT, Copyright (c) 2026 Asdale Dynamics, LLC), `pyproject.toml`, `README.md`.

## How to Run It
```bash
python3 -m kdp_blurb_lint blurb.html
echo "<p><b>Your hook here.</b></p>" | python3 -m kdp_blurb_lint -
pytest -v
```

## Verification Results
- `pytest -v`: 13 passed in 0.05s (offline, mocked local LLM HTTP call).

## Known Gaps
- `--suggest` was verified with a mocked `urllib.request.urlopen` response rather than a live local Ollama server.
- Mobile fold length is estimated using visible character count (default 180) rather than device-specific pixel rendering.
