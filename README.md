# kdp-blurb-lint

A fast, offline-first Python CLI for indie authors that lints Amazon KDP back-cover blurbs for **mobile fold length**, **hook clarity**, and **HTML tag safety**—with optional local Ollama / OpenAI-compatible rewrite suggestions (zero API keys required).

Built by **Asdale Dynamics, LLC**.

## Features

- **HTML Tag Safety**: Validates against KDP's supported tag subset (`<b>`, `<i>`, `<u>`, `<em>`, `<strong>`, `<p>`, `<br>`, `<ul>`, `<ol>`, `<li>`, `<h4>`-`<h6>`), flags inline attributes, catches unclosed or mismatched tags, and enforces the 4,000-character KDP limit.
- **Mobile Fold Check**: Measures visible text in your opening hook (default limit: 180 characters) so your main stakes land before Amazon's "Read more" fold.
- **Hook Clarity Heuristics**: Flags cliché openers (e.g., *"In a world where..."*), overly long opening sentences (>30 words), and unformatted walls of text.
- **Optional Local AI Rewrite (`--suggest`)**: Connects to a local Ollama or OpenAI-compatible server (`http://localhost:11434/v1/chat/completions`) to suggest a punchier opening hook—no API keys or cloud accounts needed.

## Usage

Run directly with Python (no external dependencies required):

```bash
# Lint a blurb file
python3 -m kdp_blurb_lint blurb.html

# Lint from stdin
echo "<p><b>One nurse. One rogue AI.</b></p>" | python3 -m kdp_blurb_lint -

# Output JSON for scripts or CI
python3 -m kdp_blurb_lint blurb.html --json

# Fail on warnings as well as errors, with a custom mobile fold limit
python3 -m kdp_blurb_lint blurb.html --fold-limit 160 --strict

# Optional: get a hook rewrite from a local Ollama server
python3 -m kdp_blurb_lint blurb.html --suggest --model llama3.2
```

Or install locally as a CLI command:

```bash
pip install -e .
kdp-blurb-lint blurb.html
```

## Running Tests

```bash
pytest -v
```

## License

MIT License — Copyright (c) 2026 Asdale Dynamics, LLC. See [LICENSE](LICENSE).
