# UPGRADE_GUIDE_v7.16.0
## From v7.15.1
1. Replace the app files (or `git pull`). No manual database steps: migration 012 applies on first run via the existing migration runner.
2. Existing conversations, workspaces, knowledge, settings and keyring credentials are untouched. The only schema change is additive: two new tables plus an index, and a nullable `model` column added to `provider_health` by the v7.16 schema guard.
3. Optional: `pip install tiktoken` to enable exact token counts for OpenAI/o-series models. Without it, counts fall back to the labelled character estimate exactly as before.
4. First-run behaviour: capability cache starts empty. Open Provider Intelligence → Capabilities → “Discover models & cache capabilities” for each provider you route to. Health history fills from Chat completions and Routing health checks.
5. Rollback: restore the v7.15.1 files and a pre-upgrade backup (Reliability page). The new tables/column are ignored by older code.
