"""Optional local Ollama / OpenAI-compatible rewrite suggestions (no API keys)."""

import json
import urllib.error
import urllib.request

DEFAULT_LLM_URL = "http://localhost:11434/v1/chat/completions"
DEFAULT_MODEL = "llama3.2"


def suggest_hook_rewrite(
    raw_blurb: str,
    *,
    fold_limit: int = 180,
    llm_url: str = DEFAULT_LLM_URL,
    model: str = DEFAULT_MODEL,
    timeout: int = 30,
) -> str:
    """Request a punchier KDP hook rewrite from a local OpenAI-compatible/Ollama endpoint."""
    prompt = (
        f"Rewrite the opening hook of this Amazon KDP book blurb so it is under {fold_limit} "
        "visible characters, leads with clear stakes, and uses only KDP-safe HTML tags "
        "(<b>, <i>, <p>, <br>). Return only the rewritten opening hook.\n\n"
        f"Blurb:\n{raw_blurb}"
    )
    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "You are an expert indie-publishing copyeditor for Amazon KDP.",
            },
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.7,
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        llm_url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise RuntimeError(
            f"Could not reach local LLM at {llm_url}: {exc.reason}. "
            "Start Ollama or pass --llm-url to an OpenAI-compatible local server."
        ) from exc

    choices = body.get("choices")
    if isinstance(choices, list) and choices:
        message = choices[0].get("message", {})
        content = message.get("content")
        if isinstance(content, str) and content.strip():
            return content.strip()

    # Fallback for native Ollama /api/generate shape if user points --llm-url there.
    response_text = body.get("response")
    if isinstance(response_text, str) and response_text.strip():
        return response_text.strip()

    raise RuntimeError(f"Unexpected response format from local LLM at {llm_url}.")
