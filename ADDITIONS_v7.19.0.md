# Additions v7.19.0
- `version.py` — single-source `VERSION`; wired into `reliability.py`, `navigation.py`, `app.py`; version-pin tests in 8 files rewritten to import it.
- `providers.py` — `_openai_client`/`_anthropic_client` lazy factories; `_ollama_request`, `_anthropic_request`, `_openai_request`/`_openai_messages` builders used by all three entry points; `_ollama_payload` kept as a compatible wrapper.
- `tests/test_v719_engineering_hardening.py` — 15 behavioural/hygiene tests.
- `tools/foldercontext.py` — moved from repo root (git rename).
- `requirements.txt` — upper bounds on every dependency.
- `.github/workflows/ci.yml` — new hard `pip-audit` job.
- `pyproject.toml` — version 7.19.0; ruff gate now includes F401.
- `help/36_ENGINEERING_NOTES.md`.
