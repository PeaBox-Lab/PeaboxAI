
from __future__ import annotations
import re

def plan_queries(question,max_queries=4):
 q=(question or '').strip(); parts=[x.strip(' ?.\t') for x in re.split(r'\b(?:and|versus|vs\.?|compare)\b|[;\n]+',q,flags=re.I) if x.strip()];out=[]
 for x in [q]+parts:
  if x and x.lower() not in {y.lower() for y in out}:out.append(x)
 return out[:max_queries]
def rerank(query,results):
 terms=set(re.findall(r'[a-z0-9]{3,}',query.lower()))
 def score(r):
  words=set(re.findall(r'[a-z0-9]{3,}',((r.get('title') or '')+' '+(r.get('content') or '')).lower()));return len(terms&words)/max(len(terms),1)
 return sorted((dict(x,research_score=score(x)) for x in results),key=lambda x:x['research_score'],reverse=True)
def evidence_gaps(query,results):
 text=' '.join((x.get('title','')+' '+x.get('content','')).lower() for x in results);return [t for t in dict.fromkeys(re.findall(r'[a-z0-9]{4,}',query.lower())) if t not in text][:8]
def claim_map(report,n):
 out=[]
 for i,s in enumerate([x.strip() for x in re.split(r'(?<=[.!?])\s+',report or '') if len(x.strip())>=8],1):
  ids=[int(v) for v in re.findall(r'\[(\d+)\]',s) if 1<=int(v)<=n];out.append({'claim_no':i,'claim':s,'source_ids':ids,'supported':bool(ids)})
 return out
