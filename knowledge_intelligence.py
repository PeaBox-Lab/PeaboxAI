
from __future__ import annotations
import hashlib,re

def fingerprint(content):return hashlib.sha256((content or '').encode('utf-8','replace')).hexdigest()
def document_status(content,indexed_hash):
 current=fingerprint(content);return ('indexed' if indexed_hash==current else 'stale'),current
def search_documents(query,docs):
 terms=set(re.findall(r'[a-z0-9]{3,}',(query or '').lower()));out=[]
 for d in docs:
  text=((d.get('name') or '')+' '+(d.get('content') or '')).lower();score=sum(1 for t in terms if t in text)
  if score:out.append(dict(d,score=score))
 return sorted(out,key=lambda x:x['score'],reverse=True)
def workspace_stats(docs):
 return {'documents':len(docs),'characters':sum(len(d.get('content') or '') for d in docs),'duplicates':len(docs)-len({fingerprint(d.get('content') or '') for d in docs})}
