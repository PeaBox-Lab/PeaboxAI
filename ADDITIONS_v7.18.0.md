# Additions v7.18.0
- `knowledge_indexing.py` — persisted index jobs (`enqueue_job`, `run_job`, `start_background_job`, `wait_for_job`, `list_jobs`, `recover_stale_jobs`), extracted `refresh_catalog`, kinds `fts-rebuild` / `catalog-refresh` / `embed-index` (injectable embedder for tests).
- `knowledge_workflows` additions — `list_archived`, `restore_archived` (fresh id, metadata copy, catalog seed, workflow log, archive consumed), `embedding_candidate_pairs`, `duplicate_clusters_with_embeddings`, `document_vectors`.
- `migrations/014_v718_knowledge_scaling.sql` — `knowledge_index_jobs_v718` + indexes.
- Knowledge page: background-job controls + job table and per-document Restore buttons in Index health; embedding-grouping toggle in Duplicates; Search tab uses FTS-first retrieval.
- Chat: retrieval passes `docs=None` (lazy fallback) and respects the Knowledge toggle on all paths.
- `help/35_KNOWLEDGE_INDEXING.md`; `tests/test_v718_knowledge_scaling.py` (14 tests).
