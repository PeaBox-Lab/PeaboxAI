"""Plugin discovery/loading for the Tool Platform (v8.0.0).

A plugin is a ``.py`` file in ``tools/plugins/`` exposing
``register(registry)`` which registers tools on the given registry.
Plugin tools are always executed in the sandbox subprocess. Load failures
(bad syntax, raising register(), missing entry point) are recorded per
plugin and never crash the host app. Enable/disable state persists in
``tool_plugins_v80``; plugins without a row default to enabled.
"""
from __future__ import annotations

import importlib.util
import itertools
import os
from pathlib import Path

from storage import connect, now

ROOT = Path(__file__).resolve().parent
DEFAULT_PLUGINS_DIR = ROOT / "tools" / "plugins"
_PLUGINS_DDL = """CREATE TABLE IF NOT EXISTS tool_plugins_v80(
 name TEXT PRIMARY KEY, path TEXT, enabled INTEGER NOT NULL DEFAULT 1,
 status TEXT NOT NULL DEFAULT 'discovered', error TEXT, updated_at TEXT NOT NULL)"""
_counter = itertools.count(1)


def _ensure_schema():
    with connect() as c:
        c.execute(_PLUGINS_DDL)


def plugins_dir_from_env():
    override = os.environ.get("PEABOX_PLUGINS_DIR")
    return Path(override) if override else DEFAULT_PLUGINS_DIR


def discover_plugin_files(plugins_dir=None):
    directory = Path(plugins_dir) if plugins_dir else plugins_dir_from_env()
    if not directory.is_dir():
        return []
    return sorted(p for p in directory.glob("*.py") if not p.name.startswith(("_", ".")))


def list_plugins():
    _ensure_schema()
    with connect() as c:
        rows = c.execute("SELECT * FROM tool_plugins_v80 ORDER BY name").fetchall()
    return [dict(r) for r in rows]


def set_plugin_enabled(name, enabled):
    _ensure_schema()
    with connect() as c:
        c.execute(
            """INSERT INTO tool_plugins_v80(name,enabled,updated_at) VALUES(?,?,?)
               ON CONFLICT(name) DO UPDATE SET enabled=excluded.enabled, updated_at=excluded.updated_at""",
            (name, 1 if enabled else 0, now()),
        )


def _enabled_names():
    try:
        _ensure_schema()
        with connect() as c:
            rows = c.execute("SELECT name,enabled FROM tool_plugins_v80").fetchall()
        return {r["name"]: bool(r["enabled"]) for r in rows}
    except Exception:
        return {}


def _record(name, path, status, error=None, enabled=True):
    try:
        _ensure_schema()
        with connect() as c:
            c.execute(
                """INSERT INTO tool_plugins_v80(name,path,enabled,status,error,updated_at) VALUES(?,?,?,?,?,?)
                   ON CONFLICT(name) DO UPDATE SET path=excluded.path,status=excluded.status,
                   error=excluded.error,updated_at=excluded.updated_at""",
                (name, str(path), 1 if enabled else 0, status,
                 (error or "")[:500] or None, now()),
            )
    except Exception:
        pass  # plugin bookkeeping must never break tool execution


def load_plugins(registry, plugins_dir=None, respect_enabled=True):
    """Load every discoverable plugin into ``registry``.

    Returns a report: [{name, status: loaded|disabled|error, error, tools}].
    Newly registered plugin tools are forced to sandbox execution.
    """
    directory = Path(plugins_dir) if plugins_dir else plugins_dir_from_env()
    enabled_map = _enabled_names() if respect_enabled else {}
    report = []
    for path in discover_plugin_files(directory):
        name = path.stem
        if respect_enabled and enabled_map.get(name) is False:
            _record(name, path, "disabled", enabled=False)
            report.append({"name": name, "status": "disabled", "error": None, "tools": []})
            continue
        before = set(registry.names())
        try:
            module_name = f"peabox_plugin_{name}_{next(_counter)}"
            spec = importlib.util.spec_from_file_location(module_name, path)
            if spec is None or spec.loader is None:
                raise ImportError(f"Cannot load plugin module from {path.name}")
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            register = getattr(module, "register", None)
            if not callable(register):
                raise ImportError("Plugin must define register(registry).")
            register(registry)
        except Exception as exc:
            message = f"{type(exc).__name__}: {exc}"[:500]
            _record(name, path, "error", error=message)
            report.append({"name": name, "status": "error", "error": message, "tools": []})
            continue
        added = sorted(set(registry.names()) - before)
        for tool_name in added:
            spec_obj = registry.get(tool_name)
            spec_obj.execution = "sandbox"
            spec_obj.origin = f"plugin:{name}"
        _record(name, path, "loaded")
        report.append({"name": name, "status": "loaded", "error": None, "tools": added})
    return report
