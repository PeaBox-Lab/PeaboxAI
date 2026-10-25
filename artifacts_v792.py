
from __future__ import annotations
import difflib
from storage import connect,now

def ensure_version(artifact_id,content,note='Initial version'):
 with connect() as c:
  if not c.execute('SELECT 1 FROM artifact_versions WHERE artifact_id=?',(artifact_id,)).fetchone():c.execute('INSERT INTO artifact_versions(artifact_id,version_no,content,change_note,created_at) VALUES(?,?,?,?,?)',(artifact_id,1,content,note,now()))
def add_version(artifact_id,content,note=''):
 with connect() as c:
  n=c.execute('SELECT coalesce(max(version_no),0)+1 FROM artifact_versions WHERE artifact_id=?',(artifact_id,)).fetchone()[0];c.execute('INSERT INTO artifact_versions(artifact_id,version_no,content,change_note,created_at) VALUES(?,?,?,?,?)',(artifact_id,n,content,note,now()));return n
def versions(artifact_id):
 with connect() as c:return [dict(x) for x in c.execute('SELECT * FROM artifact_versions WHERE artifact_id=? ORDER BY version_no DESC',(artifact_id,))]
def unified_diff(a,b,from_name='previous',to_name='current'):return '\n'.join(difflib.unified_diff((a or '').splitlines(),(b or '').splitlines(),fromfile=from_name,tofile=to_name,lineterm=''))
