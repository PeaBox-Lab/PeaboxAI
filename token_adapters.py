"""Token counting adapters (v7.16.0).

Exact counts are used only where a real tokenizer is available offline:
tiktoken for the OpenAI/o-series families it knows. Everything else falls
back to the character estimate, and the method is always reported honestly
so the UI never presents an estimate as exact. Provider-side exact APIs
(e.g. Ollama /api/tokenize) are available via count_tokens_exact().
"""
from __future__ import annotations

from context_v79 import estimate_tokens


def _tiktoken_count(text, model):
    """Return (count, encoding_name) or (None, reason) when unavailable."""
    if not model:
        return None, "no-model"
    try:
        import tiktoken
    except ImportError:
        return None, "tiktoken-not-installed"
    try:
        encoding = tiktoken.encoding_for_model(model)
    except (KeyError, ValueError):
        return None, "no-tiktoken-encoding-for-model"
    return len(encoding.encode(text or "")), encoding.name


def token_count(text, provider="", model=""):
    """Stable adapter boundary.

    Returns {'tokens', 'method', 'provider', 'model'} where method is
    'tiktoken:<encoding>' for an exact offline count or
    'character-estimate' for the legacy len//4 approximation.
    """
    text = text or ""
    count, info = _tiktoken_count(text, model)
    if count is not None:
        return {"tokens": int(count), "method": f"tiktoken:{info}",
                "provider": provider or "unknown", "model": model or "unknown"}
    return {"tokens": int(estimate_tokens(text)), "method": "character-estimate",
            "provider": provider or "unknown", "model": model or "unknown"}


def count_tokens_exact(provider, model, text, settings=None, api_key="", _post=None):
    """Exact count via a provider tokenizer API where one exists.

    Currently supports Direct Ollama (/api/tokenize). ``_post`` is injectable
    for tests: callable(url, payload, api_key) -> response dict.
    Returns None when the provider has no exact-count path here, so callers
    can fall back to token_count() without hiding the difference.
    """
    settings = settings or {}
    if provider != "Direct Ollama":
        return None
    base_url = (settings.get("base_url") or "http://localhost:11434").rstrip("/")
    payload = {"model": model, "prompt": text or ""}
    if _post is None:
        def _post(url, payload, api_key):
            import requests

            headers = {"Content-Type": "application/json"}
            if api_key:
                headers["Authorization"] = f"Bearer {api_key}"
            response = requests.post(url, json=payload, headers=headers, timeout=60)
            response.raise_for_status()
            return response.json()

    data = _post(base_url + "/api/tokenize", payload, api_key)
    tokens = data.get("tokens") if isinstance(data, dict) else None
    if isinstance(tokens, list):
        return {"tokens": len(tokens), "method": "ollama-tokenize",
                "provider": provider, "model": model}
    return None


def attachment_diagnostics(items, max_chars=120000):
    out = []
    for item in items or []:
        content = item.get("content") or ""
        included = bool(item.get("included"))
        chars = len(content)
        used = min(chars, max_chars) if included else 0
        out.append({"name": item.get("name", ""), "included": included, "characters": chars,
                    "characters_used": used, "truncated": included and chars > max_chars,
                    "omitted_characters": max(chars - max_chars, 0) if included else 0})
    return out


def preview_health(projected, available, attachments):
    ratio = projected / max(available, 1)
    truncated = sum(1 for x in attachments if x.get("truncated"))
    return {"status": "safe" if ratio < .70 else ("warning" if ratio < .90 else "critical"),
            "utilisation": ratio, "truncated_attachments": truncated}
