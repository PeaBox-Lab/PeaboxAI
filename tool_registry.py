"""Typed Tool Registry + permissions + approvals + audit (v8.0.0).

One registry of named tools, each with a JSON-Schema argument contract and a
risk level. Execution is permissioned per workspace (allow / ask / deny;
defaults: low risk runs, medium/high need approval), always audit-logged in
``tools_audit_v80``, and runs either in-process (built-in pure tools) or in a
sandbox subprocess worker (``tool_sandbox``: plugins, calculator) with a
timeout and output cap. Handlers receive ``(arguments, context)`` where
context carries only ``workspace_id`` and ``caller`` — never credentials.

Plugins live in ``tools/plugins/*.py`` and register via
``register(registry)``; see ``tool_plugins`` and the example plugin.
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
import statistics
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from storage import connect, now

ROOT = Path(__file__).resolve().parent
RISKS = ("low", "medium", "high")
PERMISSIONS = ("allow", "ask", "deny")
TERMINAL_STATUSES = ("completed", "failed", "denied")

# Cap what we persist per audit row (arguments/results may embed user text).
MAX_STORED_CHARS = 4000


@dataclass
class ToolSpec:
    name: str
    description: str
    parameters: dict
    risk: str = "medium"
    handler: object = None  # callable(args: dict, ctx: dict) -> JSON-serializable
    execution: str = "inprocess"  # or "sandbox"
    origin: str = "builtin"  # or "plugin:<module>"

    def __post_init__(self):
        if self.risk not in RISKS:
            raise ValueError(f"Tool risk must be one of {RISKS}.")
        if self.execution not in ("inprocess", "sandbox"):
            raise ValueError("Tool execution must be 'inprocess' or 'sandbox'.")


class ToolRegistry:
    def __init__(self):
        self._tools = {}

    def register(self, spec: ToolSpec):
        if not spec.name or not spec.name.replace("_", "").isalnum():
            raise ValueError(f"Invalid tool name: {spec.name!r}")
        if spec.name in self._tools:
            raise ValueError(f"Duplicate tool registration: {spec.name}")
        self._tools[spec.name] = spec
        return spec

    def tool(self, name, description, parameters, risk="medium", execution="inprocess"):
        """Decorator form of register()."""
        def decorator(fn):
            self.register(ToolSpec(name, description, parameters, risk=risk,
                                   handler=fn, execution=execution))
            return fn
        return decorator

    def get(self, name):
        return self._tools.get(name)

    def names(self):
        return sorted(self._tools)

    def list(self):
        return [self._tools[n] for n in self.names()]

    def __contains__(self, name):
        return name in self._tools

    def __len__(self):
        return len(self._tools)


# ---------------------------------------------------------------------------
# Built-in tools (pure unless noted)
# ---------------------------------------------------------------------------

def _obj(properties, required=()):
    return {"type": "object", "properties": properties, "required": list(required),
            "additionalProperties": False}


def _text_stats(args, ctx):
    text = args.get("text") or ""
    words = text.split()
    sentences = [s for s in text.replace("\n", ". ").split(".") if s.strip()]
    numbers = []
    for w in words:
        try:
            numbers.append(float(w.replace(",", "")))
        except ValueError:
            pass
    out = {
        "characters": len(text),
        "words": len(words),
        "lines": text.count("\n") + (1 if text else 0),
        "sentences": len(sentences),
        "unique_words": len({w.lower().strip(".,:;!?()[]{}\"") for w in words}),
    }
    if numbers:
        out["numeric_tokens"] = len(numbers)
        out["numeric_mean"] = round(statistics.fmean(numbers), 4)
        out["numeric_median"] = round(statistics.median(numbers), 4)
    return out


def _text_transform(args, ctx):
    text = args.get("text") or ""
    op = args.get("operation", "upper")
    if op == "upper":
        out = text.upper()
    elif op == "lower":
        out = text.lower()
    elif op == "title":
        out = text.title()
    elif op == "reverse":
        out = text[::-1]
    elif op == "trim":
        out = text.strip()
    elif op == "collapse_whitespace":
        out = " ".join(text.split())
    else:
        raise ValueError(f"Unsupported operation: {op}")
    limit = args.get("limit")
    if isinstance(limit, int) and limit > 0:
        out = out[:limit]
    return {"result": out, "characters": len(out)}


def _json_pretty(args, ctx):
    try:
        data = json.loads(args.get("text") or "")
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Invalid JSON: {exc}") from exc
    return {"result": json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True)}


def _hash_text(args, ctx):
    text = args.get("text") or ""
    return {"sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            "characters": len(text)}


def _calculator(args, ctx):
    """Safe arithmetic via AST whitelist (runs in the sandbox worker)."""
    expr = (args.get("expression") or "").strip()
    if not expr or len(expr) > 500:
        raise ValueError("Expression must be 1-500 characters.")
    tree = ast.parse(expr, mode="eval")

    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            v = ev(node.operand)
            return +v if isinstance(node.op, ast.UAdd) else -v
        if isinstance(node, ast.BinOp):
            if isinstance(node.op, ast.Pow):
                base, exp = ev(node.left), ev(node.right)
                if abs(exp) > 64 or abs(base) > 1e6:
                    raise ValueError("Exponent too large.")
                return base ** exp
            left, right = ev(node.left), ev(node.right)
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            if isinstance(node.op, ast.Mult):
                return left * right
            if isinstance(node.op, ast.Div):
                return left / right
            if isinstance(node.op, ast.FloorDiv):
                return left // right
            if isinstance(node.op, ast.Mod):
                return left % right
        raise ValueError(f"Unsupported expression element: {type(node).__name__}")

    result = ev(tree)
    if isinstance(result, float) and result.is_integer() and abs(result) < 1e15:
        result = int(result)
    return {"expression": expr, "result": result}


def _knowledge_search(args, ctx):
    from knowledge_hybrid import retrieve

    wid = int(ctx.get("workspace_id") or 1)
    hits, _ms = retrieve(wid, args.get("query") or "",
                         args.get("mode", "fts5"), None, int(args.get("limit", 5)))
    return {"hits": [{"source": h.get("source_name"), "chunk_no": h.get("chunk_no", 0),
                      "content": (h.get("content") or "")[:500]} for h in hits]}


def build_default_registry():
    reg = ToolRegistry()
    reg.register(ToolSpec(
        "text_stats", "Count characters, words, lines and sentences in text; numeric token summary when present.",
        _obj({"text": {"type": "string"}}, ["text"]), risk="low", handler=_text_stats))
    reg.register(ToolSpec(
        "text_transform", "Apply a text operation: upper, lower, title, reverse, trim or collapse_whitespace.",
        _obj({"text": {"type": "string"},
              "operation": {"type": "string", "enum": ["upper", "lower", "title", "reverse", "trim", "collapse_whitespace"]},
              "limit": {"type": "integer", "minimum": 1}}, ["text", "operation"]),
        risk="low", handler=_text_transform))
    reg.register(ToolSpec(
        "json_pretty", "Validate JSON text and return it pretty-printed with sorted keys.",
        _obj({"text": {"type": "string"}}, ["text"]), risk="low", handler=_json_pretty))
    reg.register(ToolSpec(
        "hash_text", "Return the SHA-256 hex digest of text.",
        _obj({"text": {"type": "string"}}, ["text"]), risk="low", handler=_hash_text))
    reg.register(ToolSpec(
        "calculator", "Evaluate an arithmetic expression (+ - * / // % ** and parentheses). Sandboxed.",
        _obj({"expression": {"type": "string"}}, ["expression"]),
        risk="low", handler=_calculator, execution="sandbox"))
    reg.register(ToolSpec(
        "knowledge_search", "Search the current Workspace Knowledge (FTS-first) and return matching chunks.",
        _obj({"query": {"type": "string"},
              "mode": {"type": "string", "enum": ["fts5", "hybrid", "keyword"]},
              "limit": {"type": "integer", "minimum": 1, "maximum": 10}}, ["query"]),
        risk="medium", handler=_knowledge_search))
    return reg


_DEFAULT_REGISTRY = None


def get_registry():
    global _DEFAULT_REGISTRY
    if _DEFAULT_REGISTRY is None:
        _DEFAULT_REGISTRY = build_default_registry()
        from tool_plugins import load_plugins  # local: avoids a cycle at import
        load_plugins(_DEFAULT_REGISTRY)
    return _DEFAULT_REGISTRY


def reset_registry():
    global _DEFAULT_REGISTRY
    _DEFAULT_REGISTRY = None
    return get_registry()


# ---------------------------------------------------------------------------
# Schema, permissions, audit (DB-backed)
# ---------------------------------------------------------------------------

_AUDIT_DDL = """CREATE TABLE IF NOT EXISTS tools_audit_v80(
 id INTEGER PRIMARY KEY AUTOINCREMENT, workspace_id INTEGER, tool_name TEXT NOT NULL,
 caller TEXT, arguments_json TEXT NOT NULL DEFAULT '{}', status TEXT NOT NULL,
 risk TEXT, result_summary TEXT, error TEXT, created_at TEXT NOT NULL,
 decided_at TEXT, finished_at TEXT)"""
_PERM_DDL = """CREATE TABLE IF NOT EXISTS tool_permissions_v80(
 workspace_id INTEGER NOT NULL, tool_name TEXT NOT NULL, permission TEXT NOT NULL,
 updated_at TEXT NOT NULL, PRIMARY KEY(workspace_id, tool_name))"""


def _ensure_schema():
    with connect() as c:
        c.execute(_AUDIT_DDL)
        c.execute(_PERM_DDL)
        c.execute("CREATE INDEX IF NOT EXISTS idx_tools_audit_v80_ws_status ON tools_audit_v80(workspace_id, status, id)")


def validate_arguments(spec, arguments):
    """Validate arguments against the tool's JSON Schema. Returns error or None."""
    from jsonschema import ValidationError, validate

    try:
        validate(instance=arguments or {}, schema=spec.parameters)
    except ValidationError as exc:
        path = ".".join(str(p) for p in exc.absolute_path) or "<root>"
        return f"{path}: {exc.message}"[:500]
    except Exception as exc:  # malformed schema registered by a plugin
        return f"schema error: {exc}"[:500]
    return None


def get_permission(workspace_id, tool_name):
    _ensure_schema()
    with connect() as c:
        row = c.execute(
            "SELECT permission FROM tool_permissions_v80 WHERE workspace_id=? AND tool_name=?",
            (workspace_id, tool_name),
        ).fetchone()
    return row[0] if row else None


def set_permission(workspace_id, tool_name, permission):
    if permission not in PERMISSIONS:
        raise ValueError(f"Permission must be one of {PERMISSIONS}.")
    _ensure_schema()
    with connect() as c:
        c.execute(
            """INSERT INTO tool_permissions_v80(workspace_id,tool_name,permission,updated_at) VALUES(?,?,?,?)
               ON CONFLICT(workspace_id,tool_name) DO UPDATE SET permission=excluded.permission, updated_at=excluded.updated_at""",
            (workspace_id, tool_name, permission, now()),
        )


def effective_permission(workspace_id, spec):
    override = get_permission(workspace_id, spec.name)
    if override:
        return override
    return "allow" if spec.risk == "low" else "ask"


def _store(value, cap=MAX_STORED_CHARS):
    try:
        text = json.dumps(value, default=str, ensure_ascii=False)
    except (TypeError, ValueError):
        text = str(value)
    return text[:cap]


def _audit_start(workspace_id, tool_name, caller, arguments, status, risk):
    _ensure_schema()
    with connect() as c:
        cur = c.execute(
            "INSERT INTO tools_audit_v80(workspace_id,tool_name,caller,arguments_json,status,risk,created_at) VALUES(?,?,?,?,?,?,?)",
            (workspace_id, tool_name, caller, _store(arguments), status, risk, now()),
        )
        return cur.lastrowid


def _audit_finish(audit_id, status, result=None, error=None, decided=False):
    with connect() as c:
        if decided:
            c.execute(
                "UPDATE tools_audit_v80 SET status=?, result_summary=?, error=?, decided_at=?, finished_at=? WHERE id=?",
                (status, _store(result) if result is not None else None,
                 (error or "")[:1000] or None, now(), now(), audit_id),
            )
        else:
            c.execute(
                "UPDATE tools_audit_v80 SET status=?, result_summary=?, error=?, finished_at=? WHERE id=?",
                (status, _store(result) if result is not None else None,
                 (error or "")[:1000] or None, now(), audit_id),
            )


def get_audit(audit_id):
    _ensure_schema()
    with connect() as c:
        row = c.execute("SELECT * FROM tools_audit_v80 WHERE id=?", (audit_id,)).fetchone()
    return dict(row) if row else None


def list_audit(workspace_id=None, limit=50):
    _ensure_schema()
    with connect() as c:
        if workspace_id is None:
            rows = c.execute("SELECT * FROM tools_audit_v80 ORDER BY id DESC LIMIT ?", (int(limit),)).fetchall()
        else:
            rows = c.execute(
                "SELECT * FROM tools_audit_v80 WHERE workspace_id=? ORDER BY id DESC LIMIT ?",
                (workspace_id, int(limit)),
            ).fetchall()
    return [dict(r) for r in rows]


def list_pending(workspace_id=None):
    _ensure_schema()
    with connect() as c:
        if workspace_id is None:
            rows = c.execute(
                "SELECT * FROM tools_audit_v80 WHERE status='pending' ORDER BY id"
            ).fetchall()
        else:
            rows = c.execute(
                "SELECT * FROM tools_audit_v80 WHERE workspace_id=? AND status='pending' ORDER BY id",
                (workspace_id,),
            ).fetchall()
    return [dict(r) for r in rows]


# ---------------------------------------------------------------------------
# Execution
# ---------------------------------------------------------------------------

def _run_sandbox(spec, arguments, ctx, timeout=20, plugins_dir=None):
    env = {k: os.environ[k] for k in ("PATH", "SystemRoot", "SYSTEMROOT", "TEMP", "TMP") if k in os.environ}
    env["PYTHONPATH"] = str(ROOT)
    env["PYTHONIOENCODING"] = "utf-8"
    # Worker must use the SAME database (permissions/plugins/audit-visible
    # state), notably under tests that monkeypatch storage.DB_PATH.
    import storage as _storage

    env["PEABOX_APP_DIR"] = str(Path(_storage.DB_PATH).parent)
    if plugins_dir:
        env["PEABOX_PLUGINS_DIR"] = str(plugins_dir)
    payload = json.dumps({"tool": spec.name, "arguments": arguments, "ctx": ctx})
    try:
        proc = subprocess.run(
            [sys.executable, "-m", "tool_sandbox"], input=payload, capture_output=True,
            text=True, timeout=timeout, cwd=str(ROOT), env=env,
        )
    except subprocess.TimeoutExpired:
        raise TimeoutError(f"Sandbox tool '{spec.name}' timed out after {timeout}s") from None
    out = (proc.stdout or "").strip()
    if not out:
        raise RuntimeError(f"Sandbox tool '{spec.name}' produced no output: {(proc.stderr or '')[:300]}")
    try:
        reply = json.loads(out.splitlines()[-1])
    except ValueError:
        raise RuntimeError(f"Sandbox tool '{spec.name}' returned unparseable output") from None
    if not reply.get("ok", False):
        raise RuntimeError(str(reply.get("error") or "sandbox error")[:1000])
    return reply.get("result")


def _run_tool(spec, arguments, ctx, timeout=20, plugins_dir=None):
    if spec.execution == "sandbox":
        return _run_sandbox(spec, arguments, ctx, timeout=timeout, plugins_dir=plugins_dir)
    if spec.handler is None:
        raise RuntimeError(f"Tool '{spec.name}' has no handler.")
    return spec.handler(arguments or {}, ctx)


def execute_tool(name, arguments, workspace_id=1, caller="api", registry=None,
                 timeout=20, plugins_dir=None):
    """Run a tool under permission + audit rules. Never raises for tool-level
    failures; returns {'status': completed|failed|pending|denied, ...}."""
    registry = registry or get_registry()
    ctx = {"workspace_id": workspace_id, "caller": caller}
    spec = registry.get(name)
    if spec is None:
        aid = _audit_start(workspace_id, name, caller, arguments, "failed", "unknown")
        _audit_finish(aid, "failed", error=f"Unknown tool: {name}")
        return {"status": "failed", "audit_id": aid, "tool": name, "error": f"Unknown tool: {name}"}

    error = validate_arguments(spec, arguments or {})
    if error:
        aid = _audit_start(workspace_id, name, caller, arguments, "failed", spec.risk)
        _audit_finish(aid, "failed", error=f"Invalid arguments: {error}")
        return {"status": "failed", "audit_id": aid, "tool": name, "error": f"Invalid arguments: {error}"}

    permission = effective_permission(workspace_id, spec)
    if permission == "deny":
        aid = _audit_start(workspace_id, name, caller, arguments, "denied", spec.risk)
        _audit_finish(aid, "denied", error="Denied by workspace permission.")
        return {"status": "denied", "audit_id": aid, "tool": name, "error": "Denied by workspace permission."}
    if permission == "ask":
        aid = _audit_start(workspace_id, name, caller, arguments, "pending", spec.risk)
        return {"status": "pending", "audit_id": aid, "tool": name,
                "message": "Approval required before this tool can run."}

    aid = _audit_start(workspace_id, name, caller, arguments, "running", spec.risk)
    try:
        result = _run_tool(spec, arguments, ctx, timeout=timeout, plugins_dir=plugins_dir)
    except Exception as exc:
        message = f"{type(exc).__name__}: {exc}"[:1000]
        _audit_finish(aid, "failed", error=message)
        return {"status": "failed", "audit_id": aid, "tool": name, "error": message}
    _audit_finish(aid, "completed", result=result)
    return {"status": "completed", "audit_id": aid, "tool": name, "result": result}


def approve_and_run(audit_id, decided_by="approver", registry=None, timeout=20, plugins_dir=None):
    """Approve a pending call and run it (re-checks current permission)."""
    registry = registry or get_registry()
    row = get_audit(audit_id)
    if not row or row["status"] != "pending":
        raise ValueError("Audit entry is not pending approval.")
    spec = registry.get(row["tool_name"])
    if spec is None:
        _audit_finish(audit_id, "failed", error=f"Unknown tool: {row['tool_name']}", decided=True)
        return {"status": "failed", "audit_id": audit_id, "tool": row["tool_name"], "error": "Unknown tool"}
    if effective_permission(row["workspace_id"], spec) == "deny":
        _audit_finish(audit_id, "denied", error="Denied by workspace permission at approval time.", decided=True)
        return {"status": "denied", "audit_id": audit_id, "tool": row["tool_name"], "error": "Denied by workspace permission"}
    try:
        arguments = json.loads(row["arguments_json"] or "{}")
    except ValueError:
        arguments = {}
    ctx = {"workspace_id": row["workspace_id"], "caller": row["caller"] or decided_by}
    try:
        result = _run_tool(spec, arguments, ctx, timeout=timeout, plugins_dir=plugins_dir)
    except Exception as exc:
        message = f"{type(exc).__name__}: {exc}"[:1000]
        _audit_finish(audit_id, "failed", error=message, decided=True)
        return {"status": "failed", "audit_id": audit_id, "tool": row["tool_name"], "error": message}
    _audit_finish(audit_id, "completed", result=result, decided=True)
    return {"status": "completed", "audit_id": audit_id, "tool": row["tool_name"], "result": result}


def deny_tool(audit_id):
    row = get_audit(audit_id)
    if not row or row["status"] != "pending":
        raise ValueError("Audit entry is not pending approval.")
    _audit_finish(audit_id, "denied", error="Denied by approver.", decided=True)
    return {"status": "denied", "audit_id": audit_id, "tool": row["tool_name"]}
