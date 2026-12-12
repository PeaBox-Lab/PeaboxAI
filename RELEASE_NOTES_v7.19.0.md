# PeaBox AI v7.19.0 Release Notes
## Engineering Hardening
- **Lazy provider SDK imports**: `import providers` no longer imports the OpenAI/Anthropic SDKs (~14s → ~0.5s cold on Windows). Clients are created lazily via `_openai_client`/`_anthropic_client` only when a cloud provider is actually used.
- **Unified provider request builders**: one builder per provider family (`_ollama_request`, `_anthropic_request`, `_openai_request`) now serves `chat()`, `stream_chat()` and `stream_chat_events()`, ending the triplicated payload logic that caused the v7.16 audit bugs (F-02/F-03). The old `_ollama_payload` name remains as a wrapper. Per-entry-point semantics are preserved (e.g. chat() always sends `max_tokens`; streams keep provider defaults unless the user opted out).
- **Single-source VERSION**: new `version.py`; `reliability.VERSION`, `navigation.VERSION`, the app title/sidebar and `pyproject.toml` derive from it. Tests import `VERSION` instead of pinning literals in eight files — a release bump now touches one code file.
- **Behavioural tests**: `tests/test_v719_engineering_hardening.py` exercises builders and chat/stream paths with fake clients/transports, storage round-trips (conversations, config corruption, connection pragmas), a subprocess proof that SDKs are not loaded at import, and repo-hygiene gates (bounded requirements, F401 in the gate, pip-audit job present).
- **Dependency bounds + audit gate**: every requirement now carries an upper bound validated against the installed majors (streamlit 1.x, openai 3.x, anthropic 2.x, pandas 3.x, …). CI gains a hard `pip-audit` job (currently clean) alongside the existing test/ruff jobs.
- **Ruff gate expanded**: F401 (unused imports) is now gated; 40 unused imports were removed repo-wide. Full suite still green, and it now runs ~2× faster thanks to lazy imports.
- `foldercontext.py` moved to `tools/foldercontext.py` (it was a standalone utility sharing the app root).

## Upgrade
No database or settings changes (no migration this release). Fresh installs resolve the new bounded requirements; existing environments are unaffected. If you forked `providers.py`, note the new builder functions and lazy client helpers.
