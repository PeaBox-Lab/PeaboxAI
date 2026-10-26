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


def shingles(text,size=3):
 words=normalize(text).split();return {tuple(words[i:i+size]) for i in range(max(len(words)-size+1,0))}
def blocked_candidate_pairs(docs,min_shared=2):
 docs=list(docs or []);index={};pairs=set()
 for i,d in enumerate(docs):
  toks=sorted(set(normalize(d.get('content') or '').split()))
  keys=set(toks[:12])
  for key in keys:
   for j in index.get(key,[]):
    pairs.add((j,i))
   index.setdefault(key,[]).append(i)
 return sorted(pairs)
def duplicate_clusters_blocked(docs,near_threshold=.92):
 docs=list(docs or []);parents=list(range(len(docs)))
 def find(x):
  while parents[x]!=x: parents[x]=parents[parents[x]];x=parents[x]
  return x
 def union(a,b):
  a,b=find(a),find(b)
  if a!=b:parents[b]=a
 hashes={}
 for i,d in enumerate(docs):hashes.setdefault(fingerprint(d.get('content') or ''),[]).append(i)
 for ids in hashes.values():
  for j in ids[1:]:union(ids[0],j)
 exact_pairs={(min(a,b),max(a,b)) for ids in hashes.values() for a in ids for b in ids if a<b}
 for i,j in blocked_candidate_pairs(docs):
  if (i,j) in exact_pairs:continue
  if similarity(docs[i].get('content'),docs[j].get('content'))>=near_threshold:union(i,j)
 groups={}
 for i in range(len(docs)):groups.setdefault(find(i),[]).append(i)
 out=[]
 for ids in groups.values():
  if len(ids)<2:continue
  base=ids[0];g=[dict(docs[base],similarity=1.0,duplicate_type='canonical')]
  for j in ids[1:]:
   score=1.0 if fingerprint(docs[base].get('content') or '')==fingerprint(docs[j].get('content') or '') else similarity(docs[base].get('content'),docs[j].get('content'))
   g.append(dict(docs[j],similarity=score,duplicate_type='exact' if score==1 else 'near'))
  out.append(g)
 return out
def paginate(items,page=1,page_size=50):
 items=list(items or []);page_size=max(int(page_size),1);pages=max((len(items)+page_size-1)//page_size,1);page=min(max(int(page),1),pages);start=(page-1)*page_size
 return items[start:start+page_size],{'page':page,'page_size':page_size,'pages':pages,'total':len(items),'start':start+1 if items else 0,'end':min(start+page_size,len(items))}
def duplicate_resolution_plan(group,canonical_id):
 ids=[x.get('id') for x in group];
 if canonical_id not in ids:raise ValueError('Canonical document must belong to the duplicate group')
 return {'canonical_id':canonical_id,'duplicate_ids':[x for x in ids if x!=canonical_id],'count':max(len(ids)-1,0)}
