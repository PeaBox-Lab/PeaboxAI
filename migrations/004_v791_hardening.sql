
CREATE TABLE IF NOT EXISTS conversation_branches(
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 source_conversation_id INTEGER NOT NULL,
 branch_conversation_id INTEGER NOT NULL,
 through_message_id INTEGER,
 created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS attachment_registry(
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 conversation_id INTEGER NOT NULL,
 name TEXT NOT NULL,
 content TEXT NOT NULL,
 content_hash TEXT NOT NULL,
 included INTEGER NOT NULL DEFAULT 1,
 promoted_knowledge_id INTEGER,
 created_at TEXT NOT NULL,
 UNIQUE(conversation_id,content_hash)
);
CREATE TABLE IF NOT EXISTS privacy_events(
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 workspace_id INTEGER,
 provider TEXT,
 policy TEXT,
 outcome TEXT NOT NULL,
 detail TEXT,
 created_at TEXT NOT NULL
);
