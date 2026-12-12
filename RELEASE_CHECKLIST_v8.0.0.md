# RELEASE_CHECKLIST_v8.0.0
- [x] Migration 015 applies cleanly (fresh DB reaches schema 15; additive tables only).
- [x] Full test suite green on Windows: 146 passed, including new `tests/test_v80_tool_platform.py` (14 tests: registry shape/schema validity, audited low-risk runs, validation/unknown failures, real sandbox subprocess calculator incl. injection + exponent guards, direct worker protocol, sandbox timeout + 64KB output cap via tmp plugins, pending→approve and deny flows, allow override, broken/disabled plugin discovery, example plugin end-to-end, knowledge_search tool, migration 015, wiring/version).
- [x] Ruff gate (E9/F63/F7/F82/F401) passes: all checks passed.
- [x] Isolated smoke (PEABOX_APP_DIR profile): schema 15; example plugin loads; sandbox calculator returns 42 through the full execute path; medium-risk tool correctly queues as pending; new modules + page 19 compile; `app.py` renders via Streamlit AppTest with zero exceptions.
- [x] Sandbox workers share the parent DB profile only via PEABOX_APP_DIR (tests never touch the real home profile); environment whitelist carries no credentials (asserted behaviourally by design + code review).
- [x] Version single-source bumped to 8.0.0 (`version.py` + `pyproject.toml`); reliability/navigation/app derive automatically; legacy tests already import VERSION.
- [x] Documentation bundle present: RELEASE_NOTES / ADDITIONS / IMPROVEMENTS / KNOWN_ISSUES / UPGRADE_GUIDE / RELEASE_CHECKLIST for v8.0.0; README, CHANGELOG, FEATURES, VERSION_HISTORY, DOCUMENTATION_INDEX and ROADMAP (v8.0 marked shipped; Beyond-v8.0 defined) updated; `help/37_TOOLS_PLATFORM.md` added.
- [x] Known limitation documented: no in-Chat model tool-calling yet (planned v8.1 in ROADMAP).
- [ ] Tag/release archive creation (maintainer step, outside the repo change).
