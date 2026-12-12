"""Hybrid retrieval (v7.18.0: FTS-first).

FTS5/BM25 is tried first and, on a hit, full document text is never loaded.
Only when FTS returns nothing (or mode is keyword-only) do we fall back to
scanning document contents — and with ``docs=None`` that load happens lazily
inside this module instead of on every chat turn in the caller. This fixes
the v7.16 audit perf finding F-10 (all workspace documents were fetched into
memory before every retrieval, hits or not).
"""
from __future__ import annotations

import time

from knowledge_v77 import search as fts_search


def _words(text):
    return set(w.lower() for w in (text or "").split() if len(w) > 2)


def keyword_search(wid, query, docs, limit=6):
    q = _words(query)
    rank = []
    for d in docs or []:
        score = len(q & _words(d.get("content", "")))
        if score:
            rank.append({"source_name": d["name"], "content": d["content"][:12000],
                         "chunk_no": 0, "score": -float(score), "mode": "keyword"})
    return sorted(rank, key=lambda x: x["score"])[:limit]


def _load_docs(wid):
    from storage import rows

    return rows("SELECT name,content FROM knowledge WHERE workspace_id=?", (wid,))


def retrieve(wid, query, mode, docs=None, limit=6):
    """Retrieve knowledge hits.

    ``docs`` is optional (v7.18): pass None for FTS-first behaviour where
    document contents are loaded only if the keyword fallback actually runs.
    Explicitly passing a docs list keeps the pre-v7.18 behaviour exactly.
    """
    started = time.perf_counter()
    hits = []
    if mode in ("fts5", "hybrid"):
        hits = fts_search(wid, query, limit * 2)
    if not hits or mode == "keyword":
        if docs is None:
            docs = _load_docs(wid)
        hits = keyword_search(wid, query, docs, limit)
    for h in hits:
        h["mode"] = mode
    return hits[:limit], (time.perf_counter() - started) * 1000
