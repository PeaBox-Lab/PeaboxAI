# UPGRADE_GUIDE_v7.19.0
## From v7.18.0
1. Replace the app files (or `git pull`). There is **no database migration** and no settings change this release.
2. `foldercontext.py` moved to `tools/foldercontext.py` — update any shortcuts/scripts that called it from the repo root.
3. Fresh installs: `pip install -r requirements.txt` now resolves within the new upper bounds (e.g. keyring<26). Existing environments keep working; apply bounds only when reinstalling.
4. If importing `providers` from your own scripts: OpenAI/Anthropic SDK objects are created lazily via `providers._openai_client(...)` / `providers._anthropic_client(...)`; `from providers import OpenAI` no longer exists (it was never part of the documented API).
5. Rollback: restore v7.18.0 files; no data migration to undo.
