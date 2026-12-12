# PeaBox AI v8.0.0 Release Notes
## Tool & Plugin Platform
The v8.0 platform milestone: PeaBox can now execute **typed tools** under governance.

- **Typed Tool Registry** (`tool_registry.py`): every tool declares a name, description, JSON-Schema arguments, risk level (low/medium/high) and execution mode. Arguments are validated before anything runs. Built-ins: `text_stats`, `text_transform`, `json_pretty`, `hash_text`, `calculator`, `knowledge_search`.
- **Scoped permissions**: per-workspace `allow` / `ask` / `deny` overrides (`tool_permissions_v80`). Defaults are safe: low-risk tools run, medium/high-risk tools require approval.
- **Approvals**: ask-gated calls are queued as pending audit entries; the Tools Platform page (Apps & Tools → Operations, also linked from Chat → Advanced) approves (re-checking current permission) or denies them.
- **Sandbox workers** (`tool_sandbox.py`): sandboxed tools — the calculator and **all plugin tools** — execute in a subprocess with a whitelisted environment, enforced timeout, and a 64KB result cap. The calculator itself is an AST-whitelist evaluator (no `eval`).
- **Plugin SDK** (`tool_plugins.py`, `tools/plugins/`): drop a `.py` file exposing `register(registry)` to add tools at runtime. Broken plugins are recorded as errors without crashing the app; plugins can be enabled/disabled persistently and reloaded from the UI. An example plugin (`slugify`, `greeting`) ships in `tools/plugins/example_tools.py`.
- **Auditing** (`tools_audit_v80`): every attempt — completed, failed, denied, pending — records tool, caller, arguments (capped), risk, result summary and timestamps. Handlers receive only `{workspace_id, caller}` context; credentials are never passed to tools.

## Notes
- Chat auto tool-calling (models invoking tools mid-conversation) is **not** in this release; the platform is used from the Tools Platform page and programmatically via `execute_tool(...)`. See KNOWN_ISSUES.
- `PEABOX_APP_DIR` environment override added to `storage.py` so sandbox workers/tests can use an isolated profile; unset behaviour is unchanged.

## Upgrade
Run the app once; migration 015 applies automatically (three new tables, additive). No settings change. To add your own tool, drop a plugin into `tools/plugins/` and reload it from the Tools Platform page.
