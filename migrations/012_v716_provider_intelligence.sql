CREATE TABLE IF NOT EXISTS model_capabilities_v716(
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 provider TEXT NOT NULL,
 model TEXT NOT NULL,
 capabilities_json TEXT NOT NULL DEFAULT '[]',
 context_window INTEGER NOT NULL DEFAULT 32768,
 capability_source TEXT NOT NULL DEFAULT 'heuristic',
 confidence TEXT NOT NULL DEFAULT 'low',
 updated_at TEXT NOT NULL,
 UNIQUE(provider, model)
);
CREATE INDEX IF NOT EXISTS idx_model_capabilities_v716_provider ON model_capabilities_v716(provider, updated_at);

CREATE TABLE IF NOT EXISTS routing_decisions_v716(
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 task TEXT NOT NULL DEFAULT 'auto-route',
 needs_json TEXT NOT NULL DEFAULT '[]',
 chosen_provider TEXT,
 chosen_model TEXT,
 ranked_json TEXT NOT NULL DEFAULT '[]',
 created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_routing_decisions_v716_created ON routing_decisions_v716(created_at);

CREATE INDEX IF NOT EXISTS idx_provider_health_provider_checked ON provider_health(provider, checked_at);
