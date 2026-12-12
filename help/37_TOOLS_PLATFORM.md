# Tools Platform (v8.0.0)

Open it from Apps & Tools → Operations, the Chat Advanced tab, or
`pages/19_Tools_Platform.py`. Pick a workspace first — permissions and audit
history are per workspace.

## Tools and risk
Each tool declares a name, description, JSON-Schema arguments and a risk
level. Built-ins: `text_stats`, `text_transform`, `json_pretty`, `hash_text`
(low), `calculator` (low, sandboxed arithmetic), `knowledge_search`
(medium — searches the current workspace's Knowledge). Arguments are
validated against the schema before anything runs; invalid calls are
recorded as failed in the audit log.

## Permissions and approvals
Registry tab: set each tool to **allow** (run immediately), **ask** (queue
for approval) or **deny** (blocked) for this workspace. Defaults: low risk
allows, medium/high ask. Asked calls appear in the Approvals tab with their
arguments; approving re-checks the current permission, then runs the tool;
denying records the decision. Everything lands in the audit log
(tool, caller, risk, status, capped arguments/result, timestamps).

## Running tools manually
Run a tool tab: pick a tool, edit the arguments JSON, run. You'll get a
result, a validation/permission error, or a pending-approval notice.
Programmatically: `from tool_registry import execute_tool`.

## Sandbox
The calculator and **all plugin tools** run in a subprocess worker
(`python -m tool_sandbox`) with a timeout (20s default), a whitelisted
environment (no API keys), the same PeaBox database profile as the parent,
and a 64KB result cap. Treat plugins as code you trust to run locally —
sandboxing limits accidents and runaways, it is not a security boundary
against malicious code.

## Writing a plugin
Create `tools/plugins/my_tools.py`:

```python
from tool_registry import ToolSpec

def register(registry):
    registry.register(ToolSpec(
        "my_tool", "What it does",
        {"type": "object", "properties": {"x": {"type": "string"}},
         "required": ["x"], "additionalProperties": False},
        risk="low", handler=lambda args, ctx: {"echo": args["x"]}))
```

Handlers receive `(arguments, context)` where context is
`{"workspace_id": …, "caller": …}`. Then use Plugins → Reload plugins.
Broken plugins are reported in the plugin list and never crash PeaBox;
disable a plugin there to stop its tools loading.
