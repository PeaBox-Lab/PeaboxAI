CREATE TABLE IF NOT EXISTS knowledge_archive_v7151(id INTEGER PRIMARY KEY AUTOINCREMENT,original_knowledge_id INTEGER NOT NULL,workspace_id INTEGER NOT NULL,name TEXT NOT NULL,content TEXT NOT NULL,reason TEXT NOT NULL,archived_at TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS idx_knowledge_archive_v7151_ws ON knowledge_archive_v7151(workspace_id,archived_at);
