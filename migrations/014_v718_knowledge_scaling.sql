CREATE TABLE IF NOT EXISTS knowledge_index_jobs_v718(
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 workspace_id INTEGER NOT NULL,
 kind TEXT NOT NULL,
 status TEXT NOT NULL DEFAULT 'queued',
 detail_json TEXT NOT NULL DEFAULT '{}',
 error TEXT,
 created_at TEXT NOT NULL,
 started_at TEXT,
 finished_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_knowledge_index_jobs_v718_ws ON knowledge_index_jobs_v718(workspace_id, id);
CREATE INDEX IF NOT EXISTS idx_knowledge_archive_v7151_id_ws ON knowledge_archive_v7151(workspace_id, id);
