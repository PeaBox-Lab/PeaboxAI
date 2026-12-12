# Improvements v7.19.0
- Cold `import providers`: ~14.2s → ~0.5s (subprocess-measured in tests); full test suite ~19s → ~9.5s.
- Ollama options building no longer risks KeyError on partial settings (non-streaming builder indexed temperature/top_p/top_k/repeat_penalty/num_ctx directly; now present-keys-only, matching the streaming path).
- Unknown Ollama reasoning values now map to `think=True` in all paths (streaming previously sent the raw lower-cased string).
- 40 unused imports removed (ruff F401 autofix); the gate now prevents regressions.
- Test suite no longer breaks every release: version assertions import `VERSION` (the eight literal-pin files were the tax on each bump since v7.9).
- Dependency risk (audit F-14) reduced: bounded requirements + pip-audit gate verified clean locally against the current resolve.
