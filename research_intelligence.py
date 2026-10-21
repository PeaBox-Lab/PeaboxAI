from __future__ import annotations
import re

def plan_queries(question, max_queries=4):
    q=(question or '').strip()
    if not q:return []
    parts=[x.strip(' ?.\t') for x in re.split(r'\b(?:and|versus|vs\.?|compare)\b|[;\n]+',q,flags=re.I) if x.strip()]
    out=[]
    for x in [q]+parts:
        if x and x.lower() not in {y.lower() for y in out}:out.append(x)
    return out[:max_queries]

def semantic_rerank(query, results):
    terms=set(re.findall(r'[a-z0-9]{3,}',(query or '').lower()))
    def score(r):
        text=((r.get('title') or '')+' '+(r.get('content') or '')).lower(); words=set(re.findall(r'[a-z0-9]{3,}',text))
        lexical=len(terms & words)/max(len(terms),1); richness=min(len(text)/4000,1)
        return lexical*0.9+richness*0.1
    return sorted((dict(r,_rerank_score=score(r)) for r in results),key=lambda x:x['_rerank_score'],reverse=True)

def evidence_gaps(question, results):
    text=' '.join((r.get('title','')+' '+r.get('content','')) for r in results).lower()
    terms=[x for x in re.findall(r'[a-z0-9]{4,}',(question or '').lower()) if x not in {'what','when','where','which','with','from','that','this','about'}]
    missing=[x for x in dict.fromkeys(terms) if x not in text]
    return missing[:8]

def claim_evidence_map(report, results):
    out=[]
    for i,s in enumerate([x.strip() for x in re.split(r'(?<=[.!?])\s+',report or '') if len(x.strip())>=8],1):
        cites=[int(n) for n in re.findall(r'\[(\d+)\]',s) if 1<=int(n)<=len(results)]
        out.append({'claim_no':i,'claim':s,'source_ids':cites,'supported':bool(cites)})
    return out

def source_passages(results,max_chars=6000):
    return [{'source_no':i,'title':r.get('title',''),'url':r.get('url',''),'passage':(r.get('content') or '')[:max_chars]} for i,r in enumerate(results,1)]
