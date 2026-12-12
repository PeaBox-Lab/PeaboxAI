"""Sandbox worker for sandboxed tools (v8.0.0).

Protocol: read one JSON object from stdin
``{"tool": name, "arguments": {...}, "ctx": {"workspace_id":…, "caller":…}}``
and write exactly one JSON line to stdout:
``{"ok": true, "result": ...}`` or ``{"ok": false, "error": "..."}``.
Results larger than 64KB are replaced with a truncated preview.
The parent (``tool_registry._run_sandbox``) enforces the timeout, scrubs the
environment to a whitelist, and treats anything unparseable as failure.
Run as: ``python -m tool_sandbox`` with the repo root on PYTHONPATH.
"""
from __future__ import annotations

import json
import sys

MAX_RESULT_CHARS = 65536


def _dispatch(payload):
    from tool_registry import build_default_registry, effective_permission, validate_arguments
    from tool_plugins import load_plugins

    registry = build_default_registry()
    load_plugins(registry)  # plugins dir from PEABOX_PLUGINS_DIR or default

    name = payload.get("tool") or ""
    arguments = payload.get("arguments") or {}
    ctx = payload.get("ctx") or {}
    spec = registry.get(name)
    if spec is None:
        return {"ok": False, "error": f"Unknown tool in sandbox: {name}"}
    # Defence in depth: the parent already permissioned this call, but a
    # direct worker invocation must still honour an explicit deny.
    try:
        if effective_permission(ctx.get("workspace_id", 1), spec) == "deny":
            return {"ok": False, "error": "Denied by workspace permission (sandbox check)."}
    except Exception:
        pass
    error = validate_arguments(spec, arguments)
    if error:
        return {"ok": False, "error": f"Invalid arguments: {error}"}
    if spec.handler is None:
        return {"ok": False, "error": f"Tool '{name}' has no handler."}
    result = spec.handler(arguments, ctx)
    text = json.dumps(result, default=str, ensure_ascii=False)
    if len(text) > MAX_RESULT_CHARS:
        result = {"_truncated": True, "original_chars": len(text),
                  "preview": str(result)[:1000]}
    return {"ok": True, "result": result}


def main():
    try:
        payload = json.loads(sys.stdin.read() or "{}")
        reply = _dispatch(payload)
    except Exception as exc:  # never leak a traceback-shaped hole to the parent
        reply = {"ok": False, "error": f"{type(exc).__name__}: {exc}"[:1000]}
    sys.stdout.write(json.dumps(reply, default=str, ensure_ascii=False) + "\n")
    sys.stdout.flush()


if __name__ == "__main__":
    main()
