from __future__ import annotations
import re
from difflib import SequenceMatcher
from knowledge_intelligence import fingerprint

def normalize(text): return re.sub(r'\s+',' ',(text or '').strip().lower())
def similarity(a,b):
 a,b=normalize(a),normalize(b)
 if not a or not b:return 0.0
 if a==b:return 1.0
 return SequenceMatcher(None,a,b,autojunk=False).ratio()
def duplicate_clusters(docs,near_threshold=.92):
 docs=list(docs or []);used=set();clusters=[]
 for i,a in enumerate(docs):
  if i in used:continue
  group=[dict(a,similarity=1.0,duplicate_type='canonical')];used.add(i)
  ah=fingerprint(a.get('content') or '')
  for j in range(i+1,len(docs)):
   if j in used:continue
   b=docs[j];bh=fingerprint(b.get('content') or '')
   score=1.0 if ah==bh else similarity(a.get('content'),b.get('content'))
   if score>=near_threshold:
    group.append(dict(b,similarity=score,duplicate_type='exact' if score==1 else 'near'));used.add(j)
  if len(group)>1:clusters.append(group)
 return clusters
def metadata(doc,catalog=None):
 content=doc.get('content') or '';cat=catalog or {}
 return {'id':doc.get('id'),'name':doc.get('name',''),'characters':len(content),'fingerprint':fingerprint(content),'status':cat.get('status','new'),'indexed_at':cat.get('indexed_at'),'source_type':doc.get('source_type') or 'knowledge','source_uri':doc.get('source_uri') or '','modified_at':doc.get('modified_at') or ''}
def stale_ids(docs,catalog_by_id):
 out=[]
 for d in docs:
  cat=catalog_by_id.get(d.get('id'))
  if not cat or cat.get('content_hash')!=fingerprint(d.get('content') or ''):out.append(d.get('id'))
 return out
