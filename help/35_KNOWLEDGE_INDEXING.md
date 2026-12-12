# Knowledge indexing, restore & scaling (v7.18.0)

## FTS-first retrieval
Chat retrieval tries the FTS5/BM25 index first. Only when it finds nothing
(or the workspace retrieval mode is `keyword`) does PeaBox fall back to
scanning document text — and only then are full documents loaded. If the
toggle "Use Knowledge" is off, no retrieval runs at all.

## Background index jobs
In Knowledge → Index health you can start three kinds of background job
without blocking the page:

- **fts-rebuild** — rebuild the FTS5 index for the workspace.
- **catalog-refresh** — recompute SHA-256 fingerprints and mark documents indexed.
- **embed-index** — build the semantic/embedding index (provider kind + model;
  uses the Direct Ollama or OpenAI configuration from Settings).

Jobs run in a background thread and their status (queued/running/completed/
failed, with timestamps and result counts) is listed under the controls.
Use "Refresh job status" to update. If the app is closed mid-job, the job is
marked failed ("interrupted") rather than stuck forever. API keys for
embedding jobs are held in memory by the worker and never stored.

## Restoring archived duplicates
Duplicate resolution archives (never hard-deletes) the non-canonical
documents. The archive is listed at the bottom of Index health; "Restore"
puts a document back into Knowledge with its source metadata, rebuilds FTS
and logs the restore. Restored documents get a new id and start as catalog
status `new` until the next catalog refresh.

## Embedding-similar duplicates
In Knowledge → Duplicates, enable "Also group embedding-similar documents",
pick the embedding provider kind and model used for the semantic index, and
documents whose averaged chunk embeddings are highly similar are grouped
even when their wording differs (shown as `embedding` members with the
cosine score). This complements exact-hash and lexical near-duplicate
detection.
