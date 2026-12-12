# RELEASE_CHECKLIST_v7.17.0
- [x] Migration 013 applies cleanly (fresh DB reaches schema 13; chain 006+007+013 unit-tested). `project_id` column added by pragma-checked guard.
- [x] Full test suite green on Windows: 103 passed, including new `tests/test_v717_research_projects.py` (13 tests: quality scoring, evidence maps, follow-ups, project/passage persistence, promotion + metadata, offline Manual collection, injected-chat synthesis).
- [x] Ruff fatal-rules gate passes (`ruff check .`: all checks passed).
- [x] Isolated-profile smoke: fresh migrate → schema 13; create project + save run with passages verified; `pages/18_Research_Projects.py` compiles; `app.py` renders via Streamlit AppTest with zero exceptions.
- [x] Classic Research page behaviour unchanged (only an additive page link); URL/source handling reused from v7.10.
- [x] Version strings bumped (reliability.VERSION, navigation.VERSION, app.py title/sidebar, pyproject) and test pins updated.
- [x] Documentation bundle present: RELEASE_NOTES / ADDITIONS / IMPROVEMENTS / KNOWN_ISSUES / UPGRADE_GUIDE / RELEASE_CHECKLIST for v7.17.0; README, CHANGELOG, FEATURES, VERSION_HISTORY, DOCUMENTATION_INDEX and ROADMAP (v7.17 marked shipped) updated; `help/34_RESEARCH_PROJECTS.md` added.
- [x] No credentials, databases or logs in version control (.gitignore in place).
- [ ] Tag/release archive creation (maintainer step, outside the repo change).
