CREATE TABLE IF NOT EXISTS tool_permissions_v80(
 workspace_id INTEGER NOT NULL,
 tool_name TEXT NOT NULL,
 permission TEXT NOT NULL,
 updated_at TEXT NOT NULL,
 PRIMARY KEY(workspace_id, tool_name)
);

CREATE TABLE IF NOT EXISTS tools_audit_v80(
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 workspace_id INTEGER,
 tool_name TEXT NOT NULL,
 caller TEXT,
 arguments_json TEXT NOT NULL DEFAULT '{}',
 status TEXT NOT NULL,
 risk TEXT,
 result_summary TEXT,
 error TEXT,
 created_at TEXT NOT NULL,
 decided_at TEXT,
 finished_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_tools_audit_v80_ws_status ON tools_audit_v80(workspace_id, status, id);

CREATE TABLE IF NOT EXISTS tool_plugins_v80(
 name TEXT PRIMARY KEY,
 path TEXT,
 enabled INTEGER NOT NULL DEFAULT 1,
 status TEXT NOT NULL DEFAULT 'discovered',
 error TEXT,
 updated_at TEXT NOT NULL
);
