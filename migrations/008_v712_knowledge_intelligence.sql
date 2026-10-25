
CREATE TABLE IF NOT EXISTS knowledge_catalog_v712(id INTEGER PRIMARY KEY AUTOINCREMENT,knowledge_id INTEGER UNIQUE NOT NULL,workspace_id INTEGER NOT NULL,content_hash TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'indexed',indexed_at TEXT,error_message TEXT,created_at TEXT NOT NULL,updated_at TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS idx_knowledge_catalog_v712_workspace ON knowledge_catalog_v712(workspace_id,status);
