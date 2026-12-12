# RELEASE_CHECKLIST_v7.18.0
- [x] Migration 014 applies cleanly (fresh DB reaches schema 14; 011→014 chain unit-tested).
- [x] Full test suite green on Windows: 117 passed, including new `tests/test_v718_knowledge_scaling.py` (14 tests: FTS-first skip-keyword proof, lazy keyword fallback, explicit-docs back-compat, background/sync/failed/stale jobs, catalog refresh, archive restore + metadata, embedding pairs/clusters/vectors, wiring).
- [x] Ruff fatal-rules gate passes (`ruff check .`: all checks passed).
- [x] Isolated-profile smoke: fresh migrate → schema 14; background `fts-rebuild` job completed in a thread and FTS-first retrieval returned the hit with `docs=None`; Knowledge page compiles; `app.py` renders via Streamlit AppTest with zero exceptions.
- [x] API keys never persisted in job rows (asserted in tests).
- [x] Version strings bumped (reliability.VERSION, navigation.VERSION, app.py title/sidebar, pyproject) and test pins updated.
- [x] Documentation bundle present: RELEASE_NOTES / ADDITIONS / IMPROVEMENTS / KNOWN_ISSUES / UPGRADE_GUIDE / RELEASE_CHECKLIST for v7.18.0; README, CHANGELOG, FEATURES, VERSION_HISTORY, DOCUMENTATION_INDEX and ROADMAP (v7.18 marked shipped) updated; `help/35_KNOWLEDGE_INDEXING.md` added.
- [x] Behaviour change noted: Knowledge toggle off now disables retrieval entirely (documented in UPGRADE_GUIDE).
- [ ] Tag/release archive creation (maintainer step, outside the repo change).
