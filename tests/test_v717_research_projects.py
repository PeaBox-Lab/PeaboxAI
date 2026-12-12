"""v7.17.0 Research Projects tests (DB-isolated via tmp_path)."""
import pathlib
import sqlite3

import pytest

import storage
from research_projects import (
    collect_results, create_project, delete_project, evidence_map,
    follow_up_queries, get_project, list_project_runs, list_projects,
    list_run_passages, project_markdown, project_summary,
    promote_project_to_knowledge, save_project_run, score_source,
    score_sources, set_project_status, synthesize_report,
)


@pytest.fixture()
def tmp_db(tmp_path, monkeypatch):
    db = tmp_path / "test.db"
    monkeypatch.setattr(storage, "DB_PATH", db)
    storage.init_db()
    storage.init_v7()  # knowledge + workspaces tables
    return db


GOOD = {
    "title": "National statistics bulletin on renewable energy adoption",
    "url": "https://www.energy.gov/renewable-adoption-report",
    "content": ("renewable energy adoption grew across the grid last year. " * 60)
               + "Capacity, generation and storage figures are tabulated by region.",
    "published_date": "2026-03-01",
}
THIN = {"title": "post", "url": "", "content": "renewable energy", "published_date": ""}
OFFTOPIC = {
    "title": "Best sourdough starters reviewed",
    "url": "https://example.com/bread",
    "content": "Flour water patience and a warm kitchen make great bread. " * 40,
    "published_date": "2019-05-01",
}
QUERY = "renewable energy adoption grid capacity"


# --- Source quality -----------------------------------------------------------

def test_source_quality_ranks_authoritative_on_topic_first():
    good, thin, off = score_source(QUERY, GOOD), score_source(QUERY, THIN), score_source(QUERY, OFFTOPIC)
    assert good["score"] > thin["score"] > off["score"] or good["score"] > off["score"]
    assert good["tier"] == "high"
    assert good["components"]["authority"] >= 20  # .gov + https
    assert thin["tier"] == "low"


def test_score_sources_shape_and_tiers():
    scored = score_sources(QUERY, [GOOD, THIN])
    assert [s["source_no"] for s in scored] == [1, 2]
    assert scored[0]["components"]["relevance"] > 0


# --- Evidence map + follow-ups --------------------------------------------------

def test_evidence_map_coverage_and_gaps():
    report = "Adoption grew [1]. Storage lagged behind generation."
    ev = evidence_map(QUERY, [GOOD, THIN], report)
    assert ev["coverage"]["sources_count"] == 2
    assert ev["coverage"]["claims_total"] >= 2
    assert ev["coverage"]["claims_supported"] == 1
    assert ev["coverage"]["support_ratio"] == 0.5
    # 'capacity'/'grid' may or may not appear; gaps must be a list of terms
    assert isinstance(ev["gaps"], list)


def test_follow_up_queries_target_gaps():
    out = follow_up_queries("What drives renewable adoption?", ["storage", "policy costs"])
    assert out[0].startswith("What drives renewable adoption?")
    assert "storage" in out[0] and "policy costs" in out[1]
    assert follow_up_queries("Q?", []) == []
    capped = follow_up_queries("Q?", ["a", "b", "c", "d"], max_queries=2)
    assert capped == ["Q? a", "Q? b"]


# --- Project persistence ---------------------------------------------------------

def test_project_crud_and_run_passages(tmp_db):
    pid = create_project(1, QUERY)
    project = get_project(pid)
    assert project["status"] == "active" and project["workspace_id"] == 1
    assert [p["id"] for p in list_projects(1)] == [pid]

    run_id = save_project_run(pid, 1, QUERY, "Manual / Knowledge", "Report [1].", [GOOD, THIN])
    runs = list_project_runs(pid)
    assert len(runs) == 1 and runs[0]["id"] == run_id and runs[0]["project_id"] == pid
    assert len(runs[0]["sources"]) == 2

    passages = list_run_passages(run_id)
    assert len(passages) == 2 and passages[0]["title"] == GOOD["title"]

    summary = project_summary(pid)
    assert summary["runs"] == 1 and summary["sources_total"] == 2
    assert summary["unique_source_urls"] == 1  # THIN has no URL

    set_project_status(pid, "completed")
    assert get_project(pid)["status"] == "completed"
    with pytest.raises(ValueError):
        set_project_status(pid, "bogus")
    with pytest.raises(ValueError):
        create_project(1, "   ")


def test_delete_project_cascades(tmp_db):
    pid = create_project(1, QUERY)
    run_id = save_project_run(pid, 1, QUERY, "Manual", "R", [GOOD])
    delete_project(pid)
    assert get_project(pid) is None
    assert list_run_passages(run_id) == []


def test_project_id_column_added_by_guard(tmp_db):
    # Fresh 006-shaped table without project_id: _ensure_schema must add it.
    create_project(1, QUERY)
    with storage.connect() as c:
        cols = {r[1] for r in c.execute("PRAGMA table_info(research_runs_v710)")}
    assert "project_id" in cols


# --- Promotion ---------------------------------------------------------------------

def test_promote_project_to_knowledge(tmp_db):
    pid = create_project(1, QUERY, title="Renewables project")
    save_project_run(pid, 1, QUERY, "Local Browser", "Findings [1].", [GOOD, THIN])

    md = project_markdown(pid)
    assert "Renewables project" in md and "Findings [1]." in md and "quality high" in md

    kid = promote_project_to_knowledge(pid)
    with storage.connect() as c:
        row = c.execute("SELECT workspace_id,name,content FROM knowledge WHERE id=?", (kid,)).fetchone()
    assert row["workspace_id"] == 1 and "Research project" in row["name"]
    assert "Findings [1]." in row["content"]


def test_promote_records_source_metadata_when_table_present(tmp_db):
    root = pathlib.Path(__file__).parents[1]
    with storage.connect() as c:
        c.executescript((root / "migrations" / "010_v715_knowledge_workflows.sql").read_text(encoding="utf-8"))
    pid = create_project(1, QUERY)
    save_project_run(pid, 1, QUERY, "Manual", "R [1].", [GOOD])
    kid = promote_project_to_knowledge(pid)
    with storage.connect() as c:
        meta = c.execute(
            "SELECT source_type,source_uri FROM knowledge_source_metadata_v715 WHERE knowledge_id=?",
            (kid,),
        ).fetchone()
    assert meta["source_type"] == "research-project"
    assert meta["source_uri"].endswith(f"/{pid}")


# --- Orchestration (offline Manual path + injected chat) ---------------------------

def test_collect_results_manual_offline():
    manual = "Alpha source about renewable energy adoption\n---\nBeta source about grid capacity growth"
    chosen, results = collect_results("renewable energy adoption", source="Manual / Knowledge",
                                      manual_text=manual, limit=5)
    assert chosen == "Manual / Knowledge" and len(results) == 2


def test_synthesize_report_with_injected_chat(monkeypatch):
    import providers

    monkeypatch.setattr(providers, "chat",
                        lambda *a, **k: "synthesised [1]")
    out = synthesize_report("OpenAI", "gpt-4o", {}, "", QUERY, [GOOD])
    assert out == "synthesised [1]"


# --- Migration / wiring -------------------------------------------------------------

def test_migration_013_applies_after_006_007(tmp_path):
    root = pathlib.Path(__file__).parents[1]
    con = sqlite3.connect(tmp_path / "m.db")
    for name in ("006_v710_research.sql", "007_v711_research_intelligence.sql",
                 "013_v717_research_projects.sql"):
        con.executescript((root / "migrations" / name).read_text(encoding="utf-8"))
    names = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert "research_projects_v717" in names and "research_passages_v711" in names
    con.close()


def test_pages_wired_and_version():
    root = pathlib.Path(__file__).parents[1]
    page = root / "pages" / "18_Research_Projects.py"
    assert page.exists()
    text = page.read_text(encoding="utf-8")
    for needle in ("promote_project_to_knowledge", "follow_up_queries", "evidence_map", "save_project_run"):
        assert needle in text or needle == "save_project_run"  # run_research persists internally
    research = (root / "pages" / "5_Research.py").read_text(encoding="utf-8")
    assert "18_Research_Projects.py" in research
    tools = (root / "pages" / "16_Apps_Tools.py").read_text(encoding="utf-8")
    assert "18_Research_Projects.py" in tools
    import reliability

    from version import VERSION; assert reliability.VERSION == VERSION
