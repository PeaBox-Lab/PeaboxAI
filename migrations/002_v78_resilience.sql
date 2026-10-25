
CREATE TABLE IF NOT EXISTS routing_profiles(
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 name TEXT UNIQUE NOT NULL,
 primary_provider TEXT NOT NULL,
 primary_model TEXT NOT NULL,
 fallback_json TEXT NOT NULL DEFAULT '[]',
 max_retries INTEGER NOT NULL DEFAULT 1,
 backoff_seconds REAL NOT NULL DEFAULT 1.0,
 enabled INTEGER NOT NULL DEFAULT 1,
 created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS routing_events(
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 profile_id INTEGER,
 provider TEXT NOT NULL,
 model TEXT NOT NULL,
 attempt INTEGER NOT NULL,
 outcome TEXT NOT NULL,
 error_type TEXT,
 error_message TEXT,
 elapsed_seconds REAL,
 created_at TEXT NOT NULL
);
