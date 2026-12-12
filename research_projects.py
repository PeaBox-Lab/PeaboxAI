"""Research Projects (v7.17.0).

Persistent, project-scoped research built on the existing v7.10 run store
(``research_runs_v710``) and the v7.11 passage store
(``research_passages_v711``, previously never written). Adds source-quality
scoring, evidence maps, gap-driven follow-up queries, and one-click promotion
of a finished project into Workspace Knowledge.

The ``project_id`` column on ``research_runs_v710`` is added by a
pragma-checked guard in :func:`_ensure_schema` rather than a migration ALTER,
so re-runs and partially-migrated databases are safe.
"""
from __future__ import annotations

import json
import re
from datetime import datetime
from urllib.parse import urlparse

from research_intelligence import claim_map, evidence_gaps
from storage import connect, now

VALID_STATUSES = ("active", "completed", "archived")

_RUNS_DDL = """CREATE TABLE IF NOT EXISTS research_runs_v710(
 id INTEGER PRIMARY KEY AUTOINCREMENT, workspace_id INTEGER NOT NULL,
 query TEXT NOT NULL, source TEXT NOT NULL, report TEXT,
 sources_json TEXT NOT NULL DEFAULT '[]', created_at TEXT NOT NULL)"""

_PROJECTS_DDL = """CREATE TABLE IF NOT EXISTS research_projects_v717(
 id INTEGER PRIMARY KEY AUTOINCREMENT, workspace_id INTEGER NOT NULL,
 title TEXT NOT NULL, question TEXT NOT NULL,
 status TEXT NOT NULL DEFAULT 'active', created_at TEXT NOT NULL, updated_at TEXT NOT NULL)"""


def _ensure_schema():
    with connect() as c:
        c.execute(_RUNS_DDL)
        c.execute(_PROJECTS_DDL)
        c.execute("""CREATE TABLE IF NOT EXISTS research_passages_v711(
            id INTEGER PRIMARY KEY AUTOINCREMENT, research_run_id INTEGER,
            source_no INTEGER, title TEXT, url TEXT, passage TEXT, created_at TEXT)""")
        cols = {r[1] for r in c.execute("PRAGMA table_info(research_runs_v710)")}
        if "project_id" not in cols:
            c.execute("ALTER TABLE research_runs_v710 ADD COLUMN project_id INTEGER")
        c.execute("CREATE INDEX IF NOT EXISTS idx_research_runs_v710_project ON research_runs_v710(project_id, id)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_research_passages_v711_run ON research_passages_v711(research_run_id, source_no)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_research_projects_v717_ws ON research_projects_v717(workspace_id, status, updated_at)")


# ---------------------------------------------------------------------------
# Source quality scoring (deterministic, offline)
# ---------------------------------------------------------------------------

def _terms(text):
    return set(re.findall(r"[a-z0-9]{3,}", (text or "").lower()))


def score_source(query, item):
    """Score one source 0-100: relevance 40, authority 25, completeness 25, recency 10."""
    item = item or {}
    title = item.get("title") or ""
    content = item.get("content") or item.get("text") or ""
    url = item.get("url") or ""

    q_terms = _terms(query)
    relevance = (len(q_terms & _terms(title + " " + content)) / len(q_terms) * 40.0) if q_terms else 0.0

    host = (urlparse(url).hostname or "").lower() if url else ""
    authority = 4.0
    if host:
        authority = 10.0
        if url.lower().startswith("https://"):
            authority += 4.0
        if host.endswith((".gov", ".edu", ".mil")) or ".ac." in host or host.startswith("www.gov."):
            authority += 11.0
        elif "wikipedia.org" in host:
            authority += 8.0
        authority = min(authority, 25.0)

    length = len(content)
    if length >= 3000:
        completeness = 20.0
    elif length >= 1500:
        completeness = 16.0
    elif length >= 700:
        completeness = 11.0
    elif length >= 250:
        completeness = 6.0
    else:
        completeness = length / 250.0 * 6.0 if length else 0.0
    if title.strip():
        completeness += 3.0
    if url:
        completeness += 2.0
    completeness = min(completeness, 25.0)

    years = [int(y) for y in re.findall(r"\b(19\d\d|20\d\d)\b", item.get("published_date") or "")]
    current = datetime.now().year
    if not years:
        recency = 3.0
    else:
        newest = max(years)
        recency = 10.0 if newest >= current - 1 else 7.0 if newest >= current - 3 else 4.0 if newest >= current - 6 else 2.0

    total = min(100.0, relevance + authority + completeness + recency)
    tier = "high" if total >= 65 else "medium" if total >= 40 else "low"
    return {
        "score": round(total, 1),
        "tier": tier,
        "components": {
            "relevance": round(relevance, 1),
            "authority": round(authority, 1),
            "completeness": round(completeness, 1),
            "recency": round(recency, 1),
        },
    }


def score_sources(query, results):
    out = []
    for i, item in enumerate(results or [], 1):
        quality = score_source(query, item)
        out.append({
            "source_no": i,
            "title": item.get("title") or "Untitled",
            "url": item.get("url") or "",
            "published_date": item.get("published_date") or "",
            "score": quality["score"],
            "tier": quality["tier"],
            "components": quality["components"],
        })
    return out


def evidence_map(query, results, report):
    """Sources with quality, claim support, gaps and coverage for one run."""
    results = list(results or [])
    claims = claim_map(report or "", len(results))
    supported = sum(1 for c in claims if c["supported"])
    scored = score_sources(query, results)
    return {
        "sources": scored,
        "claims": claims,
        "gaps": evidence_gaps(query, results),
        "coverage": {
            "sources_count": len(results),
            "claims_total": len(claims),
            "claims_supported": supported,
            "support_ratio": round(supported / len(claims), 3) if claims else 0.0,
            "avg_source_quality": round(sum(s["score"] for s in scored) / len(scored), 1) if scored else 0.0,
            "high_quality_sources": sum(1 for s in scored if s["tier"] == "high"),
        },
    }


def follow_up_queries(question, gaps, max_queries=3):
    """Targeted follow-up queries, one per evidence gap term/phrase."""
    out, seen = [], set()
    base = re.sub(r"\s+", " ", (question or "").strip())
    for gap in gaps or []:
        gap = re.sub(r"\s+", " ", (gap or "").strip())
        if not gap or not base:
            continue
        candidate = f"{base} {gap}".strip()
        key = candidate.lower()
        if key not in seen:
            seen.add(key)
            out.append(candidate)
        if len(out) >= max_queries:
            break
    return out


# ---------------------------------------------------------------------------
# Project CRUD + run persistence
# ---------------------------------------------------------------------------

def create_project(workspace_id, question, title=""):
    _ensure_schema()
    question = (question or "").strip()
    if not question:
        raise ValueError("A research question is required.")
    clean_title = (title or "").strip() or question[:70]
    stamp = now()
    with connect() as c:
        cur = c.execute(
            "INSERT INTO research_projects_v717(workspace_id,title,question,status,created_at,updated_at) VALUES(?,?,?,'active',?,?)",
            (workspace_id, clean_title, question, stamp, stamp),
        )
        return cur.lastrowid


def list_projects(workspace_id=None):
    _ensure_schema()
    with connect() as c:
        if workspace_id is None:
            rows = c.execute("SELECT * FROM research_projects_v717 ORDER BY updated_at DESC, id DESC").fetchall()
        else:
            rows = c.execute(
                "SELECT * FROM research_projects_v717 WHERE workspace_id=? ORDER BY updated_at DESC, id DESC",
                (workspace_id,),
            ).fetchall()
    return [dict(r) for r in rows]


def get_project(project_id):
    _ensure_schema()
    with connect() as c:
        row = c.execute("SELECT * FROM research_projects_v717 WHERE id=?", (project_id,)).fetchone()
    return dict(row) if row else None


def set_project_status(project_id, status):
    if status not in VALID_STATUSES:
        raise ValueError(f"Status must be one of {VALID_STATUSES}.")
    _ensure_schema()
    with connect() as c:
        c.execute("UPDATE research_projects_v717 SET status=?, updated_at=? WHERE id=?",
                  (status, now(), project_id))


def save_project_run(project_id, workspace_id, query, source, report, results):
    """Persist a run under a project and write its passages (v7.11 store)."""
    _ensure_schema()
    results = list(results or [])
    stamp = now()
    with connect() as c:
        cur = c.execute(
            "INSERT INTO research_runs_v710(workspace_id,query,source,report,sources_json,created_at,project_id) VALUES(?,?,?,?,?,?,?)",
            (workspace_id, query, source, report, json.dumps(results), stamp, project_id),
        )
        run_id = cur.lastrowid
        for i, item in enumerate(results, 1):
            c.execute(
                "INSERT INTO research_passages_v711(research_run_id,source_no,title,url,passage,created_at) VALUES(?,?,?,?,?,?)",
                (run_id, i, item.get("title") or "", item.get("url") or "",
                 (item.get("content") or item.get("text") or "")[:8000], stamp),
            )
        if project_id:
            c.execute("UPDATE research_projects_v717 SET updated_at=? WHERE id=?", (stamp, project_id))
    return run_id


def list_project_runs(project_id):
    _ensure_schema()
    with connect() as c:
        rows = c.execute(
            "SELECT * FROM research_runs_v710 WHERE project_id=? ORDER BY id", (project_id,)
        ).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        try:
            d["sources"] = json.loads(d.pop("sources_json") or "[]")
        except (TypeError, ValueError):
            d["sources"] = []
        out.append(d)
    return out


def list_run_passages(run_id):
    _ensure_schema()
    with connect() as c:
        rows = c.execute(
            "SELECT * FROM research_passages_v711 WHERE research_run_id=? ORDER BY source_no", (run_id,)
        ).fetchall()
    return [dict(r) for r in rows]


def project_summary(project_id):
    project = get_project(project_id)
    runs = list_project_runs(project_id)
    latest = runs[-1] if runs else None
    ev = evidence_map(latest["query"], latest["sources"], latest.get("report")) if latest else None
    unique_urls = {s.get("url") for r in runs for s in r["sources"] if s.get("url")}
    titled = sum(len(r["sources"]) for r in runs)
    return {
        "project": project,
        "runs": len(runs),
        "latest_run_id": latest["id"] if latest else None,
        "sources_in_latest": len(latest["sources"]) if latest else 0,
        "sources_total": titled,
        "unique_source_urls": len(unique_urls),
        "gaps": ev["gaps"] if ev else [],
        "coverage": ev["coverage"] if ev else None,
    }


def delete_project(project_id):
    """Hard-delete a project, its runs and passages. Prefer archiving."""
    _ensure_schema()
    with connect() as c:
        run_ids = [r[0] for r in c.execute(
            "SELECT id FROM research_runs_v710 WHERE project_id=?", (project_id,))]
        for rid in run_ids:
            c.execute("DELETE FROM research_passages_v711 WHERE research_run_id=?", (rid,))
        c.execute("DELETE FROM research_runs_v710 WHERE project_id=?", (project_id,))
        c.execute("DELETE FROM research_projects_v717 WHERE id=?", (project_id,))


# ---------------------------------------------------------------------------
# Collection + synthesis orchestration (shared by Research Projects page;
# the classic Research page keeps its own inline flow for compatibility)
# ---------------------------------------------------------------------------

def collect_results(query, source="Auto", limit=5, depth="Balanced", tavily_key="",
                    brave_key="", searxng_url="", manual_text="", urls=None,
                    visible=False, timeout_s=15):
    """Collect + rerank sources for a query. Returns (chosen_source, results)."""
    from browser_research import LocalBrowserResearch
    from research import dedupe, manual_sources, search_brave, search_searxng, search_tavily
    from research_intelligence import rerank

    chosen = source
    if source == "Auto":
        chosen = "Tavily" if tavily_key else "Local Browser"
    if chosen == "Tavily":
        results = search_tavily(tavily_key, query, max_results=limit)
    elif chosen == "Brave Search":
        results = search_brave(brave_key, query, max_results=limit)
    elif chosen == "SearXNG":
        results = search_searxng(searxng_url, query, max_results=limit)
    elif chosen == "Manual / Knowledge":
        results = manual_sources(manual_text or "")
    else:
        direct = [u.strip() for u in urls if u and u.strip()] if urls else None
        fetched = LocalBrowserResearch(
            headless=not visible, timeout_ms=int(timeout_s) * 1000, page_limit=limit
        ).research(query, depth, direct)
        results = [{"title": x.title, "url": x.url, "content": x.text,
                    "published_date": x.retrieved_at} for x in fetched]
    return chosen, rerank(query, dedupe(results))[:limit]


def synthesize_report(provider, model, settings, api_key, query, results, depth="Balanced"):
    from providers import chat
    from research import report_prompt

    answer = chat(provider, model, [{"role": "user", "content": report_prompt(query, results, depth)}],
                  [], settings, api_key)
    if not isinstance(answer, str):
        answer = "".join(str(x) for x in answer)
    return answer


def run_research(project_id, workspace_id, query, provider, model, settings, api_key,
                 source="Auto", limit=5, depth="Balanced", **collect_kwargs):
    """Collect → synthesise → persist as a project run. Returns (run_id, evidence)."""
    chosen, results = collect_results(query, source=source, limit=limit, depth=depth, **collect_kwargs)
    if not results:
        raise ValueError("No usable sources were collected.")
    report = synthesize_report(provider, model, settings, api_key, query, results, depth)
    run_id = save_project_run(project_id, workspace_id, query, chosen, report, results)
    return run_id, evidence_map(query, results, report)


# ---------------------------------------------------------------------------
# Promotion to Workspace Knowledge + export
# ---------------------------------------------------------------------------

def _has_table(c, name):
    return c.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)
    ).fetchone() is not None


def project_markdown(project_id):
    project = get_project(project_id)
    if not project:
        raise ValueError("Research project not found.")
    runs = list_project_runs(project_id)
    lines = [
        f"# Research project: {project['title']}",
        "",
        f"- Project question: {project['question']}",
        f"- Status: {project['status']}",
        f"- Runs: {len(runs)}",
        "",
    ]
    for idx, run in enumerate(runs, 1):
        ev = evidence_map(run["query"], run["sources"], run.get("report"))
        lines += [
            f"## Run {idx} ({run['created_at']}) — {run['query']}",
            "",
            f"Source backend: {run['source']}",
            "",
            run.get("report") or "(no report)",
            "",
            "### Sources",
            "",
        ]
        for s in ev["sources"]:
            lines.append(
                f"- [{s['source_no']}] {s['title']} — quality {s['tier']} ({s['score']})"
                + (f" — {s['url']}" if s["url"] else "")
            )
        lines += ["", "### Evidence summary", ""]
        cov = ev["coverage"]
        lines.append(
            f"- Claims supported: {cov['claims_supported']}/{cov['claims_total']} "
            f"({cov['support_ratio']:.0%}); average source quality {cov['avg_source_quality']}; "
            f"high-quality sources: {cov['high_quality_sources']}"
        )
        lines.append("- Evidence gaps: " + (", ".join(ev["gaps"]) if ev["gaps"] else "none detected"))
        lines.append("")
    return "\n".join(lines)


def promote_project_to_knowledge(project_id, workspace_id=None):
    """Insert the composed project document into Workspace Knowledge."""
    project = get_project(project_id)
    if not project:
        raise ValueError("Research project not found.")
    wid = workspace_id if workspace_id is not None else project["workspace_id"]
    content = project_markdown(project_id)
    _ensure_schema()
    with connect() as c:
        cur = c.execute(
            "INSERT INTO knowledge(workspace_id,name,content) VALUES(?,?,?)",
            (wid, f"Research project: {project['title']}", content),
        )
        knowledge_id = cur.lastrowid
        if _has_table(c, "knowledge_source_metadata_v715"):
            c.execute(
                """INSERT INTO knowledge_source_metadata_v715
                   (knowledge_id,source_type,source_uri,tags_json,updated_at) VALUES(?,?,?,?,?)
                   ON CONFLICT(knowledge_id) DO UPDATE SET source_type=excluded.source_type,
                   source_uri=excluded.source_uri,tags_json=excluded.tags_json,updated_at=excluded.updated_at""",
                (knowledge_id, "research-project", f"peabox://research-project/{project_id}",
                 json.dumps(["research", "v7.17"]), now()),
            )
    return knowledge_id
