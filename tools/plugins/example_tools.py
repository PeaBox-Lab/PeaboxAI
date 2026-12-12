"""Example PeaBox tool plugin (v8.0.0).

Drop additional ``.py`` files into this directory exposing
``register(registry)`` to extend the Tool Platform at runtime. Plugin tools
always execute in the sandbox subprocess. See help/37_TOOLS_PLATFORM.md.
"""
from __future__ import annotations

import re


def _slugify(args, ctx):
    text = args.get("text") or ""
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return {"slug": slug[: args.get("limit", 80)]}


def _greeting(args, ctx):
    name = (args.get("name") or "there").strip() or "there"
    return {"greeting": f"Hello, {name}! (workspace {ctx.get('workspace_id')})"}


def register(registry):
    from tool_registry import ToolSpec

    registry.register(ToolSpec(
        "slugify", "Convert text to a URL-friendly slug.",
        {"type": "object",
         "properties": {"text": {"type": "string"},
                        "limit": {"type": "integer", "minimum": 1, "maximum": 200}},
         "required": ["text"], "additionalProperties": False},
        risk="low", handler=_slugify))
    registry.register(ToolSpec(
        "greeting", "Return a friendly greeting for a name (example plugin tool).",
        {"type": "object",
         "properties": {"name": {"type": "string"}},
         "required": ["name"], "additionalProperties": False},
        risk="low", handler=_greeting))
