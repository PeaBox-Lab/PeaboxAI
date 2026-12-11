"""Provider Intelligence (v7.16.0).

Capability discovery, provider health history and explainable Auto model
routing. Pure inference helpers are offline and deterministic so they can be
unit-tested without any provider. DB helpers write to the tables created by
migrations 001 (provider_health, previously unused) and
012_v716_provider_intelligence.sql (capability cache + routing decisions).
"""
from __future__ import annotations

import json
import re
import time

from storage import connect, now

# ---------------------------------------------------------------------------
# Capability inference
# ---------------------------------------------------------------------------

# Normalised model prefixes (lowercase, non-alphanumerics removed) mapped to a
# conservative, widely documented context window. This is a heuristic cache
# for planning/routing only; the user can see the source and confidence.
_CONTEXT_CATALOGUE = [
    (("gemini15", "gemini2", "gemini3", "gemini"), 1048576),
    (("gpt5",), 400000),
    (("gpt4o", "gpt4turbo", "chatgpt4o"), 128000),
    (("gpt41108", "gpt40125"), 128000),
    (("gpt4",), 8192),
    (("claude",), 200000),
    (("llama4",), 256000),
    (("llama3", "llama31", "llama32", "llama33"), 131072),
    (("qwen3", "qwen25", "qwq"), 131072),
    (("deepseekr", "deepseekv3", "deepseekchat"), 131072),
    (("mistrallarge", "mistralmedium", "codestral"), 131072),
    (("mixtral",), 32768),
    (("commandr", "commanda"), 128000),
    (("o1", "o3", "o4"), 200000),
]
DEFAULT_CONTEXT_WINDOW = 32768

_VISION_TOKENS = {"vision", "vl", "multimodal", "omni"}
_VISION_PREFIXES = (
    "gpt4o", "gpt5", "claude3", "claudeopus4", "claudesonnet4", "gemini",
    "llama4", "llava", "moondream", "pixtral", "qwen2vl", "qwen25vl", "qwen3vl",
)
_THINKING_TOKENS = {"thinking", "reasoning", "think"}
_THINKING_PREFIXES = (
    "o1", "o3", "o4", "gpt5", "deepseekr1", "qwq", "gemini25", "gemini3",
    "claudeopus41", "claudeopus4", "claudesonnet4", "claudehaiku45",
)
_TOOLS_PREFIXES = (
    "gpt4o", "gpt5", "gpt4", "claude", "gemini", "o1", "o3", "o4",
    "llama31", "llama32", "llama33", "llama4", "qwen2", "qwen25", "qwen3",
    "mistrallarge", "mistralmedium", "deepseekv3", "deepseekchat",
    "commandr", "commanda",
)
_EMBEDDING_TOKENS = {"embed", "embedding", "embeddings"}


def _normalised(model: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (model or "").lower())


def _tokens(model: str) -> set:
    return set(re.findall(r"[a-z0-9]+", (model or "").lower()))


def infer_context_window(model: str):
    """Return (context_window, source). Catalogue values are conservative."""
    norm = _normalised(model)
    for prefixes, window in _CONTEXT_CATALOGUE:
        if any(norm.startswith(p) for p in prefixes):
            return window, "catalogue"
    return DEFAULT_CONTEXT_WINDOW, "default"


def infer_capabilities(provider: str, model: str, discovered=None):
    """Infer capabilities for a model without contacting the provider.

    ``discovered`` may be a providers.ModelInfo (capabilities from Ollama
    /api/show) - those reported capabilities are trusted and unioned in.
    Matching is token/prefix based, not raw substring, so a model such as
    ``novl-2`` does not gain vision capability from the letters "vl".
    """
    norm = _normalised(model)
    toks = _tokens(model)
    caps = {"chat", "attachments_text"}

    reported = set(getattr(discovered, "capabilities", None) or ())
    if reported:
        caps.update("chat" if c == "completion" else c for c in reported)

    if toks & _VISION_TOKENS or norm.startswith(_VISION_PREFIXES):
        caps.add("vision")
    if toks & _THINKING_TOKENS or norm.startswith(_THINKING_PREFIXES):
        caps.add("thinking")
    if norm.startswith(_TOOLS_PREFIXES):
        caps.add("tools")
    if toks & _EMBEDDING_TOKENS or norm.startswith(
        ("textembedding", "nomicembed", "mxbai", "bge", "e5")
    ):
        caps.discard("chat")
        caps.add("embeddings")
    # Structured JSON output is broadly available on modern tool-capable
    # chat models; kept heuristic so routing treats it as a soft signal.
    if "tools" in caps or "thinking" in caps:
        caps.add("structured")

    window, source = infer_context_window(model)
    params = getattr(discovered, "parameters", None) or {}
    # Ollama /api/show reports e.g. context_length among parameters on
    # newer builds; trust a sane positive value over the catalogue.
    for key in ("context_length", "num_ctx", "context_window"):
        value = params.get(key)
        try:
            value = int(value)
        except (TypeError, ValueError):
            continue
        if value >= 1024:
            window, source = value, "provider-reported"
            break

    confidence = "high" if (reported or source == "provider-reported") else (
        "medium" if source == "catalogue" else "low"
    )
    return {
        "provider": provider,
        "model": model,
        "capabilities": sorted(caps),
        "context_window": window,
        "capability_source": source,
        "confidence": confidence,
    }


# ---------------------------------------------------------------------------
# DB: capability cache, health history, routing decisions
# ---------------------------------------------------------------------------

_SCHEMA = """
CREATE TABLE IF NOT EXISTS provider_health(
 id INTEGER PRIMARY KEY AUTOINCREMENT, provider TEXT NOT NULL,
 status TEXT NOT NULL, latency_ms REAL, message TEXT, checked_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS model_capabilities_v716(
 id INTEGER PRIMARY KEY AUTOINCREMENT, provider TEXT NOT NULL, model TEXT NOT NULL,
 capabilities_json TEXT NOT NULL DEFAULT '[]',
 context_window INTEGER NOT NULL DEFAULT 32768,
 capability_source TEXT NOT NULL DEFAULT 'heuristic',
 confidence TEXT NOT NULL DEFAULT 'low',
 updated_at TEXT NOT NULL, UNIQUE(provider, model));
CREATE TABLE IF NOT EXISTS routing_decisions_v716(
 id INTEGER PRIMARY KEY AUTOINCREMENT, task TEXT NOT NULL DEFAULT 'auto-route',
 needs_json TEXT NOT NULL DEFAULT '[]', chosen_provider TEXT, chosen_model TEXT,
 ranked_json TEXT NOT NULL DEFAULT '[]', created_at TEXT NOT NULL);
"""


def _ensure_schema():
    with connect() as c:
        c.executescript(_SCHEMA)
        cols = {r[1] for r in c.execute("PRAGMA table_info(provider_health)")}
        if "model" not in cols:
            c.execute("ALTER TABLE provider_health ADD COLUMN model TEXT")


def cache_capabilities(records):
    """Upsert capability records produced by infer_capabilities()."""
    _ensure_schema()
    stamp = now()
    with connect() as c:
        for r in records or []:
            c.execute(
                """INSERT INTO model_capabilities_v716
                   (provider, model, capabilities_json, context_window,
                    capability_source, confidence, updated_at)
                   VALUES(?,?,?,?,?,?,?)
                   ON CONFLICT(provider, model) DO UPDATE SET
                    capabilities_json=excluded.capabilities_json,
                    context_window=excluded.context_window,
                    capability_source=excluded.capability_source,
                    confidence=excluded.confidence,
                    updated_at=excluded.updated_at""",
                (r["provider"], r["model"], json.dumps(sorted(r.get("capabilities") or [])),
                 int(r.get("context_window") or DEFAULT_CONTEXT_WINDOW),
                 r.get("capability_source", "heuristic"), r.get("confidence", "low"), stamp),
            )
    return len(records or [])


def list_capabilities(provider=None):
    _ensure_schema()
    with connect() as c:
        if provider:
            rows = c.execute(
                "SELECT * FROM model_capabilities_v716 WHERE provider=? ORDER BY model",
                (provider,),
            ).fetchall()
        else:
            rows = c.execute(
                "SELECT * FROM model_capabilities_v716 ORDER BY provider, model"
            ).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["capabilities"] = json.loads(d.pop("capabilities_json") or "[]")
        out.append(d)
    return out


def record_health(provider, status, latency_ms=None, message="", model=""):
    """Append one health observation. Messages are truncated and must never
    contain credentials or prompt content (callers pass error type/detail)."""
    _ensure_schema()
    with connect() as c:
        c.execute(
            "INSERT INTO provider_health(provider,status,latency_ms,message,model,checked_at) VALUES(?,?,?,?,?,?)",
            (provider, status, latency_ms, (message or "")[:500], model or None, now()),
        )


def health_history(provider=None, limit=100):
    _ensure_schema()
    with connect() as c:
        if provider:
            rows = c.execute(
                "SELECT * FROM provider_health WHERE provider=? ORDER BY id DESC LIMIT ?",
                (provider, int(limit)),
            ).fetchall()
        else:
            rows = c.execute(
                "SELECT * FROM provider_health ORDER BY id DESC LIMIT ?", (int(limit),)
            ).fetchall()
    return [dict(r) for r in rows]


def health_summary(provider):
    """Aggregate health for one provider from recorded history."""
    rows = health_history(provider, limit=1000)
    checks = len(rows)
    healthy = sum(1 for r in rows if r["status"] == "healthy")
    latencies = [r["latency_ms"] for r in rows if r.get("latency_ms") is not None]
    consecutive_failures = 0
    for r in rows:  # rows are newest first
        if r["status"] == "healthy":
            break
        consecutive_failures += 1
    return {
        "provider": provider,
        "checks": checks,
        "healthy": healthy,
        "success_rate": (healthy / checks) if checks else None,
        "avg_latency_ms": (sum(latencies) / len(latencies)) if latencies else None,
        "last_status": rows[0]["status"] if rows else "unknown",
        "last_checked_at": rows[0]["checked_at"] if rows else None,
        "consecutive_failures": consecutive_failures,
    }


def health_summaries(providers=None):
    _ensure_schema()
    with connect() as c:
        rows = c.execute("SELECT DISTINCT provider FROM provider_health").fetchall()
    seen = [r["provider"] for r in rows]
    targets = providers if providers is not None else seen
    return {p: health_summary(p) for p in targets}


def record_routing_decision(task, needs, ranked, chosen=None):
    _ensure_schema()
    chosen = chosen or (ranked[0] if ranked else None)
    with connect() as c:
        cur = c.execute(
            "INSERT INTO routing_decisions_v716(task,needs_json,chosen_provider,chosen_model,ranked_json,created_at) VALUES(?,?,?,?,?,?)",
            (task or "auto-route", json.dumps(list(needs or [])),
             chosen["provider"] if chosen else None,
             chosen["model"] if chosen else None,
             json.dumps(ranked or []), now()),
        )
        return cur.lastrowid


def list_routing_decisions(limit=20):
    _ensure_schema()
    with connect() as c:
        rows = c.execute(
            "SELECT * FROM routing_decisions_v716 ORDER BY id DESC LIMIT ?", (int(limit),)
        ).fetchall()
    return [dict(r) for r in rows]


# ---------------------------------------------------------------------------
# Auto-routing (pure scoring over supplied candidates + health summaries)
# ---------------------------------------------------------------------------


def rank_candidates(candidates, needs=(), health_by_provider=None, min_context=0):
    """Rank candidate dicts {provider, model, capabilities, context_window}.

    Hard requirements (``needs`` capabilities and ``min_context``) reject
    candidates with reasons. Survivors are scored 0-100 from explainable
    components: health success (40), latency (20), context headroom (20),
    capability surplus (10) and data freshness of evidence (10).
    Returns (ranked, rejected).
    """
    needs = tuple(needs or ())
    health_by_provider = health_by_provider or {}
    ranked, rejected = [], []
    for cand in candidates or []:
        caps = set(cand.get("capabilities") or [])
        window = int(cand.get("context_window") or DEFAULT_CONTEXT_WINDOW)
        missing = [n for n in needs if n not in caps]
        reasons = []
        if missing:
            reasons.append("missing capability: " + ", ".join(missing))
        if window < int(min_context or 0):
            reasons.append(f"context {window:,} < required {int(min_context):,}")
        if reasons:
            rejected.append({**cand, "rejection_reasons": reasons})
            continue

        health = health_by_provider.get(cand["provider"]) or {}
        rate = health.get("success_rate")
        health_score = 40.0 * rate if rate is not None else 10.0  # unknown = neutral-low
        lat = health.get("avg_latency_ms")
        if lat is None:
            latency_score = 10.0
        else:
            latency_score = max(0.0, 20.0 - (float(lat) / 1000.0) * 2.0)  # -2 pts / second
        headroom_score = min(20.0, window / 65536.0 * 20.0)
        surplus = len(caps - set(needs) - {"attachments_text"})
        surplus_score = min(10.0, surplus * 2.5)
        evidence_score = 10.0 if rate is not None else (5.0 if cand.get("confidence") == "high" else 2.0)
        components = {
            "health": round(health_score, 1),
            "latency": round(latency_score, 1),
            "context_headroom": round(headroom_score, 1),
            "capability_surplus": round(surplus_score, 1),
            "evidence": round(evidence_score, 1),
        }
        total = round(sum(components.values()), 1)
        ranked.append({
            **cand,
            "score": total,
            "score_components": components,
            "health_success_rate": rate,
            "avg_latency_ms": lat,
        })
    ranked.sort(key=lambda r: (-r["score"], r["provider"], r["model"]))
    return ranked, rejected


def recommend(candidates, needs=(), health_by_provider=None, min_context=0):
    ranked, _ = rank_candidates(candidates, needs, health_by_provider, min_context)
    return ranked[0] if ranked else None


def check_provider_health(provider, settings, api_key=""):
    """Live lightweight health probe via model discovery; records history."""
    from providers import discover_models

    started = time.perf_counter()
    try:
        models = discover_models(provider, settings, api_key)
        latency_ms = (time.perf_counter() - started) * 1000
        record_health(provider, "healthy", latency_ms, f"{len(models)} model(s) discovered")
        return {"provider": provider, "status": "healthy", "latency_ms": latency_ms, "models": models}
    except Exception as exc:  # recorded type only - never persist credentials
        latency_ms = (time.perf_counter() - started) * 1000
        record_health(provider, "unhealthy", latency_ms, type(exc).__name__)
        return {"provider": provider, "status": "unhealthy", "latency_ms": latency_ms, "error": str(exc)}
