# UPGRADE_GUIDE_v7.18.0
## From v7.17.0
1. Replace the app files (or `git pull`). Migration 014 applies on first run (new job table + indexes only; nothing is altered or deleted).
2. Archived duplicates, the catalog and the FTS index carry over unchanged. Restoring an archive now happens from Knowledge → Index health, not by hand-editing SQLite.
3. Behaviour change to be aware of: with Knowledge toggled **off** in Chat, no retrieval of any kind runs now (FTS included) — this fixes the v7.17.0 toggle leak. Turn it back on to restore retrieval.
4. Optional: build a semantic index (Semantic Knowledge page) and enable "Also group embedding-similar documents" in Knowledge → Duplicates.
5. Rollback: restore v7.17.0 files + pre-upgrade backup; the job table is ignored by older code.
