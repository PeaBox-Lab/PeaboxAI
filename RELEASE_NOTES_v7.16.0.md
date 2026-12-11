# PeaBox AI v7.16.0 Release Notes
## Provider Intelligence
- Capability discovery with source/confidence: vision, thinking, tools, structured output, embeddings and context window per model (Ollama-reported capabilities trusted when available; otherwise a documented heuristic catalogue with token-boundary matching).
- Provider health history: the previously unused `provider_health` table is now written by Chat completions, Routing health checks and the new Provider Intelligence page, and summarised (success rate, latency, consecutive failures) in Routing and Reliability.
- Smarter Auto-routing: explainable candidate ranking from cached capabilities + recorded health, with hard capability/context requirements, rejection reasons, and audited routing decisions. The recommended provider can be applied to Chat in one click.
- Exact tokenizer adapters where available: offline tiktoken counts for OpenAI/o-series models and Ollama `/api/tokenize` support, with the counting method always reported honestly. Context automation now threads provider/model into counting.
- New page: Provider Intelligence (Apps & Tools → Models).

## Audit fixes shipped with this release
- Anthropic non-streaming `chat()` no longer drops the system prompt (shared `_anthropic_messages` helper across all Anthropic paths).
- OpenAI-compatible `chat()` always sends `max_tokens`; reasoning level `Max` maps to `high` instead of being silently dropped.
- SQLite connections now use WAL, a busy timeout and foreign-key enforcement; restore removes stale WAL sidecars.
- All tests read files as UTF-8 explicitly (7 tests failed on Windows cp1252 before this release).
- Added `pyproject.toml`, GitHub Actions CI (Ubuntu + Windows) and `.gitignore` — the changelog claimed CI since v7.7 but no workflow existed.

## Upgrade
Run the app once; migration `012_v716_provider_intelligence.sql` applies automatically. No settings or keys change. Optional: `pip install tiktoken` for exact OpenAI-family token counts.
