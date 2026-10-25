
CREATE TABLE IF NOT EXISTS knowledge_embeddings(
 id INTEGER PRIMARY KEY AUTOINCREMENT, workspace_id INTEGER NOT NULL, source_name TEXT NOT NULL,
 chunk_no INTEGER NOT NULL, content TEXT NOT NULL, embedding_json TEXT NOT NULL,
 embedding_provider TEXT NOT NULL, embedding_model TEXT NOT NULL, content_hash TEXT NOT NULL,
 created_at TEXT NOT NULL, UNIQUE(workspace_id,source_name,chunk_no,embedding_provider,embedding_model)
);
CREATE TABLE IF NOT EXISTS structured_output_contracts(
 id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE NOT NULL, description TEXT DEFAULT '',
 schema_json TEXT NOT NULL, repair_attempts INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS structured_output_runs(
 id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id INTEGER, contract_id INTEGER,
 provider TEXT, model TEXT, raw_output TEXT, final_output TEXT, valid INTEGER NOT NULL,
 repair_count INTEGER NOT NULL DEFAULT 0, validation_error TEXT, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS artifact_versions(
 id INTEGER PRIMARY KEY AUTOINCREMENT, artifact_id INTEGER NOT NULL, version_no INTEGER NOT NULL,
 content TEXT NOT NULL, change_note TEXT DEFAULT '', created_at TEXT NOT NULL,
 UNIQUE(artifact_id,version_no)
);
CREATE TABLE IF NOT EXISTS retrieval_runs_v792(
 id INTEGER PRIMARY KEY AUTOINCREMENT, workspace_id INTEGER, query TEXT, mode TEXT,
 expected_source TEXT, result_json TEXT, hit_at_1 INTEGER, hit_at_3 INTEGER,
 hit_at_5 INTEGER, reciprocal_rank REAL, latency_ms REAL, created_at TEXT NOT NULL
);
