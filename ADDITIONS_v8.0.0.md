# Additions v8.0.0
- `tool_registry.py` — `ToolSpec`/`ToolRegistry`, six built-in tools, JSON-Schema validation, per-workspace permissions (allow/ask/deny), approval queue operations (`execute_tool`, `approve_and_run`, `deny_tool`, `list_pending`, `list_audit`), in-process vs sandbox execution, audit persistence.
- `tool_sandbox.py` — subprocess worker protocol (JSON stdin → one JSON reply line), defence-in-depth deny re-check, 64KB result cap.
- `tool_plugins.py` — plugin discovery/loading from `tools/plugins/`, forced sandboxing of plugin tools, persistent enable/disable + load-status bookkeeping.
- `tools/plugins/example_tools.py` — example plugin (`slugify`, `greeting`).
- `pages/19_Tools_Platform.py` — registry + permissions UI, manual tool runner, approvals tab, audit log, plugin management. Linked from Chat (Advanced tab) and Apps & Tools.
- `migrations/015_v80_tool_platform.sql` — permissions, audit and plugin tables.
- `storage.py` — `PEABOX_APP_DIR` profile override (sandbox workers/tests).
- `help/37_TOOLS_PLATFORM.md`; `tests/test_v80_tool_platform.py` (14 tests incl. real sandbox subprocess, timeout, output cap, broken/disabled plugins, permission/approval flows).
