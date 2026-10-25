
from __future__ import annotations
import re
from storage import connect

def chunk(text,size=3500,overlap=500):
 text=text or '';out=[];start=0
 while start<len(text):
  out.append(text[start:start+size]);start+=max(size-overlap,1)
 return out

def init_fts():
 with connect() as c:
  try:c.execute("CREATE VIRTUAL TABLE IF NOT EXISTS knowledge_fts USING fts5(source_name,content,workspace_id UNINDEXED,knowledge_id UNINDEXED,chunk_no UNINDEXED)");return True
  except Exception:return False

def rebuild_workspace(wid):
 if not init_fts():return False
 with connect() as c:
  c.execute('DELETE FROM knowledge_fts WHERE workspace_id=?',(wid,))
  docs=c.execute('SELECT id,name,content FROM knowledge WHERE workspace_id=?',(wid,)).fetchall()
  for d in docs:
   for i,text in enumerate(chunk(d['content'])):c.execute('INSERT INTO knowledge_fts(source_name,content,workspace_id,knowledge_id,chunk_no) VALUES(?,?,?,?,?)',(d['name'],text,wid,d['id'],i))
 return True

def search(wid,query,limit=6):
 if not init_fts():return []
 terms=[w for w in re.findall(r'[A-Za-z0-9_]+',query) if len(w)>2][:12]
 if not terms:return []
 expr=' OR '.join('"'+w.replace('"','""')+'"' for w in terms)
 with connect() as c:
  return [dict(x) for x in c.execute('SELECT source_name,content,chunk_no,bm25(knowledge_fts) score FROM knowledge_fts WHERE knowledge_fts MATCH ? AND workspace_id=? ORDER BY score LIMIT ?',(expr,wid,limit))]
