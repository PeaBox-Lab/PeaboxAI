# Additions v7.16.0
- `provider_intelligence.py` — capability inference (token-boundary + catalogue + provider-reported), capability cache, health history/summary, explainable Auto-routing (`rank_candidates`/`recommend`), routing-decision audit log, live `check_provider_health`.
- `migrations/012_v716_provider_intelligence.sql` — `model_capabilities_v716`, `routing_decisions_v716`, health index.
- `pages/17_Provider_Intelligence.py` — Capabilities / Health history / Auto-routing / Tokenizer probe tabs; linked from Apps & Tools.
- `token_adapters.count_tokens_exact()` — Ollama `/api/tokenize` exact counting with injectable transport.
- Chat: recommended-provider default from Auto-routing; `record_health` on stream success/failure.
- Routing page: health checks now persist history and cache discovered capabilities. Reliability page: recorded health summaries per provider.
- `pyproject.toml`, `.github/workflows/ci.yml`, `.gitignore`.
- `tests/test_v716_provider_intelligence.py` (16 tests, DB-isolated via tmp_path).
- Documentation bundle for v7.16.0 including `AUDIT_v7.16.0.md` and a de-duplicated `ROADMAP.md`.
