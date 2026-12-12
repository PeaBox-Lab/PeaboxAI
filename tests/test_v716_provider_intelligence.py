"""v7.16.0 Provider Intelligence tests.

DB tests monkeypatch storage.DB_PATH to a tmp file (previous suites never
isolated the DB; this is the pattern to follow).
"""
import pathlib

import pytest

import storage
from provider_intelligence import (
    cache_capabilities, health_history, health_summary, infer_capabilities,
    list_capabilities, rank_candidates, record_health,
    record_routing_decision, recommend,
)
from providers import _anthropic_messages, _reasoning_effort, infer_cloud_capabilities
from token_adapters import count_tokens_exact, token_count


@pytest.fixture()
def tmp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DB_PATH", tmp_path / "test.db")
    return tmp_path / "test.db"


# --- Capability inference ---------------------------------------------------

def test_capability_inference_families():
    gpt = infer_capabilities("OpenAI", "gpt-4o-mini")
    assert {"vision", "tools", "structured"} <= set(gpt["capabilities"])
    assert gpt["context_window"] == 128000

    claude = infer_capabilities("Anthropic", "claude-sonnet-4-5")
    assert "vision" in claude["capabilities"] and "tools" in claude["capabilities"]
    assert claude["context_window"] == 200000

    embed = infer_capabilities("OpenAI", "text-embedding-3-small")
    assert "embeddings" in embed["capabilities"] and "chat" not in embed["capabilities"]


def test_capability_inference_token_boundaries():
    # Regression: the old substring heuristic gave vision to any model
    # containing the letters "vl" (e.g. novl-2). Token matching must not.
    caps = infer_capabilities("Custom OpenAI-compatible", "novl-2")
    assert "vision" not in caps["capabilities"]
    assert caps["context_window"] == 32768 and caps["capability_source"] == "default"


def test_provider_reported_capabilities_win():
    class FakeInfo:
        capabilities = {"vision", "tools"}
        parameters = {"context_length": "262144"}

    rec = infer_capabilities("Direct Ollama", "some-local-model", discovered=FakeInfo())
    assert {"vision", "tools"} <= set(rec["capabilities"])
    assert rec["context_window"] == 262144 and rec["confidence"] == "high"


def test_infer_cloud_capabilities_wrapper():
    caps = infer_cloud_capabilities("OpenAI", "gpt-4o")
    assert "vision" in caps and "chat" in caps


# --- Health history -----------------------------------------------------------

def test_health_history_and_summary(tmp_db):
    record_health("OpenAI", "healthy", 120.0, model="gpt-4o")
    record_health("OpenAI", "healthy", 180.0, model="gpt-4o")
    record_health("OpenAI", "unhealthy", 50.0, "TimeoutError", model="gpt-4o")

    history = health_history("OpenAI")
    assert [h["status"] for h in history] == ["unhealthy", "healthy", "healthy"]
    assert history[0]["model"] == "gpt-4o"

    summary = health_summary("OpenAI")
    assert summary["checks"] == 3 and summary["healthy"] == 2
    assert summary["success_rate"] == pytest.approx(2 / 3)
    assert summary["avg_latency_ms"] == pytest.approx(350.0 / 3)
    assert summary["last_status"] == "unhealthy"
    assert summary["consecutive_failures"] == 1

    empty = health_summary("NeverSeen")
    assert empty["checks"] == 0 and empty["success_rate"] is None and empty["last_status"] == "unknown"


# --- Capability cache + routing ----------------------------------------------

def test_capability_cache_roundtrip(tmp_db):
    cache_capabilities([infer_capabilities("OpenAI", "gpt-4o-mini")])
    rows = list_capabilities("OpenAI")
    assert len(rows) == 1 and "vision" in rows[0]["capabilities"]


def _cand(provider, model, caps, window=128000):
    return {"provider": provider, "model": model, "capabilities": caps, "context_window": window}


def test_rank_candidates_prefers_healthy_capable():
    candidates = [
        _cand("OpenAI", "gpt-4o-mini", ["chat", "vision", "tools", "structured"]),
        _cand("Groq", "llama-3.3-70b", ["chat", "tools", "structured"]),
        _cand("Custom OpenAI-compatible", "text-only-7b", ["chat"]),
    ]
    health = {
        "OpenAI": {"success_rate": 0.5, "avg_latency_ms": 4000.0},
        "Groq": {"success_rate": 1.0, "avg_latency_ms": 200.0},
    }
    ranked, rejected = rank_candidates(candidates, needs=("tools", "structured"),
                                       health_by_provider=health, min_context=100000)
    assert [r["model"] for r in ranked] == ["llama-3.3-70b", "gpt-4o-mini"]
    assert [r["model"] for r in rejected] == ["text-only-7b"]
    assert "missing capability" in rejected[0]["rejection_reasons"][0]
    best = recommend(candidates, needs=("vision",), health_by_provider=health)
    assert best["model"] == "gpt-4o-mini"


def test_routing_decision_recorded(tmp_db):
    did = record_routing_decision("test", ["tools"], [_cand("OpenAI", "gpt-4o", ["tools"])])
    assert did >= 1


# --- Token adapters -----------------------------------------------------------

def test_token_count_fallback_is_honest():
    result = token_count("hello world this is a test", "Direct Ollama", "unknown-local-model")
    assert result["method"] == "character-estimate"
    assert result["tokens"] == max(len("hello world this is a test") // 4, 1)


def test_token_count_exact_when_tiktoken_knows_model():
    pytest.importorskip("tiktoken")
    result = token_count("hello world", "OpenAI", "gpt-4o")
    assert result["method"].startswith("tiktoken:")
    assert result["tokens"] >= 2


def test_count_tokens_exact_ollama_injected_transport():
    def fake_post(url, payload, api_key):
        assert url.endswith("/api/tokenize") and payload["model"] == "llama3.1"
        return {"tokens": [1, 2, 3]}

    out = count_tokens_exact("Direct Ollama", "llama3.1", "abc",
                             {"base_url": "http://localhost:11434"}, _post=fake_post)
    assert out["tokens"] == 3 and out["method"] == "ollama-tokenize"
    assert count_tokens_exact("OpenAI", "gpt-4o", "abc", _post=fake_post) is None


# --- Provider contract regressions (v7.16.0 audit fixes) ---------------------

def test_anthropic_messages_keep_system_prompt():
    system, converted = _anthropic_messages(
        [{"role": "system", "content": "Be terse."}, {"role": "user", "content": "Hi"}],
        images=[{"media_type": "image/png", "base64": "AA=="}],
    )
    assert system == "Be terse."
    assert converted[0]["role"] == "user"
    assert converted[0]["content"][0] == {"type": "text", "text": "Hi"}
    assert converted[0]["content"][1]["type"] == "image"


def test_reasoning_effort_mapping_including_max():
    assert _reasoning_effort({"reasoning": "Low"}) == "low"
    assert _reasoning_effort({"reasoning": "Max"}) == "high"  # was silently dropped
    assert _reasoning_effort({"reasoning": "Default"}) is None
    assert _reasoning_effort({}) is None


# --- Migration / wiring -------------------------------------------------------

def test_migration_012_applies_on_fresh_db(tmp_db):
    import sqlite3

    sql = pathlib.Path(__file__).parents[1] / "migrations" / "012_v716_provider_intelligence.sql"
    con = sqlite3.connect(tmp_db)
    con.executescript("CREATE TABLE provider_health(id INTEGER PRIMARY KEY AUTOINCREMENT,"
                      "provider TEXT NOT NULL,status TEXT NOT NULL,latency_ms REAL,"
                      "message TEXT,checked_at TEXT NOT NULL);")
    con.executescript(sql.read_text(encoding="utf-8"))
    names = {r[0] for r in con.execute(
        "SELECT name FROM sqlite_master WHERE type IN ('table','index')")}
    assert "model_capabilities_v716" in names and "routing_decisions_v716" in names
    con.close()


def test_chat_records_health_and_new_page_exists():
    root = pathlib.Path(__file__).parents[1]
    app = (root / "app.py").read_text(encoding="utf-8")
    assert "record_health(job['provider'],'healthy'" in app
    assert "record_health(job['provider'],'unhealthy'" in app
    assert "provider=provider,model=model_name" in app
    page = root / "pages" / "17_Provider_Intelligence.py"
    assert page.exists()
    tools = (root / "pages" / "16_Apps_Tools.py").read_text(encoding="utf-8")
    assert "17_Provider_Intelligence.py" in tools


def test_version_is_7160():
    import reliability

    from version import VERSION; assert reliability.VERSION == VERSION


def test_page_icons_are_valid_emoji():
    # Regression (found by AppTest smoke): U+25A6 was rejected by Streamlit
    # as a page_icon, breaking page discovery on current Streamlit versions.
    root = pathlib.Path(__file__).parents[1]
    for rel in ("navigation.py", "pages/16_Apps_Tools.py"):
        assert "\u25a6" not in (root / rel).read_text(encoding="utf-8"), rel
