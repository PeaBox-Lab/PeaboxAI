# UPGRADE_GUIDE_v8.0.0
## From v7.19.0
1. Replace the app files (or `git pull`). Migration 015 applies on first run (additive: `tools_audit_v80`, `tool_permissions_v80`, `tool_plugins_v80`).
2. The Tools Platform appears under Apps & Tools → Operations and in Chat → Advanced. Built-in low-risk tools work immediately; `knowledge_search` (medium) will queue for approval until you allow it per workspace.
3. Writing a plugin: create `tools/plugins/<name>.py` with `def register(registry):` registering `ToolSpec`s (see `tools/plugins/example_tools.py`). Plugin tools always run sandboxed. Reload from the Plugins tab.
4. `PEABOX_APP_DIR` (optional): set it to run PeaBox (or its sandbox workers/tests) against a non-default profile directory. Unset, behaviour is unchanged (`~/.peabox_streamlit_llm`).
5. Rollback: restore v7.19.0 files; the new tables are ignored by older code.
