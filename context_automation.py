from __future__ import annotations
from token_adapters import token_count

def estimate_tokens(text, provider='', model=''): return token_count(text, provider, model)['tokens']

def context_strategy(history, system_text='', knowledge_text='', attachment_text='', prompt='', context_window=32768, reserved_output=4096, memory_text='', auto_memory=True, threshold=.72, keep_recent=6, provider='', model=''):
 available=max(int(context_window)-int(reserved_output),1)
 fixed=estimate_tokens(system_text,provider,model)+estimate_tokens(knowledge_text,provider,model)+estimate_tokens(attachment_text,provider,model)+estimate_tokens(prompt,provider,model)
 msg_tokens=[estimate_tokens(m.get('content',''),provider,model) for m in history]
 total=fixed+sum(msg_tokens)+(estimate_tokens(memory_text,provider,model) if memory_text else 0)
 utilisation=total/available
 use_memory=bool(auto_memory and memory_text and utilisation>=threshold)
 selected=list(history)
 trimmed=0
 if use_memory:
  recent=history[-keep_recent:]; selected=recent; trimmed=max(len(history)-len(recent),0)
  total=fixed+sum(estimate_tokens(m.get('content',''),provider,model) for m in selected)+estimate_tokens(memory_text,provider,model)
 while total>available and len(selected)>2:
  total-=estimate_tokens(selected.pop(0).get('content',''),provider,model);trimmed+=1
 return {'available':available,'projected':total,'utilisation':total/available,'use_memory':use_memory,'selected_history':selected,'trimmed_messages':trimmed,'status':'safe' if total/available<.70 else ('warning' if total/available<.90 else 'critical'),'provenance':token_count('',provider,model)['method']}

def request_preview(system_text, memory_text, knowledge_sources, attachments, history_count, strategy):
 return {'system_chars':len(system_text or ''),'memory_included':bool(strategy.get('use_memory') and memory_text),'knowledge_sources':list(knowledge_sources or []),'attachments':[x.get('name','') for x in attachments if x.get('included')],'history_messages_selected':len(strategy.get('selected_history',[])),'history_messages_trimmed':strategy.get('trimmed_messages',0),'projected_tokens':strategy.get('projected',0),'available_tokens':strategy.get('available',0),'token_provenance':strategy.get('provenance','character-estimate')}
