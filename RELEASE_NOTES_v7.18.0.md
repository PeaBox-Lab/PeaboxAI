# PeaBox AI v7.18.0 Release Notes
## Knowledge Scaling
- **FTS-first retrieval**: Chat and Knowledge search now try the FTS5/BM25 index first and only load full document text when the keyword fallback actually runs (`docs=None` lazy loading in `knowledge_hybrid.retrieve`). Large workspaces no longer pay a full-content fetch on every message (audit F-10). The Knowledge on/off toggle is also now honoured by the FTS path (previously FTS hits leaked through when toggled off).
- **Background indexing**: FTS rebuilds, catalog refreshes and embedding indexing can run as persisted background jobs (`knowledge_indexing`) from the Knowledge Index health tab, instead of blocking the page. Job progress/outcome is shown in the UI; jobs interrupted by an app restart are marked failed when stale instead of spinning forever. API keys are passed to workers in memory only and never stored in the job table.
- **Archived-duplicate restore UI**: the archive created by duplicate resolution (v7.15.1) is now restorable from the Index health tab. Restore re-inserts the document with a fresh id, copies its source metadata, seeds a `new` catalog row, rebuilds FTS, and logs the action.
- **Embedding-backed duplicate candidates**: documents can also be grouped by embedding cosine similarity (`duplicate_clusters_with_embeddings`, `document_vectors` averaging chunk vectors). Paraphrases sharing little vocabulary — missed by lexical candidate blocking — now surface as `embedding` group members in the Duplicates tab.

## Upgrade
Run the app once; migration 014 applies automatically (`knowledge_index_jobs_v718` + indexes). Existing archives, catalog and FTS data are untouched. No settings change; embedding grouping needs an existing semantic index (Semantic Knowledge page).
