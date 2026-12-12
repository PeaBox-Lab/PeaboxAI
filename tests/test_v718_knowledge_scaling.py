"""v7.18.0 Knowledge Scaling tests (DB-isolated via tmp_path)."""
import pathlib
import sqlite3
from datetime import datetime, timedelta

import pytest

import storage
from knowledge_hybrid import retrieve
from knowledge_indexing import (
    enqueue_job, get_job, recover_stale_jobs, refresh_catalog, run_job,
    start_background_job, wait_for_job,
)
from knowledge_intelligence import fingerprint
from knowledge_v77 import rebuild_workspace, search as fts_search
from knowledge_workflows import (
    document_vectors, duplicate_clusters_with_embeddings,
    embedding_candidate_pairs, list_archived, restore_archived,
)

ROOT = pathlib.Path(__file__).parents[1]


@pytest.fixture()
def tmp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DB_PATH", tmp_path / "test.db")
    storage.init_db()
    storage.init_v7()  # knowledge + workspaces tables
    return tmp_path / "test.db"


def add_doc(name, content, wid=1):
    with storage.connect() as c:
        return c.execute(
            "INSERT INTO knowledge(workspace_id,name,content) VALUES(?,?,?)",
            (wid, name, content),
        ).lastrowid


DOC = "Renewable energy adoption grew as grid capacity expanded with storage."


# --- FTS-first retrieval -------------------------------------------------------

def test_fts_first_skips_keyword_fallback(tmp_db, monkeypatch):
    import knowledge_hybrid

    add_doc("Energy report", DOC)
    assert rebuild_workspace(1)

    def boom(*a, **k):
        raise AssertionError("keyword fallback must not run when FTS hits")

    monkeypatch.setattr(knowledge_hybrid, "keyword_search", boom)
    hits, _ms = retrieve(1, "renewable adoption", "fts5", None)
    assert hits and hits[0]["source_name"] == "Energy report"


def test_keyword_fallback_lazy_loads_docs(tmp_db):
    add_doc("Energy report", DOC)  # deliberately no FTS rebuild
    hits, _ms = retrieve(1, "renewable adoption", "keyword", None)
    assert hits and hits[0]["source_name"] == "Energy report"


def test_explicit_docs_backcompat(tmp_db):
    docs = [{"name": "Energy report", "content": DOC}]
    hits, _ms = retrieve(1, "renewable adoption", "keyword", docs)
    assert hits and hits[0]["chunk_no"] == 0


# --- Background indexing jobs ----------------------------------------------------

def test_background_fts_job_completes(tmp_db):
    add_doc("Energy report", DOC)
    job_id = start_background_job(1, "fts-rebuild")
    job = wait_for_job(job_id, timeout=30)
    assert job["status"] == "completed"
    assert fts_search(1, "renewable adoption")


def test_catalog_refresh_job(tmp_db):
    doc_id = add_doc("Energy report", DOC)
    job = run_job(enqueue_job(1, "catalog-refresh"))
    assert job["status"] == "completed"
    with storage.connect() as c:
        row = c.execute(
            "SELECT status,content_hash FROM knowledge_catalog_v712 WHERE knowledge_id=?",
            (doc_id,),
        ).fetchone()
    assert row["status"] == "indexed" and row["content_hash"] == fingerprint(DOC)
    assert refresh_catalog(1) == 1


def test_embed_index_job_with_fake_embedder(tmp_db):
    add_doc("A", DOC)
    add_doc("B", DOC + " More text here.")
    seen = {}

    def fake_embed(wid, docs, provider, model, base_url, api_key):
        seen.update(wid=wid, n=len(docs), provider=provider, model=model, key=api_key)
        return 7

    job = run_job(
        enqueue_job(1, "embed-index", {"provider": "Ollama", "model": "nomic-embed-text"}),
        embed_fn=fake_embed, api_key="secret",
    )
    assert job["status"] == "completed" and seen["n"] == 2 and seen["key"] == "secret"
    assert '"chunks_indexed": 7' in job["detail_json"]
    # The API key must never be persisted in the job row.
    assert "secret" not in job["detail_json"] and "secret" not in (job["error"] or "")


def test_failed_job_records_error(tmp_db):
    add_doc("A", DOC)

    def boom(*a, **k):
        raise RuntimeError("provider down")

    job = run_job(enqueue_job(1, "embed-index", {"provider": "Ollama", "model": "m"}), embed_fn=boom)
    assert job["status"] == "failed" and "RuntimeError" in job["error"]


def test_invalid_job_kind_and_stale_recovery(tmp_db):
    with pytest.raises(ValueError):
        enqueue_job(1, "nope")
    job_id = enqueue_job(1, "fts-rebuild")
    old = (datetime.now() - timedelta(hours=2)).isoformat(timespec="seconds")
    with storage.connect() as c:
        c.execute("UPDATE knowledge_index_jobs_v718 SET created_at=? WHERE id=?", (old, job_id))
    assert recover_stale_jobs(stale_after_seconds=900) >= 1
    assert get_job(job_id)["status"] == "failed"


# --- Archived duplicate restore ----------------------------------------------------

def test_restore_archived_roundtrip_with_metadata(tmp_db):
    with storage.connect() as c:
        c.executescript((ROOT / "migrations" / "010_v715_knowledge_workflows.sql").read_text(encoding="utf-8"))
        c.executescript((ROOT / "migrations" / "011_v7151_knowledge_scalability.sql").read_text(encoding="utf-8"))
    doc_id = add_doc("Dup doc", DOC)
    with storage.connect() as c:
        c.execute(
            "INSERT INTO knowledge_source_metadata_v715(knowledge_id,source_type,source_uri,updated_at) VALUES(?,?,?,?)",
            (doc_id, "file", "/tmp/dup.pdf", storage.now()),
        )
        arch_id = c.execute(
            "INSERT INTO knowledge_archive_v7151(original_knowledge_id,workspace_id,name,content,reason,archived_at) VALUES(?,?,?,?,?,?)",
            (doc_id, 1, "Dup doc", DOC, "duplicate of 9", storage.now()),
        ).lastrowid
        c.execute("DELETE FROM knowledge WHERE id=?", (doc_id,))

    assert len(list_archived(1)) == 1
    new_id = restore_archived(arch_id)
    with storage.connect() as c:
        row = c.execute("SELECT name,content FROM knowledge WHERE id=?", (new_id,)).fetchone()
        meta = c.execute(
            "SELECT source_uri FROM knowledge_source_metadata_v715 WHERE knowledge_id=?", (new_id,)
        ).fetchone()
    assert row["name"] == "Dup doc" and row["content"] == DOC
    assert meta["source_uri"] == "/tmp/dup.pdf"
    assert list_archived(1) == []
    with pytest.raises(ValueError):
        restore_archived(arch_id)


# --- Embedding-backed duplicates -----------------------------------------------------

def test_embedding_candidate_pairs_pure():
    vectors = {"a": [1.0, 0.0], "b": [0.999, 0.045], "c": [0.0, 1.0]}
    pairs = embedding_candidate_pairs(vectors, threshold=0.9)
    assert [(a, b) for a, b, _ in pairs] == [("a", "b")]


def test_clusters_with_embeddings_catches_paraphrase():
    docs = [
        {"id": 1, "name": "Cats A", "content": "domestic cats sleep for long hours every day"},
        {"id": 2, "name": "Felines B", "content": "household felines rest extensively throughout each day"},
        {"id": 3, "name": "Stocks", "content": "equity markets rallied amid earnings season optimism"},
    ]
    vectors = {1: [1.0, 0.0], 2: [0.98, 0.2], 3: [0.0, 1.0]}
    grouped = duplicate_clusters_with_embeddings(docs, vectors, embed_threshold=0.9)
    assert len(grouped) == 1
    types = {x["id"]: x["duplicate_type"] for x in grouped[0]}
    assert types[1] == "canonical" and types[2] == "embedding" and 3 not in types
    assert duplicate_clusters_with_embeddings(docs, None) == []


def test_document_vectors_average_chunks(tmp_db):
    with storage.connect() as c:
        c.executescript((ROOT / "migrations" / "005_v792_retrieval_structured.sql").read_text(encoding="utf-8"))
    doc_id = add_doc("VecDoc", DOC)
    with storage.connect() as c:
        for chunk_no, vec in enumerate([[1.0, 0.0], [0.0, 1.0]]):
            c.execute(
                """INSERT INTO knowledge_embeddings
                   (workspace_id,source_name,chunk_no,content,embedding_json,embedding_provider,embedding_model,content_hash,created_at)
                   VALUES(1,'VecDoc',?, 'x', ?, 'Ollama','m','h',?)""",
                (chunk_no, str(vec).replace("'", '"'), storage.now()),
            )
    vectors = document_vectors(1, "Ollama", "m")
    assert vectors[doc_id] == pytest.approx([0.5, 0.5])


# --- Migration / wiring ----------------------------------------------------------------

def test_migration_014_applies_after_011(tmp_path):
    con = sqlite3.connect(tmp_path / "m.db")
    con.executescript((ROOT / "migrations" / "011_v7151_knowledge_scalability.sql").read_text(encoding="utf-8"))
    con.executescript((ROOT / "migrations" / "014_v718_knowledge_scaling.sql").read_text(encoding="utf-8"))
    names = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert "knowledge_index_jobs_v718" in names
    con.close()


def test_wiring_and_version():
    page = (ROOT / "pages" / "10_Context_Knowledge.py").read_text(encoding="utf-8")
    for needle in ("restore_archived", "start_background_job", "duplicate_clusters_with_embeddings", "list_archived"):
        assert needle in page, needle
    app = (ROOT / "app.py").read_text(encoding="utf-8")
    assert "hybrid_retrieve(wid,user_prompt,rset.get('mode','fts5'),None,int(rset.get('top_k',6)))" in app
    assert "docs=rows('SELECT name,content FROM knowledge" not in app  # FTS-first: no full load per turn
    import reliability

    from version import VERSION; assert reliability.VERSION == VERSION
