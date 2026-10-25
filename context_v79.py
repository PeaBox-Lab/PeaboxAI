
from __future__ import annotations
import hashlib,re
from dataclasses import dataclass
@dataclass
class ContextPart:
 name:str; text:str; estimated_tokens:int=0
 def __post_init__(self): self.estimated_tokens=max(len(self.text or '')//4,1) if self.text else 0

def estimate_tokens(text): return max(len(text or '')//4,1) if text else 0
def budget(parts,context_window,reserved_output):
 used=sum(p.estimated_tokens for p in parts);available=max(context_window-reserved_output,0);ratio=used/max(available,1)
 status='safe' if ratio<.70 else ('warning' if ratio<.90 else 'critical')
 return {'used':used,'available':available,'context_window':context_window,'reserved_output':reserved_output,'utilisation':ratio,'status':status,'parts':{p.name:p.estimated_tokens for p in parts},'provenance':'character-estimate'}
def trim_history(messages,target_tokens,keep_recent=6):
 recent=messages[-keep_recent:];older=messages[:-keep_recent];kept=[];used=sum(estimate_tokens(x.get('content','')) for x in recent)
 for m in reversed(older):
  t=estimate_tokens(m.get('content',''))
  if used+t>target_tokens:break
  kept.append(m);used+=t
 return list(reversed(kept))+recent
def fingerprint(name,content):return hashlib.sha256((name+'\0'+content).encode('utf-8','replace')).hexdigest()
def knowledge_ids(hits):return {f'K{i}':h for i,h in enumerate(hits,1)}
def knowledge_pack(hits):
 mapped=knowledge_ids(hits);blocks=[]
 for kid,h in mapped.items():blocks.append(f"[{kid}] SOURCE: {h['source_name']} · chunk {h.get('chunk_no',0)}\n{h['content']}")
 return '\n\n'.join(blocks),mapped
def cited_knowledge(text):return sorted(set(re.findall(r'\[(K\d+)\]',text or '')))
def citation_issues(text,mapped):
 cited=cited_knowledge(text);return cited,[x for x in cited if x not in mapped]
