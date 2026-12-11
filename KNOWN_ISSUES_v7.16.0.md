# Known Issues v7.16.0
- Cloud capability inference and catalogue context windows are heuristics (labelled source/confidence in the UI); a provider can rename models at any time. Ollama-reported capabilities/context are trusted instead when present.
- Exact offline token counts cover only models tiktoken knows (OpenAI/o-series). Claude/Gemini exact counting would need provider token-count APIs and is not yet wired; estimates remain clearly labelled.
- Auto-routing ranking weights (health 40 / latency 20 / headroom 20 / surplus 10 / evidence 10) are fixed heuristics, not learned; there is no per-workspace or per-task-type profile yet.
- Health history records Chat stream outcomes and explicit checks only; Model Compare/Lab traffic is not recorded as health evidence.
- WAL sidecar cleanup on restore is best-effort: if the app holds the database open on Windows, restart PeaBox and restore again (the page already prompts for a restart).
- Carried over: lexical candidate blocking can miss near-duplicates sharing little vocabulary; duplicate similarity is CPU-based; archived-duplicate restore UI and true asynchronous indexing remain planned.
- Pre-existing style debt (dense one-liner modules, wildcard imports in pages) is documented in AUDIT_v7.16.0.md; CI currently gates fatal ruff rules only.
