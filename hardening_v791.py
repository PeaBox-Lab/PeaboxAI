
from __future__ import annotations
import hashlib,re
from storage import connect,now
LOCAL_PROVIDER_KINDS={'direct_ollama','ssh_ollama'}
SECRET_PATTERNS=[
 ('private_key',re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',re.I)),
 ('api_key',re.compile(r'\b(?:sk-[A-Za-z0-9_-]{16,}|AIza[0-9A-Za-z_-]{20,})\b')),
 ('bearer',re.compile(r'\bBearer\s+[A-Za-z0-9._~-]{16,}',re.I)),
]
def provider_is_local(provider,presets):return presets.get(provider,{}).get('kind') in LOCAL_PROVIDER_KINDS
def privacy_decision(mode,provider,presets):
 local=provider_is_local(provider,presets)
 if mode=='local-only' and not local:return False,'Workspace policy allows only Direct Ollama or SSH Ollama.'
 if mode=='sensitive' and not local:return True,'Sensitive Workspace is being sent to a cloud/external provider.'
 return True,''
def scan_sensitive(text):
 found=[]
 for name,pattern in SECRET_PATTERNS:
  if pattern.search(text or ''):found.append(name)
 return found
def redact_preview(text):
 out=text or ''
 for name,p in SECRET_PATTERNS:out=p.sub(f'[REDACTED:{name}]',out)
 return out
def attachment_hash(name,content):return hashlib.sha256((name+'\0'+content).encode('utf-8','replace')).hexdigest()
def register_attachment(cid,name,content):
 h=attachment_hash(name,content)
 with connect() as c:c.execute('INSERT OR IGNORE INTO attachment_registry(conversation_id,name,content,content_hash,created_at) VALUES(?,?,?,?,?)',(cid,name,content,h,now()))
def attachments(cid):
 with connect() as c:return [dict(x) for x in c.execute('SELECT * FROM attachment_registry WHERE conversation_id=? ORDER BY id',(cid,))]
def set_attachment_included(aid,value):
 with connect() as c:c.execute('UPDATE attachment_registry SET included=? WHERE id=?',(int(value),aid))
def remove_attachment(aid):
 with connect() as c:c.execute('DELETE FROM attachment_registry WHERE id=?',(aid,))
def promote_attachment(aid,wid):
 with connect() as c:
  a=c.execute('SELECT * FROM attachment_registry WHERE id=?',(aid,)).fetchone()
  if not a:return None
  kid=c.execute('INSERT INTO knowledge(workspace_id,name,content) VALUES(?,?,?)',(wid,a['name'],a['content'])).lastrowid
  c.execute('UPDATE attachment_registry SET promoted_knowledge_id=? WHERE id=?',(kid,aid));return kid
def log_privacy(wid,provider,policy,outcome,detail=''):
 with connect() as c:c.execute('INSERT INTO privacy_events(workspace_id,provider,policy,outcome,detail,created_at) VALUES(?,?,?,?,?,?)',(wid,provider,policy,outcome,detail,now()))
def create_branch(source_cid,through_message_id=None):
 from storage import new_conversation,load_messages,add_message
 cid=new_conversation('Branch')
 for m in load_messages(source_cid):add_message(cid,m['role'],m['content'],m.get('thinking',''))
 with connect() as c:c.execute('INSERT INTO conversation_branches(source_conversation_id,branch_conversation_id,through_message_id,created_at) VALUES(?,?,?,?)',(source_cid,cid,through_message_id,now()))
 return cid
