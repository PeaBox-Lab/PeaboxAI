"""Knowledge indexing jobs (v7.18.0).

Background (in-process thread) execution of the operations that used to block
the Knowledge page: FTS5 rebuilds, catalog refreshes and embedding indexing.
Jobs are persisted in ``knowledge_index_jobs_v718`` so their outcome is
auditable from the UI; a job left ``running`` by an app shutdown is failed by
:func:`recover_stale_jobs` instead of spinning forever in the UI.

Embeddings need a provider call: the API key is passed to the worker in
memory only and is never written to the job table.
"""
from __future__ import annotations

import json
import threading
from datetime import datetime, timedelta

from knowledge_intelligence import fingerprint
from storage import connect, now

JOB_KINDS = ("fts-rebuild", "catalog-refresh", "embed-index")

_JOBS_DDL = """CREATE TABLE IF NOT EXISTS knowledge_index_jobs_v718(
 id INTEGER PRIMARY KEY AUTOINCREMENT, workspace_id INTEGER NOT NULL,
 kind TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'queued',
 detail_json TEXT NOT NULL DEFAULT '{}', error TEXT,
 created_at TEXT NOT NULL, started_at TEXT, finished_at TEXT)"""

_CATALOG_DDL = """CREATE TABLE IF NOT EXISTS knowledge_catalog_v712(
 id INTEGER PRIMARY KEY AUTOINCREMENT, knowledge_id INTEGER UNIQUE NOT NULL,
 workspace_id INTEGER NOT NULL, content_hash TEXT NOT NULL,
 status TEXT NOT NULL DEFAULT 'indexed', indexed_at TEXT, error_message TEXT,
 created_at TEXT NOT NULL, updated_at TEXT NOT NULL)"""


def _ensure_schema():
    with connect() as c:
        c.execute(_JOBS_DDL)
        c.execute(_CATALOG_DDL)
        c.execute("CREATE INDEX IF NOT EXISTS idx_knowledge_index_jobs_v718_ws ON knowledge_index_jobs_v718(workspace_id, id)")


def _table_exists(c, name):
    return c.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)
    ).fetchone() is not None


def enqueue_job(workspace_id, kind, detail=None):
    if kind not in JOB_KINDS:
        raise ValueError(f"Job kind must be one of {JOB_KINDS}.")
    _ensure_schema()
    with connect() as c:
        cur = c.execute(
            "INSERT INTO knowledge_index_jobs_v718(workspace_id,kind,status,detail_json,created_at) VALUES(?,?, 'queued', ?, ?)",
            (workspace_id, kind, json.dumps(detail or {}), now()),
        )
        return cur.lastrowid


def get_job(job_id):
    _ensure_schema()
    with connect() as c:
        row = c.execute("SELECT * FROM knowledge_index_jobs_v718 WHERE id=?", (job_id,)).fetchone()
    return dict(row) if row else None


def list_jobs(workspace_id=None, limit=20):
    _ensure_schema()
    recover_stale_jobs()
    with connect() as c:
        if workspace_id is None:
            rows = c.execute(
                "SELECT * FROM knowledge_index_jobs_v718 ORDER BY id DESC LIMIT ?", (int(limit),)
            ).fetchall()
        else:
            rows = c.execute(
                "SELECT * FROM knowledge_index_jobs_v718 WHERE workspace_id=? ORDER BY id DESC LIMIT ?",
                (workspace_id, int(limit)),
            ).fetchall()
    return [dict(r) for r in rows]


def _parse_ts(value):
    try:
        return datetime.fromisoformat(value)
    except (TypeError, ValueError):
        return None


def recover_stale_jobs(stale_after_seconds=900):
    """Fail jobs stuck in running/queued past the threshold (app restarts)."""
    _ensure_schema()
    cutoff = datetime.now() - timedelta(seconds=stale_after_seconds)
    recovered = 0
    with connect() as c:
        rows = c.execute(
            "SELECT id,status,started_at,created_at FROM knowledge_index_jobs_v718 WHERE status IN ('running','queued')"
        ).fetchall()
        for r in rows:
            age_ref = _parse_ts(r["started_at"] or r["created_at"])
            if age_ref is not None and age_ref < cutoff:
                c.execute(
                    "UPDATE knowledge_index_jobs_v718 SET status='failed', error=?, finished_at=? WHERE id=?",
                    ("interrupted: app restarted before job completed", now(), r["id"]),
                )
                recovered += 1
    return recovered


def wait_for_job(job_id, timeout=60, poll=0.25):
    """Poll until a job reaches a terminal state (used by tests/diagnostics)."""
    import time

    deadline = time.time() + timeout
    while time.time() < deadline:
        job = get_job(job_id)
        if job and job["status"] in ("completed", "failed"):
            return job
        time.sleep(poll)
    return get_job(job_id)


def refresh_catalog(workspace_id):
    """(Re)index every document of a workspace into the catalog as 'indexed'.

    Extracted from the Knowledge page's synchronous refresh (v7.15) so it can
    run as a background job. Returns the number of documents refreshed.
    """
    _ensure_schema()
    stamp = now()
    with connect() as c:
        docs = [dict(r) for r in c.execute(
            "SELECT id,content FROM knowledge WHERE workspace_id=? ORDER BY id", (workspace_id,)
        ).fetchall()]
        log_table = _table_exists(c, "knowledge_workflow_log_v715")
        for doc in docs:
            c.execute(
                """INSERT INTO knowledge_catalog_v712
                   (knowledge_id,workspace_id,content_hash,status,indexed_at,created_at,updated_at)
                   VALUES(?,?,?,?,?,?,?)
                   ON CONFLICT(knowledge_id) DO UPDATE SET
                    content_hash=excluded.content_hash,status='indexed',
                    indexed_at=excluded.indexed_at,error_message=NULL,updated_at=excluded.updated_at""",
                (doc["id"], workspace_id, fingerprint(doc.get("content") or ""), "indexed", stamp, stamp, stamp),
            )
            if log_table:
                c.execute(
                    "INSERT INTO knowledge_workflow_log_v715(workspace_id,knowledge_id,action,details_json,created_at) VALUES(?,?,?,?,?)",
                    (workspace_id, doc["id"], "catalog_refresh", "{}", stamp),
                )
    return len(docs)


def _execute(job, embed_fn=None, api_key=""):
    kind = job["kind"]
    wid = job["workspace_id"]
    detail = json.loads(job.get("detail_json") or "{}")
    if kind == "fts-rebuild":
        from knowledge_v77 import rebuild_workspace

        return {"fts_rebuilt": bool(rebuild_workspace(wid))}
    if kind == "catalog-refresh":
        return {"documents_refreshed": refresh_catalog(wid)}
    if kind == "embed-index":
        from embeddings_v792 import index_workspace

        provider = detail.get("provider", "")
        model = detail.get("model", "")
        base_url = detail.get("base_url", "")
        if embed_fn is None:
            embed_fn = index_workspace
        with connect() as c:
            docs = [dict(r) for r in c.execute(
                "SELECT name,content FROM knowledge WHERE workspace_id=? ORDER BY id", (wid,)
            ).fetchall()]
        count = embed_fn(wid, docs, provider, model, base_url, api_key)
        return {"chunks_indexed": int(count), "provider": provider, "model": model}
    raise ValueError(f"Unknown job kind: {kind}")


def run_job(job_id, embed_fn=None, api_key=""):
    """Execute one job synchronously and record its outcome. Returns the job."""
    _ensure_schema()
    job = get_job(job_id)
    if not job:
        raise ValueError("Index job not found.")
    with connect() as c:
        c.execute(
            "UPDATE knowledge_index_jobs_v718 SET status='running', started_at=? WHERE id=?",
            (now(), job_id),
        )
    try:
        result = _execute(job, embed_fn=embed_fn, api_key=api_key)
    except Exception as exc:  # recorded type/message only; never credentials
        with connect() as c:
            c.execute(
                "UPDATE knowledge_index_jobs_v718 SET status='failed', error=?, finished_at=? WHERE id=?",
                (f"{type(exc).__name__}: {exc}"[:500], now(), job_id),
            )
        return get_job(job_id)
    detail = json.loads(job.get("detail_json") or "{}")
    detail["result"] = result
    with connect() as c:
        c.execute(
            "UPDATE knowledge_index_jobs_v718 SET status='completed', detail_json=?, finished_at=? WHERE id=?",
            (json.dumps(detail), now(), job_id),
        )
    return get_job(job_id)


def start_background_job(workspace_id, kind, detail=None, embed_fn=None, api_key=""):
    """Enqueue and run in a daemon thread; returns the job id immediately."""
    job_id = enqueue_job(workspace_id, kind, detail)
    thread = threading.Thread(
        target=run_job, args=(job_id,),
        kwargs={"embed_fn": embed_fn, "api_key": api_key},
        daemon=True, name=f"peabox-index-job-{job_id}",
    )
    thread.start()
    return job_id
