# Improvements v7.16.0
- `providers.infer_cloud_capabilities` delegates to the canonical token-boundary inference (fixes false positives such as vision for `novl-2`).
- One shared Anthropic message conversion and one OpenAI reasoning-effort mapping used by `chat()`, `stream_chat()` and `stream_chat_events()` — the three paths can no longer drift apart silently.
- `context_automation.context_strategy()` accepts provider/model and reports the real counting provenance (`tiktoken:<encoding>` vs `character-estimate`).
- `storage.connect()` sets WAL + `busy_timeout=5000` + `foreign_keys=ON` (best-effort per pragma) and a 30s connection timeout.
- Backup restore deletes stale `-wal`/`-shm` sidecars so they cannot replay onto a restored database.
- Test suite is now green on Windows (explicit UTF-8 reads) and runs in CI on Ubuntu and Windows.
