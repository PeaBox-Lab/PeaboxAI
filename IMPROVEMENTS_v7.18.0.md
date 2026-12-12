# Improvements v7.18.0
- `knowledge_hybrid.retrieve()` is FTS-first with lazy document loading (`docs=None` default); callers passing an explicit docs list keep identical behaviour. Removed the unused `requests`/`math` imports from the module.
- Chat no longer fetches every Knowledge document's full content before retrieval, and the Knowledge toggle now genuinely disables retrieval (FTS hits previously bypassed it when toggled off).
- Catalog refresh logic extracted from the Knowledge page into `knowledge_indexing.refresh_catalog` so page and background job share one implementation (including workflow-log writes).
- Duplicate grouping gains an embedding channel: lexical clusters are unioned with cosine-similar pairs from averaged chunk embeddings; embedding-only members are labelled `embedding` with their cosine score.
- Restore is recoverable and auditable: metadata/catalog/workflow-log side effects mirror the archive path in Duplicates.
- Stale background jobs (app restarted mid-job) are failed after 900s instead of blocking the job list forever.
