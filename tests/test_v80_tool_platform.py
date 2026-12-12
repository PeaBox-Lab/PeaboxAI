"""v8.0.0 Tool & Plugin Platform tests (DB-isolated; sandbox subprocesses get
the same tmp DB parent via PEABOX_APP_DIR, never the real home profile)."""
import json
import pathlib
import sqlite3
import subprocess
import sys

import pytest

import storage
from tool_plugins import load_plugins, set_plugin_enabled
from tool_registry import (
    approve_and_run, build_default_registry, deny_tool, execute_tool,
    get_permission, list_audit, list_pending, set_permission,
)

ROOT = pathlib.Path(__file__).parents[1]


@pytest.fixture()
def tmp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DB_PATH", tmp_path / "test.db")
    storage.init_db()
    storage.init_v7()
    return tmp_path


def write_plugin(directory, name, body):
    directory = pathlib.Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    (directory / f"{name}.py").write_text(body, encoding="utf-8")
    return directory


GOOD_PLUGIN = '''
from tool_registry import ToolSpec
def register(registry):
    registry.register(ToolSpec("tool_x", "x tool", {"type": "object", "properties": {}, "additionalProperties": False},
                               risk="low", handler=lambda a, c: {"x": 1}))
'''


# --- Registry shape --------------------------------------------------------------

def test_builtin_registry_shape():
    from jsonschema import Draft202012Validator

    reg = build_default_registry()
    assert {"text_stats", "text_transform", "json_pretty", "hash_text",
            "calculator", "knowledge_search"} <= set(reg.names())
    for spec in reg.list():
        Draft202012Validator.check_schema(spec.parameters)
        assert spec.risk in ("low", "medium", "high")
    assert reg.get("calculator").execution == "sandbox"
    assert reg.get("knowledge_search").risk == "medium"


# --- Basic execution + audit -------------------------------------------------------

def test_low_risk_runs_and_is_audited(tmp_db):
    reg = build_default_registry()
    out = execute_tool("text_stats", {"text": "One two.\nThree four five"}, registry=reg)
    assert out["status"] == "completed" and out["result"]["words"] == 5
    rows = list_audit(1)
    assert rows and rows[0]["tool_name"] == "text_stats" and rows[0]["status"] == "completed"
    hashed = execute_tool("hash_text", {"text": "abc"}, registry=reg)
    assert hashed["result"]["sha256"].startswith("ba7816bf")


def test_schema_failure_and_unknown_tool_are_audited(tmp_db):
    reg = build_default_registry()
    bad = execute_tool("text_stats", {}, registry=reg)
    assert bad["status"] == "failed" and "Invalid arguments" in bad["error"]
    unknown = execute_tool("nope_tool", {}, registry=reg)
    assert unknown["status"] == "failed" and "Unknown tool" in unknown["error"]
    assert {r["status"] for r in list_audit(1)} == {"failed"}


# --- Sandbox worker -------------------------------------------------------------------

def test_calculator_runs_in_sandbox(tmp_db):
    reg = build_default_registry()
    ok = execute_tool("calculator", {"expression": "1+2*3"}, registry=reg)
    assert ok["status"] == "completed" and ok["result"]["result"] == 7
    evil = execute_tool("calculator", {"expression": "__import__('os').system('echo hi')"}, registry=reg)
    assert evil["status"] == "failed"
    huge = execute_tool("calculator", {"expression": "2**100"}, registry=reg)
    assert huge["status"] == "failed"


def test_sandbox_worker_direct_protocol(tmp_path):
    proc = subprocess.run(
        [sys.executable, "-m", "tool_sandbox"],
        input=json.dumps({"tool": "calculator", "arguments": {"expression": "2+2"},
                          "ctx": {"workspace_id": 1, "caller": "test"}}),
        capture_output=True, text=True, timeout=60, cwd=str(ROOT),
        env={"PATH": __import__("os").environ.get("PATH", ""), "PYTHONPATH": str(ROOT),
             "PYTHONIOENCODING": "utf-8", "PEABOX_APP_DIR": str(tmp_path)},
    )
    assert proc.returncode == 0, proc.stderr
    reply = json.loads(proc.stdout.strip().splitlines()[-1])
    assert reply["ok"] is True and reply["result"]["result"] == 4


def test_sandbox_timeout_and_output_cap(tmp_path, tmp_db):
    plugins = write_plugin(tmp_path / "plugins", "slowplug", '''
import time
from tool_registry import ToolSpec
def register(registry):
    registry.register(ToolSpec("slow_tool", "sleeps", {"type": "object", "properties": {}}, risk="low",
                               handler=lambda a, c: (time.sleep(30), {"done": True})[1]))
    registry.register(ToolSpec("huge_tool", "huge", {"type": "object", "properties": {}}, risk="low",
                               handler=lambda a, c: {"blob": "x" * 200000}))
''')
    reg = build_default_registry()
    report = load_plugins(reg, plugins_dir=plugins)
    assert report[0]["status"] == "loaded"

    timed = execute_tool("slow_tool", {}, registry=reg, timeout=2, plugins_dir=plugins)
    assert timed["status"] == "failed" and "timed out" in timed["error"]

    capped = execute_tool("huge_tool", {}, registry=reg, timeout=30, plugins_dir=plugins)
    assert capped["status"] == "completed" and capped["result"]["_truncated"] is True


# --- Permissions + approvals -------------------------------------------------------------

def test_medium_risk_pending_then_approve(tmp_db):
    reg = build_default_registry()
    out = execute_tool("knowledge_search", {"query": "anything"}, registry=reg)
    assert out["status"] == "pending"
    assert [r["id"] for r in list_pending(1)] == [out["audit_id"]]
    done = approve_and_run(out["audit_id"], registry=reg)
    assert done["status"] == "completed" and done["result"]["hits"] == []
    assert list_pending(1) == []


def test_deny_permission_and_deny_flow(tmp_db):
    reg = build_default_registry()
    set_permission(1, "text_stats", "deny")
    assert get_permission(1, "text_stats") == "deny"
    out = execute_tool("text_stats", {"text": "hi"}, registry=reg)
    assert out["status"] == "denied"

    pending = execute_tool("knowledge_search", {"query": "x"}, registry=reg)
    assert pending["status"] == "pending"
    assert deny_tool(pending["audit_id"])["status"] == "denied"
    with pytest.raises(ValueError):
        approve_and_run(pending["audit_id"], registry=reg)


def test_allow_override_runs_medium_directly(tmp_db):
    reg = build_default_registry()
    set_permission(1, "knowledge_search", "allow")
    out = execute_tool("knowledge_search", {"query": "x"}, registry=reg)
    assert out["status"] == "completed"


# --- Plugins ------------------------------------------------------------------------------

def test_plugin_discovery_broken_disabled(tmp_path, tmp_db):
    plugins = tmp_path / "plugins"
    write_plugin(plugins, "goodplug", GOOD_PLUGIN)
    write_plugin(plugins, "badplug", "def register(registry):\n    raise RuntimeError('boom')\n")
    write_plugin(plugins, "syntaxplug", "def register(:\n")

    reg = build_default_registry()
    report = {r["name"]: r for r in load_plugins(reg, plugins_dir=plugins)}
    assert report["goodplug"]["status"] == "loaded" and report["goodplug"]["tools"] == ["tool_x"]
    assert report["badplug"]["status"] == "error" and "boom" in report["badplug"]["error"]
    assert report["syntaxplug"]["status"] == "error"
    assert reg.get("tool_x").execution == "sandbox"  # plugins always sandboxed

    set_plugin_enabled("goodplug", False)
    reg2 = build_default_registry()
    report2 = {r["name"]: r for r in load_plugins(reg2, plugins_dir=plugins)}
    assert report2["goodplug"]["status"] == "disabled" and reg2.get("tool_x") is None


def test_example_plugin_loads_and_runs(tmp_db):
    reg = build_default_registry()
    report = load_plugins(reg, plugins_dir=ROOT / "tools" / "plugins")
    assert any(r["status"] == "loaded" and "slugify" in r["tools"] for r in report)
    assert reg.get("slugify").origin == "plugin:example_tools"
    out = execute_tool("slugify", {"text": "Hello World!"}, registry=reg,
                       plugins_dir=ROOT / "tools" / "plugins")
    assert out["status"] == "completed" and out["result"]["slug"] == "hello-world"


# --- Knowledge tool end-to-end ---------------------------------------------------------------

def test_knowledge_search_tool(tmp_db):
    with storage.connect() as c:
        c.execute("INSERT INTO knowledge(workspace_id,name,content) VALUES(1,'Energy','renewable adoption grid storage')")
    from knowledge_v77 import rebuild_workspace

    assert rebuild_workspace(1)
    reg = build_default_registry()
    set_permission(1, "knowledge_search", "allow")
    out = execute_tool("knowledge_search", {"query": "renewable adoption"}, registry=reg)
    assert out["status"] == "completed"
    assert out["result"]["hits"] and out["result"]["hits"][0]["source"] == "Energy"


# --- Migration / wiring -------------------------------------------------------------------------

def test_migration_015_applies(tmp_path):
    con = sqlite3.connect(tmp_path / "m.db")
    con.executescript((ROOT / "migrations" / "015_v80_tool_platform.sql").read_text(encoding="utf-8"))
    names = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert {"tools_audit_v80", "tool_permissions_v80", "tool_plugins_v80"} <= names
    con.close()


def test_wiring_and_version(tmp_db):
    from version import VERSION
    import reliability

    assert VERSION == "8.0.0" and reliability.VERSION == VERSION
    page = ROOT / "pages" / "19_Tools_Platform.py"
    assert page.exists()
    text = page.read_text(encoding="utf-8")
    for needle in ("approve_and_run", "execute_tool", "list_pending", "set_permission"):
        assert needle in text, needle
    assert "19_Tools_Platform.py" in (ROOT / "app.py").read_text(encoding="utf-8")
    assert "19_Tools_Platform.py" in (ROOT / "pages" / "16_Apps_Tools.py").read_text(encoding="utf-8")
