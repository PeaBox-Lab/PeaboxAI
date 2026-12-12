# Known Issues v7.18.0
- Background jobs run in an in-process daemon thread: closing the Streamlit server mid-job interrupts it (marked failed on next job listing after the 900s staleness threshold). There is no external worker queue.
- A queued job older than 900s (e.g. app left closed after enqueueing via an API caller) is also failed by stale recovery; UI-started jobs run immediately so this only affects programmatic enqueue.
- Embedding duplicate grouping needs vectors from the v7.9.2 semantic index; documents are matched to vectors by source name, so two documents sharing a name share averaged vectors.
- Restored documents receive a new knowledge id; anything referencing the pre-archive id (workflow logs, old citations) still points at the original id.
- FTS-first retrieval still falls back to a full keyword scan over document contents when FTS has no hits (mode `keyword`, or empty/stale index) — by design, but large corpora pay that cost on miss-heavy queries. The Chat flow rebuilds FTS once and retries before falling back to the legacy word-count scan.
- Carried over: lexical candidate blocking can miss near-duplicates sharing very little vocabulary when no embedding index exists; duplicate SequenceMatcher similarity remains CPU-based.
