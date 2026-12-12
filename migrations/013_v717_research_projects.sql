CREATE TABLE IF NOT EXISTS research_projects_v717(
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 workspace_id INTEGER NOT NULL,
 title TEXT NOT NULL,
 question TEXT NOT NULL,
 status TEXT NOT NULL DEFAULT 'active',
 created_at TEXT NOT NULL,
 updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_research_projects_v717_ws ON research_projects_v717(workspace_id, status, updated_at);
CREATE INDEX IF NOT EXISTS idx_research_passages_v711_run ON research_passages_v711(research_run_id, source_no);
CREATE INDEX IF NOT EXISTS idx_research_runs_v710_backup ON research_runs_v710(workspace_id, created_at);
