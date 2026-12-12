from navigation import render_sidebar
import json, keyring, streamlit as st
from providers import PROVIDER_PRESETS
from research_projects import (
    create_project, delete_project, evidence_map, follow_up_queries,
    get_project, list_project_runs, list_projects, project_markdown,
    project_summary, promote_project_to_knowledge, run_research,
    set_project_status, VALID_STATUSES,
)
from reliability import migrate
from storage import init_db, init_v7, load_config, rows

st.set_page_config(page_title="Research Projects | PeaBox", page_icon="🗂️", layout="wide")
init_db(); init_v7(); migrate()
render_sidebar("Research Projects")
st.title("Research Projects")
st.caption("Persistent research sessions: runs, evidence maps and follow-up questions stay attached to a project, and a finished project promotes into Workspace Knowledge in one click.")

config = load_config()
enabled = [p for p in PROVIDER_PRESETS if config.get("providers", {}).get(p, {}).get("enabled", True)]
workspaces = rows("SELECT * FROM workspaces ORDER BY name") or [{"id": 1, "name": "General"}]
wid = st.selectbox("Workspace", [w["id"] for w in workspaces],
                   format_func=lambda x: next(w["name"] for w in workspaces if w["id"] == x))

with st.expander("New research project"):
    new_question = st.text_area("Project question", placeholder="What should this project investigate?")
    new_title = st.text_input("Title (optional — defaults to the question)")
    if st.button("Create project", type="primary", disabled=not new_question.strip()):
        pid = create_project(wid, new_question, new_title)
        st.session_state["proj_selected"] = pid
        st.toast("Project created.")
        st.rerun()

projects = list_projects(wid)
if not projects:
    st.info("No research projects in this workspace yet. Create one above, then run research inside it — every run, source passage and evidence gap is kept with the project.")
    st.stop()

selected_id = st.session_state.get("proj_selected")
ids = [p["id"] for p in projects]
default_idx = ids.index(selected_id) if selected_id in ids else 0
project_id = st.selectbox("Project", ids, index=default_idx,
                          format_func=lambda pid: next(p["title"] for p in projects if p["id"] == pid))
project = get_project(project_id)
summary = project_summary(project_id)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Runs", summary["runs"])
m2.metric("Sources (latest run)", summary["sources_in_latest"])
m3.metric("Unique source URLs", summary["unique_source_urls"])
cov = summary["coverage"] or {}
m4.metric("Claim support (latest)", f"{cov['support_ratio']:.0%}" if cov else "—")
st.caption(f"Status: {project['status']} · Question: {project['question']}")

status_col, _ = st.columns([2, 4])
new_status = status_col.selectbox("Project status", list(VALID_STATUSES),
                                  index=list(VALID_STATUSES).index(project["status"]))
if status_col.button("Save status", disabled=new_status == project["status"]):
    set_project_status(project_id, new_status)
    st.toast("Status saved.")
    st.rerun()


def available_sources():
    tkey = keyring.get_password("PeaBoxStreamlitLLM", "Tavily") or ""
    bkey = keyring.get_password("PeaBoxStreamlitLLM", "Brave") or ""
    searx = config.get("research", {}).get("searxng_url", "")
    sources = ["Auto", "Local Browser", "Direct URLs", "Manual / Knowledge"]
    if tkey:
        sources.append("Tavily")
    if bkey:
        sources.append("Brave Search")
    if searx:
        sources.append("SearXNG")
    return sources, tkey, bkey, searx


def do_research(query, settings):
    provider = settings["provider"]
    pcfg = dict(config.get("providers", {}).get(provider, {}))
    if provider != "SSH Ollama":
        pcfg.setdefault("base_url", PROVIDER_PRESETS[provider].get("base_url", ""))
    _, tkey, bkey, searx = available_sources()
    run_id, ev = run_research(
        project_id, wid, query, provider, settings["model"], pcfg,
        keyring.get_password("PeaBoxStreamlitLLM", provider) or "",
        source=settings["source"], limit=settings["limit"], depth=settings["depth"],
        tavily_key=tkey, brave_key=bkey, searxng_url=searx,
        manual_text=settings.get("manual", ""), urls=settings.get("urls"),
    )
    st.session_state["proj_last_run"] = run_id
    return run_id, ev


def show_evidence(ev):
    c = ev["coverage"]
    e1, e2, e3 = st.columns(3)
    e1.metric("Claims supported", f"{c['claims_supported']}/{c['claims_total']}")
    e2.metric("Avg source quality", c["avg_source_quality"])
    e3.metric("High-quality sources", c["high_quality_sources"])
    st.write("**Evidence gaps:**", ev["gaps"] or "none detected")
    st.dataframe(
        [{"no": s["source_no"], "title": s["title"], "quality": s["tier"], "score": s["score"],
          "url": s["url"], "components": json.dumps(s["components"])} for s in ev["sources"]],
        use_container_width=True, hide_index=True)
    if ev["claims"]:
        st.dataframe(ev["claims"], use_container_width=True, hide_index=True)


tab_run, tab_evidence, tab_follow, tab_promote = st.tabs(
    ["Research in project", "Evidence map", "Follow-ups", "Promote & export"])

with tab_run:
    if not enabled:
        st.warning("No provider enabled. Configure one in Settings & API Vault to run synthesis — you can still browse evidence and promote below.")
    sources, *_ = available_sources()
    a, b, c = st.columns(3)
    source = a.selectbox("Research source", sources, key="proj_source")
    depth = b.selectbox("Depth", ["Quick", "Balanced", "Deep"], index=1, key="proj_depth")
    limit = c.slider("Maximum sources", 1, 10, 5, key="proj_limit")
    query = st.text_area("Research question", value=project["question"], height=80, key="proj_query")
    manual = ""
    urls = None
    if source == "Direct URLs":
        urls = st.text_area("URLs, one per line", key="proj_urls")
    elif source == "Manual / Knowledge":
        manual = st.text_area("Paste source text; separate sources with ---", height=140, key="proj_manual")
    provider = st.selectbox("Synthesis provider", enabled, key="proj_provider") if enabled else None
    model = st.text_input("Synthesis model",
                          dict(config.get("providers", {}).get(provider or "", {})).get("default_model", ""),
                          key="proj_model")
    if st.button("Research and save to project", type="primary", disabled=not enabled or not query.strip()):
        settings = {"source": source, "depth": depth, "limit": limit, "provider": provider,
                    "model": model, "manual": manual if source == "Manual / Knowledge" else "",
                    "urls": [u.strip() for u in (urls or "").splitlines() if u.strip()] if source == "Direct URLs" else None}
        st.session_state["proj_settings"] = settings
        try:
            with st.spinner("Collecting sources and synthesising..."):
                run_id, ev = do_research(query.strip(), settings)
            st.success(f"Saved as run #{run_id} in this project.")
            show_evidence(ev)
            st.rerun()
        except Exception as exc:
            st.error(f"Research failed: {exc}")
    elif st.session_state.get("proj_last_run"):
        runs_now = list_project_runs(project_id)
        last = next((r for r in runs_now if r["id"] == st.session_state["proj_last_run"]), None)
        if last:
            st.subheader("Latest run report")
            st.markdown(last.get("report") or "")
            show_evidence(evidence_map(last["query"], last["sources"], last.get("report")))

with tab_evidence:
    runs = list_project_runs(project_id)
    if not runs:
        st.info("No runs yet. Use the first tab to run research in this project.")
    else:
        run_id = st.selectbox("Run", [r["id"] for r in runs][::-1],
                              format_func=lambda rid: next(
                                  f"#{r['id']} · {r['created_at']} · {r['query'][:70]}" for r in runs if r["id"] == rid))
        run = next(r for r in runs if r["id"] == run_id)
        st.markdown(run.get("report") or "(no report)")
        show_evidence(evidence_map(run["query"], run["sources"], run.get("report")))
        st.subheader("Sources")
        for i, s in enumerate(run["sources"], 1):
            with st.expander(f"{i}. {s.get('title', 'Source')}"):
                if s.get("url"):
                    st.link_button("Open source", s["url"])
                st.write((s.get("content") or "")[:3000])

with tab_follow:
    runs = list_project_runs(project_id)
    latest = runs[-1] if runs else None
    if not latest:
        st.info("Run research first — follow-up questions are generated from its evidence gaps.")
    else:
        ev = evidence_map(latest["query"], latest["sources"], latest.get("report"))
        followups = follow_up_queries(latest["query"], ev["gaps"])
        if not followups:
            st.success("No evidence gaps detected in the latest run — nothing to follow up.")
        else:
            st.write("Targeted follow-ups from the latest run's evidence gaps:")
            settings = st.session_state.get("proj_settings") or {
                "source": "Auto", "depth": "Balanced", "limit": 5,
                "provider": enabled[0] if enabled else None,
                "model": dict(config.get("providers", {}).get(enabled[0], {})).get("default_model", "") if enabled else "",
                "manual": "", "urls": None,
            }
            for i, fq in enumerate(followups):
                col_q, col_b = st.columns([4, 1])
                col_q.write(f"{i + 1}. {fq}")
                if col_b.button("Research", key=f"follow-{i}", disabled=not enabled):
                    try:
                        with st.spinner("Running follow-up research..."):
                            run_id, _ev = do_research(fq, settings)
                        st.success(f"Follow-up saved as run #{run_id}.")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Follow-up failed: {exc}")
            st.caption("Follow-ups run with the source/provider settings from the last research run (defaults: Auto). Manual-source gaps reuse the pasted text.")

with tab_promote:
    st.write("Promote this project — all runs, reports, scored sources and evidence summaries — into Workspace Knowledge as one document.")
    if st.button("Promote to Knowledge", type="primary", disabled=summary["runs"] == 0):
        kid = promote_project_to_knowledge(project_id, wid)
        st.success(f"Promoted to Workspace Knowledge (document #{kid}). It is now retrievable in Chat.")
    st.download_button("Export project Markdown", project_markdown(project_id),
                       file_name=f"research-project-{project_id}.md", use_container_width=True,
                       disabled=summary["runs"] == 0)
    st.divider()
    confirm = st.checkbox("I understand this permanently deletes the project, its runs and passages.")
    if st.button("Delete project", disabled=not confirm):
        delete_project(project_id)
        st.session_state.pop("proj_selected", None)
        st.toast("Project deleted.")
        st.rerun()
