from navigation import render_sidebar
import json, streamlit as st
from reliability import migrate
from storage import init_db, init_v7, rows
from tool_plugins import list_plugins, set_plugin_enabled
from tool_registry import (
    PERMISSIONS, approve_and_run, deny_tool, effective_permission, execute_tool,
    get_registry, list_audit, list_pending, reset_registry, set_permission,
)

st.set_page_config(page_title="Tools Platform | PeaBox", page_icon="🧰", layout="wide")
init_db(); init_v7(); migrate()
render_sidebar("Tools Platform")
st.title("Tools Platform")
st.caption("Typed tools with JSON-Schema arguments, per-workspace permissions (allow / ask / deny), approval queue, sandbox execution for plugins, and a complete audit trail. Low-risk tools run immediately; medium/high-risk tools wait for approval unless your workspace explicitly allows them.")

workspaces = rows("SELECT * FROM workspaces ORDER BY name") or [{"id": 1, "name": "General"}]
wid = st.selectbox("Workspace", [w["id"] for w in workspaces],
                   format_func=lambda x: next(w["name"] for w in workspaces if w["id"] == x))
registry = get_registry()

tab_registry, tab_run, tab_pending, tab_audit, tab_plugins = st.tabs(
    ["Tool registry", "Run a tool", "Approvals", "Audit log", "Plugins"])

with tab_registry:
    st.dataframe(
        [{"tool": s.name, "risk": s.risk, "execution": s.execution, "origin": s.origin,
          "permission": effective_permission(wid, s), "description": s.description}
         for s in registry.list()],
        use_container_width=True, hide_index=True)
    st.subheader("Workspace permissions")
    st.caption("Defaults: low risk = allow, medium/high = ask (approval required). Overrides apply to this workspace only.")
    for spec in registry.list():
        col_tool, col_perm = st.columns([3, 2])
        col_tool.write(f"**{spec.name}** ({spec.risk})")
        current = effective_permission(wid, spec)
        chosen = col_perm.selectbox("Permission", list(PERMISSIONS),
                                    index=list(PERMISSIONS).index(current), key=f"perm-{spec.name}")
        if chosen != current and col_perm.button("Save", key=f"perm-save-{spec.name}"):
            set_permission(wid, spec.name, chosen)
            st.toast(f"{spec.name} permission set to {chosen}.")
            st.rerun()

with tab_run:
    tool_name = st.selectbox("Tool", registry.names()) if len(registry) else None
    if tool_name:
        spec = registry.get(tool_name)
        st.caption(f"{spec.description} · risk {spec.risk} · {spec.execution} · permission: {effective_permission(wid, spec)}")
        st.json(spec.parameters)
        args_text = st.text_area("Arguments (JSON)", value="{}", height=140, key="tool_args")
        if st.button("Run tool", type="primary"):
            try:
                arguments = json.loads(args_text or "{}")
            except ValueError as exc:
                st.error(f"Arguments are not valid JSON: {exc}")
                st.stop()
            outcome = execute_tool(tool_name, arguments, workspace_id=wid, caller="tools-page")
            if outcome["status"] == "pending":
                st.warning(f"Approval required — queued as audit #{outcome['audit_id']}. Approve it in the Approvals tab.")
            elif outcome["status"] == "completed":
                st.success(f"Completed (audit #{outcome['audit_id']}).")
                st.json(outcome["result"])
            else:
                st.error(f"{outcome['status']}: {outcome.get('error')} (audit #{outcome['audit_id']})")
    else:
        st.info("No tools registered. Build the default registry or add a plugin.")

with tab_pending:
    pending = list_pending(wid)
    if not pending:
        st.success("No pending approvals for this workspace.")
    for row_ in pending:
        with st.expander(f"#{row_['id']} · {row_['tool_name']} · {row_['risk']} · by {row_['caller'] or '—'} · {row_['created_at']}"):
            st.json(json.loads(row_["arguments_json"] or "{}"))
            col_a, col_d = st.columns(2)
            if col_a.button("Approve & run", key=f"approve-{row_['id']}", type="primary"):
                outcome = approve_and_run(row_["id"], decided_by="tools-page")
                if outcome["status"] == "completed":
                    st.success("Ran after approval.")
                    st.json(outcome["result"])
                else:
                    st.error(f"{outcome['status']}: {outcome.get('error')}")
                st.rerun()
            if col_d.button("Deny", key=f"deny-{row_['id']}"):
                deny_tool(row_["id"])
                st.toast("Denied.")
                st.rerun()

with tab_audit:
    audit = list_audit(wid, 100)
    if audit:
        st.dataframe(audit, use_container_width=True, hide_index=True)
    else:
        st.info("No tool calls recorded for this workspace yet.")

with tab_plugins:
    st.caption("Plugins are .py files in tools/plugins/ exposing register(registry). Plugin tools always run in the sandbox subprocess. Reloading rebuilds the registry for this server process.")
    plugins = list_plugins()
    for plugin in plugins:
        col_name, col_state, col_btn = st.columns([3, 2, 2])
        col_name.write(f"**{plugin['name']}** — {plugin['status']}" + (f" · {plugin['error']}" if plugin["error"] else ""))
        col_state.write("enabled" if plugin["enabled"] else "disabled")
        if col_btn.button("Disable" if plugin["enabled"] else "Enable", key=f"plugin-toggle-{plugin['name']}"):
            set_plugin_enabled(plugin["name"], not plugin["enabled"])
            st.rerun()
    if st.button("Reload plugins", type="primary"):
        fresh = reset_registry()  # rebuilds built-ins and re-loads enabled plugins
        st.success(f"Registry rebuilt: {len(fresh)} tool(s).")
        st.rerun()
    plugin_tools = [s.name for s in registry.list() if s.origin.startswith("plugin:")]
    st.caption("Tools from plugins: " + (", ".join(plugin_tools) if plugin_tools else "none"))
