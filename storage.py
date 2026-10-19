from __future__ import annotations
import json, sqlite3
from datetime import datetime
from pathlib import Path
APP_DIR=Path.home()/'.peabox_streamlit_llm'; APP_DIR.mkdir(parents=True,exist_ok=True)
DB_PATH=APP_DIR/'workbench.db'; CONFIG_PATH=APP_DIR/'config.json'
def connect():
 c=sqlite3.connect(DB_PATH); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON'); return c
def init_db():
 with connect() as c:
  c.execute("CREATE TABLE IF NOT EXISTS conversations(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT NOT NULL,provider TEXT,model TEXT,created_at TEXT NOT NULL,updated_at TEXT NOT NULL)")
  c.execute("CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY AUTOINCREMENT,conversation_id INTEGER NOT NULL,role TEXT NOT NULL,content TEXT NOT NULL,thinking TEXT DEFAULT '',created_at TEXT NOT NULL,FOREIGN KEY(conversation_id) REFERENCES conversations(id) ON DELETE CASCADE)")
  cols={x['name'] for x in c.execute('PRAGMA table_info(conversations)')}
  for name,ddl in [('pinned','INTEGER DEFAULT 0'),('archived','INTEGER DEFAULT 0'),('system_prompt',"TEXT DEFAULT ''")]:
   if name not in cols: c.execute(f'ALTER TABLE conversations ADD COLUMN {name} {ddl}')
def now(): return datetime.now().isoformat(timespec='seconds')
def new_conversation(title='New chat'):
 t=now()
 with connect() as c: return c.execute('INSERT INTO conversations(title,created_at,updated_at) VALUES(?,?,?)',(title,t,t)).lastrowid
def list_conversations(search='',archived=False):
 q='SELECT * FROM conversations WHERE archived=?'; a=[int(archived)]
 if search: q+=' AND title LIKE ?'; a.append(f'%{search}%')
 q+=' ORDER BY pinned DESC,updated_at DESC'
 with connect() as c:return [dict(x) for x in c.execute(q,a)]
def load_messages(cid):
 with connect() as c:return [dict(x) for x in c.execute('SELECT role,content,thinking,created_at FROM messages WHERE conversation_id=? ORDER BY id',(cid,))]
def add_message(cid,role,content,thinking=''):
 t=now()
 with connect() as c:c.execute('INSERT INTO messages(conversation_id,role,content,thinking,created_at) VALUES(?,?,?,?,?)',(cid,role,content,thinking,t));c.execute('UPDATE conversations SET updated_at=? WHERE id=?',(t,cid))
def update_conversation(cid,**values):
 allowed={'title','provider','model','pinned','archived','system_prompt'}; values={k:v for k,v in values.items() if k in allowed and v is not None}
 if not values:return
 with connect() as c:c.execute('UPDATE conversations SET '+','.join(f'{k}=?' for k in values)+' WHERE id=?',list(values.values())+[cid])
def delete_conversation(cid):
 with connect() as c:c.execute('DELETE FROM conversations WHERE id=?',(cid,))
def export_conversation(cid):
 with connect() as c:
  conv=dict(c.execute('SELECT * FROM conversations WHERE id=?',(cid,)).fetchone()); msgs=[dict(x) for x in c.execute('SELECT role,content,thinking,created_at FROM messages WHERE conversation_id=? ORDER BY id',(cid,))]
 return {'conversation':conv,'messages':msgs}
def load_config():
 try:return json.loads(CONFIG_PATH.read_text('utf-8')) if CONFIG_PATH.exists() else {}
 except Exception:return {}
def save_config(config):CONFIG_PATH.write_text(json.dumps(config,indent=2),'utf-8')

def init_productivity():
 with connect() as c:
  c.execute("CREATE TABLE IF NOT EXISTS workspaces(id INTEGER PRIMARY KEY,name TEXT UNIQUE,instructions TEXT DEFAULT '',default_provider TEXT DEFAULT '',default_model TEXT DEFAULT '')")
  c.execute("INSERT OR IGNORE INTO workspaces(id,name) VALUES(1,'General')")
  c.execute("CREATE TABLE IF NOT EXISTS prompts(id INTEGER PRIMARY KEY,title TEXT,category TEXT,body TEXT,favorite INTEGER DEFAULT 0)")
  c.execute("CREATE TABLE IF NOT EXISTS knowledge(id INTEGER PRIMARY KEY,workspace_id INTEGER,name TEXT,content TEXT,created_at TEXT)")
  c.execute("CREATE TABLE IF NOT EXISTS usage(id INTEGER PRIMARY KEY,provider TEXT,model TEXT,latency REAL,tokens INTEGER,created_at TEXT)")
def workspaces():
 with connect() as c:return [dict(x) for x in c.execute('SELECT * FROM workspaces ORDER BY name')]
def save_workspace(name,instructions='',provider='',model=''):
 with connect() as c:c.execute("INSERT INTO workspaces(name,instructions,default_provider,default_model) VALUES(?,?,?,?) ON CONFLICT(name) DO UPDATE SET instructions=excluded.instructions,default_provider=excluded.default_provider,default_model=excluded.default_model",(name,instructions,provider,model))
def prompts(q=''):
 with connect() as c:return [dict(x) for x in c.execute('SELECT * FROM prompts WHERE title LIKE ? OR body LIKE ? ORDER BY favorite DESC,title',(f'%{q}%',f'%{q}%'))]
def save_prompt(title,category,body):
 with connect() as c:c.execute('INSERT INTO prompts(title,category,body) VALUES(?,?,?)',(title,category,body))
def add_knowledge(wid,name,content):
 with connect() as c:c.execute('INSERT INTO knowledge(workspace_id,name,content,created_at) VALUES(?,?,?,?)',(wid,name,content,now()))
def knowledge(wid):
 with connect() as c:return [dict(x) for x in c.execute('SELECT id,name,length(content) size FROM knowledge WHERE workspace_id=?',(wid,))]
def retrieve(wid,q):
 words=[x.lower() for x in q.split() if len(x)>3][:10]
 with connect() as c:docs=[dict(x) for x in c.execute('SELECT name,content FROM knowledge WHERE workspace_id=?',(wid,))]
 ranked=sorted(((sum(d['content'].lower().count(w) for w in words),d) for d in docs),reverse=True,key=lambda x:x[0])
 return '\n\n'.join(f"SOURCE {d['name']}:\n{d['content'][:12000]}" for score,d in ranked[:5] if score)
def log_usage(provider,model,latency,chars):
 with connect() as c:c.execute('INSERT INTO usage(provider,model,latency,tokens,created_at) VALUES(?,?,?,?,?)',(provider,model,latency,chars//4,now()))
def usage():
 with connect() as c:return [dict(x) for x in c.execute('SELECT provider,model,count(*) requests,sum(tokens) tokens,round(avg(latency),2) latency FROM usage GROUP BY provider,model')]

def init_productivity_plus():
 with connect() as c:
  c.execute("CREATE TABLE IF NOT EXISTS artifacts(id INTEGER PRIMARY KEY,conversation_id INTEGER,title TEXT,kind TEXT,content TEXT,created_at TEXT)")
  c.execute("CREATE TABLE IF NOT EXISTS research_runs(id INTEGER PRIMARY KEY,query TEXT,provider TEXT,model TEXT,report TEXT,sources_json TEXT,created_at TEXT)")
  cols={x['name'] for x in c.execute('PRAGMA table_info(usage)')}
  if 'cost' not in cols:c.execute('ALTER TABLE usage ADD COLUMN cost REAL DEFAULT 0')
def save_artifact(cid,title,kind,content):
 with connect() as c:c.execute('INSERT INTO artifacts(conversation_id,title,kind,content,created_at) VALUES(?,?,?,?,?)',(cid,title,kind,content,now()))
def artifacts(cid=None):
 with connect() as c:
  q='SELECT * FROM artifacts';a=()
  if cid:q+=' WHERE conversation_id=?';a=(cid,)
  return [dict(x) for x in c.execute(q+' ORDER BY id DESC',a)]
def delete_artifact(aid):
 with connect() as c:c.execute('DELETE FROM artifacts WHERE id=?',(aid,))
def save_research(query,provider,model,report,sources_json):
 with connect() as c:c.execute('INSERT INTO research_runs(query,provider,model,report,sources_json,created_at) VALUES(?,?,?,?,?,?)',(query,provider,model,report,sources_json,now()))
def research_runs():
 with connect() as c:return [dict(x) for x in c.execute('SELECT * FROM research_runs ORDER BY id DESC')]
def usage_detailed():
 with connect() as c:return [dict(x) for x in c.execute('SELECT provider,model,count(*) requests,sum(tokens) tokens,round(avg(latency),2) latency,round(sum(coalesce(cost,0)),6) cost FROM usage GROUP BY provider,model ORDER BY requests DESC')]
