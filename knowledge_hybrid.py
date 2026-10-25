
from __future__ import annotations
import math,time,requests
from knowledge_v77 import search as fts_search

def _words(text):return set(w.lower() for w in (text or '').split() if len(w)>2)
def keyword_search(wid,query,docs,limit=6):
 q=_words(query);rank=[]
 for d in docs:
  score=len(q & _words(d.get('content','')))
  if score:rank.append({'source_name':d['name'],'content':d['content'][:12000],'chunk_no':0,'score':-float(score),'mode':'keyword'})
 return sorted(rank,key=lambda x:x['score'])[:limit]
def retrieve(wid,query,mode,docs,limit=6):
 started=time.perf_counter();hits=[]
 if mode in ('fts5','hybrid'):hits=fts_search(wid,query,limit*2)
 if not hits or mode=='keyword':hits=keyword_search(wid,query,docs,limit)
 for h in hits:h['mode']=mode
 return hits[:limit],(time.perf_counter()-started)*1000
