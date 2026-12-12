
from __future__ import annotations
import json
import sqlite3
from datetime import datetime
from pathlib import Path

import os

# PEABOX_APP_DIR override (v8.0.0): lets sandbox workers and tests point at an
# isolated profile instead of the real home directory. Unset = historical path.
APP_DIR = Path(os.environ["PEABOX_APP_DIR"]) if os.environ.get("PEABOX_APP_DIR") else Path.home() / ".peabox_streamlit_llm"
APP_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = APP_DIR / "workbench.db"
CONFIG_PATH = APP_DIR / "config.json"


def connect():
    con = sqlite3.connect(DB_PATH, timeout=30)
    con.row_factory = sqlite3.Row
    # WAL + busy timeout: Streamlit reruns can briefly overlap connections;
    # foreign keys make the declared REFERENCES actually enforceable.
    # Each pragma is best-effort (e.g. WAL unavailable on some filesystems).
    for pragma in ("PRAGMA journal_mode=WAL", "PRAGMA busy_timeout=5000", "PRAGMA foreign_keys=ON"):
        try:
            con.execute(pragma)
        except sqlite3.Error:
            pass
    return con


def init_db():
    with connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS conversations(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            provider TEXT,
            model TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS messages(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            thinking TEXT DEFAULT '',
            created_at TEXT NOT NULL,
            FOREIGN KEY(conversation_id) REFERENCES conversations(id)
        )""")


def new_conversation(title="New chat"):
    now = datetime.now().isoformat(timespec="seconds")
    with connect() as con:
        cur = con.execute(
            "INSERT INTO conversations(title, created_at, updated_at) VALUES(?,?,?)",
            (title, now, now),
        )
        return cur.lastrowid


def list_conversations():
    with connect() as con:
        return [dict(r) for r in con.execute(
            "SELECT * FROM conversations ORDER BY updated_at DESC"
        ).fetchall()]


def load_messages(conversation_id):
    with connect() as con:
        return [dict(r) for r in con.execute(
            "SELECT role, content, thinking, created_at FROM messages WHERE conversation_id=? ORDER BY id",
            (conversation_id,),
        ).fetchall()]


def add_message(conversation_id, role, content, thinking=""):
    now = datetime.now().isoformat(timespec="seconds")
    with connect() as con:
        con.execute(
            "INSERT INTO messages(conversation_id, role, content, thinking, created_at) VALUES(?,?,?,?,?)",
            (conversation_id, role, content, thinking, now),
        )
        con.execute("UPDATE conversations SET updated_at=? WHERE id=?", (now, conversation_id))


def update_conversation(conversation_id, title=None, provider=None, model=None):
    fields, values = [], []
    for name, value in (("title", title), ("provider", provider), ("model", model)):
        if value is not None:
            fields.append(f"{name}=?")
            values.append(value)
    if not fields:
        return
    values.append(conversation_id)
    with connect() as con:
        con.execute(f"UPDATE conversations SET {', '.join(fields)} WHERE id=?", values)


def delete_conversation(conversation_id):
    with connect() as con:
        con.execute("DELETE FROM messages WHERE conversation_id=?", (conversation_id,))
        con.execute("DELETE FROM conversations WHERE id=?", (conversation_id,))


def load_config():
    if not CONFIG_PATH.exists():
        return {}
    try:
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save_config(config):
    CONFIG_PATH.write_text(json.dumps(config, indent=2), encoding="utf-8")

def init_v7():
 with connect() as c:
  c.executescript("""
  CREATE TABLE IF NOT EXISTS workspaces(id INTEGER PRIMARY KEY,name TEXT UNIQUE,instructions TEXT DEFAULT '');
  CREATE TABLE IF NOT EXISTS prompts(id INTEGER PRIMARY KEY,title TEXT,category TEXT,body TEXT,favorite INTEGER DEFAULT 0);
  CREATE TABLE IF NOT EXISTS knowledge(id INTEGER PRIMARY KEY,workspace_id INTEGER,name TEXT,content TEXT);
  CREATE TABLE IF NOT EXISTS artifacts(id INTEGER PRIMARY KEY,conversation_id INTEGER,title TEXT,kind TEXT,content TEXT,created_at TEXT);
  CREATE TABLE IF NOT EXISTS presets(id INTEGER PRIMARY KEY,name TEXT UNIQUE,system_prompt TEXT,temperature REAL,top_p REAL,reasoning TEXT,max_tokens INTEGER);
  CREATE TABLE IF NOT EXISTS favorites(provider TEXT,model TEXT,PRIMARY KEY(provider,model));
  CREATE TABLE IF NOT EXISTS usage_v7(id INTEGER PRIMARY KEY,provider TEXT,model TEXT,latency REAL,tokens INTEGER,cost REAL DEFAULT 0,created_at TEXT);
  CREATE TABLE IF NOT EXISTS benchmarks(id INTEGER PRIMARY KEY,name TEXT,provider TEXT,model TEXT,prompt TEXT,response TEXT,latency REAL,score INTEGER DEFAULT 0,created_at TEXT);
  """)
  c.execute("INSERT OR IGNORE INTO workspaces(id,name) VALUES(1,'General')")
def rows(sql,args=()):
 with connect() as c:return [dict(x) for x in c.execute(sql,args)]
def run(sql,args=()):
 with connect() as c:c.execute(sql,args)

def init_v72():
 with connect() as c:
  c.execute("""CREATE TABLE IF NOT EXISTS research_runs_v72(
   id INTEGER PRIMARY KEY AUTOINCREMENT, workspace_id INTEGER, question TEXT NOT NULL,
   provider TEXT, model TEXT, search_options TEXT, sources_json TEXT NOT NULL,
   report TEXT NOT NULL, citations_json TEXT, created_at TEXT NOT NULL)""")
def save_research_v72(workspace_id,question,provider,model,options,sources,report,citations):
 import json
 with connect() as c:c.execute('INSERT INTO research_runs_v72(workspace_id,question,provider,model,search_options,sources_json,report,citations_json,created_at) VALUES(?,?,?,?,?,?,?,?,?)',(workspace_id,question,provider,model,json.dumps(options),json.dumps(sources),report,json.dumps(citations),now()))
def list_research_v72():
 with connect() as c:return [dict(x) for x in c.execute('SELECT * FROM research_runs_v72 ORDER BY id DESC')]

def init_v74():
 with connect() as c:
  c.execute("""CREATE TABLE IF NOT EXISTS stream_metrics(
   id INTEGER PRIMARY KEY AUTOINCREMENT, provider TEXT, model TEXT,
   time_to_first_token REAL, total_seconds REAL, estimated_output_tokens INTEGER,
   estimated_tokens_per_second REAL, stopped INTEGER DEFAULT 0, created_at TEXT NOT NULL)""")

def init_v75():
 with connect() as c:
  c.execute("""CREATE TABLE IF NOT EXISTS request_metrics_v75(
   id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id INTEGER, workspace_id INTEGER,
   provider TEXT, model TEXT, status TEXT NOT NULL, input_tokens INTEGER, output_tokens INTEGER,
   total_tokens INTEGER, token_source TEXT, estimated INTEGER DEFAULT 1, cost REAL,
   currency TEXT DEFAULT 'USD', cost_source TEXT, time_to_first_token REAL, total_seconds REAL,
   tokens_per_second REAL, finish_reason TEXT, error_type TEXT, error_message TEXT,
   created_at TEXT NOT NULL)""")
def log_request_v75(**m):
 cols=['conversation_id','workspace_id','provider','model','status','input_tokens','output_tokens','total_tokens','token_source','estimated','cost','currency','cost_source','time_to_first_token','total_seconds','tokens_per_second','finish_reason','error_type','error_message','created_at']
 vals=[m.get(x) for x in cols]
 with connect() as c:c.execute('INSERT INTO request_metrics_v75('+','.join(cols)+') VALUES('+','.join('?' for _ in cols)+')',vals)
def request_metrics_v75(limit=500):
 with connect() as c:return [dict(x) for x in c.execute('SELECT * FROM request_metrics_v75 ORDER BY id DESC LIMIT ?',(limit,))]

def init_v76():
 with connect() as c:
  c.execute("""CREATE TABLE IF NOT EXISTS benchmark_suites_v76(
   id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT UNIQUE NOT NULL,description TEXT DEFAULT '',created_at TEXT NOT NULL)""")
  c.execute("""CREATE TABLE IF NOT EXISTS benchmark_cases_v76(
   id INTEGER PRIMARY KEY AUTOINCREMENT,suite_id INTEGER NOT NULL,name TEXT NOT NULL,prompt TEXT NOT NULL,
   check_type TEXT DEFAULT 'none',check_config TEXT DEFAULT '{}',created_at TEXT NOT NULL,
   FOREIGN KEY(suite_id) REFERENCES benchmark_suites_v76(id) ON DELETE CASCADE)""")
  c.execute("""CREATE TABLE IF NOT EXISTS benchmark_runs_v76(
   id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,suite_id INTEGER NOT NULL,repeats INTEGER NOT NULL,
   started_at TEXT NOT NULL,completed_at TEXT,status TEXT NOT NULL)""")
  c.execute("""CREATE TABLE IF NOT EXISTS benchmark_results_v76(
   id INTEGER PRIMARY KEY AUTOINCREMENT,run_id INTEGER NOT NULL,case_id INTEGER NOT NULL,provider TEXT NOT NULL,model TEXT NOT NULL,
   repeat_no INTEGER NOT NULL,status TEXT NOT NULL,response TEXT DEFAULT '',latency REAL,time_to_first_token REAL,
   output_tokens INTEGER,tokens_per_second REAL,check_passed INTEGER,check_detail TEXT DEFAULT '',human_score INTEGER DEFAULT 0,
   error_message TEXT DEFAULT '',created_at TEXT NOT NULL)""")
  c.execute("INSERT OR IGNORE INTO benchmark_suites_v76(name,description,created_at) VALUES('Core Reliability','General instruction following and structured-output checks',?)",(now(),))
  sid=c.execute("SELECT id FROM benchmark_suites_v76 WHERE name='Core Reliability'").fetchone()[0]
  if not c.execute('SELECT 1 FROM benchmark_cases_v76 WHERE suite_id=?',(sid,)).fetchone():
   cases=[('Concise Summary','Summarise why reproducible benchmarks matter for comparing language models in exactly three bullet points.','contains','{"values":["benchmark","model"]}'),('Strict JSON','Return only JSON with keys title, priority, and risks. title must be a string, priority one of low/medium/high, and risks an array of strings. Use this scenario: a production database migration has no tested rollback plan.','json_schema','{"type":"object","properties":{"title":{"type":"string"},"priority":{"type":"string","enum":["low","medium","high"]},"risks":{"type":"array","items":{"type":"string"}}},"required":["title","priority","risks"],"additionalProperties":false}'),('Instruction Following','Answer with exactly the word PEABOX and nothing else.','exact','{"value":"PEABOX"}')]
   for n,p,ct,cc in cases:c.execute('INSERT INTO benchmark_cases_v76(suite_id,name,prompt,check_type,check_config,created_at) VALUES(?,?,?,?,?,?)',(sid,n,p,ct,cc,now()))
def benchmark_suites_v76():
 with connect() as c:return [dict(x) for x in c.execute('SELECT * FROM benchmark_suites_v76 ORDER BY name')]
def benchmark_cases_v76(sid):
 with connect() as c:return [dict(x) for x in c.execute('SELECT * FROM benchmark_cases_v76 WHERE suite_id=? ORDER BY id',(sid,))]
def create_benchmark_run_v76(name,sid,repeats):
 with connect() as c:return c.execute('INSERT INTO benchmark_runs_v76(name,suite_id,repeats,started_at,status) VALUES(?,?,?,?,?)',(name,sid,repeats,now(),'running')).lastrowid
def finish_benchmark_run_v76(rid,status='completed'):
 with connect() as c:c.execute('UPDATE benchmark_runs_v76 SET status=?,completed_at=? WHERE id=?',(status,now(),rid))
def add_benchmark_result_v76(**m):
 cols=['run_id','case_id','provider','model','repeat_no','status','response','latency','time_to_first_token','output_tokens','tokens_per_second','check_passed','check_detail','human_score','error_message','created_at'];vals=[m.get(x) for x in cols]
 with connect() as c:c.execute('INSERT INTO benchmark_results_v76('+','.join(cols)+') VALUES('+','.join('?' for _ in cols)+')',vals)
def benchmark_results_v76(rid=None):
 with connect() as c:
  if rid:return [dict(x) for x in c.execute('SELECT r.*,c.name case_name FROM benchmark_results_v76 r JOIN benchmark_cases_v76 c ON c.id=r.case_id WHERE run_id=? ORDER BY r.id',(rid,))]
  return [dict(x) for x in c.execute('SELECT r.*,c.name case_name FROM benchmark_results_v76 r JOIN benchmark_cases_v76 c ON c.id=r.case_id ORDER BY r.id DESC LIMIT 1000')]
def benchmark_runs_v76():
 with connect() as c:return [dict(x) for x in c.execute('SELECT r.*,s.name suite_name FROM benchmark_runs_v76 r JOIN benchmark_suites_v76 s ON s.id=r.suite_id ORDER BY r.id DESC')]
def save_benchmark_suite_v76(name,description,cases):
 import json
 with connect() as c:
  cur=c.execute('INSERT INTO benchmark_suites_v76(name,description,created_at) VALUES(?,?,?)',(name,description,now()));sid=cur.lastrowid
  for case in cases:c.execute('INSERT INTO benchmark_cases_v76(suite_id,name,prompt,check_type,check_config,created_at) VALUES(?,?,?,?,?,?)',(sid,case['name'],case['prompt'],case.get('check_type','none'),json.dumps(case.get('check_config',{})),now()))
 return sid

# Shared timestamp helper for migrations and post-v7 modules.
def now():
    return datetime.now().isoformat(timespec="seconds")
