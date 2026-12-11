# RELEASE_CHECKLIST_v7.16.0
- [x] Audit completed — see AUDIT_v7.16.0.md (severity-rated findings, fixed vs planned).
- [x] Migration 012 applies cleanly on a fresh and an existing database.
- [x] Full test suite green on Windows (90 tests) including new test_v716_provider_intelligence.py (17 tests).
- [x] Ruff fatal-rules gate passes (`ruff check .` with pyproject select E9/F63/F7/F82).
- [x] Chat smoke-tested via Streamlit AppTest (isolated profile): app and Provider Intelligence page render without exceptions; Auto-route recommendation applies as Chat provider default.
- [x] Version strings bumped (reliability.VERSION, navigation.VERSION, app.py title/sidebar) and test pins updated.
- [x] Documentation bundle present: RELEASE_NOTES / ADDITIONS / IMPROVEMENTS / KNOWN_ISSUES / UPGRADE_GUIDE / RELEASE_CHECKLIST / AUDIT for v7.16.0; README, CHANGELOG, FEATURES, VERSION_HISTORY, DOCUMENTATION_INDEX and ROADMAP updated.
- [x] No credentials, databases or logs added to version control (.gitignore in place).
- [ ] Tag/release archive creation (maintainer step, outside the repo change).
