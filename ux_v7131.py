from __future__ import annotations

def provider_state(provider,settings,models,key=''):
    enabled=bool(settings.get('enabled',True)); discovered=len(models or {})
    if not enabled:return {'status':'disabled','label':'Disabled','ready':False}
    if discovered:return {'status':'ready','label':f'Ready · {discovered} model(s)','ready':True}
    kind='local' if provider in {'Direct Ollama','SSH Ollama'} else 'cloud'
    configured=bool(settings.get('host')) if provider=='SSH Ollama' else bool(settings.get('base_url'))
    if kind=='cloud' and provider not in {'LiteLLM','Open WebUI','Custom OpenAI-compatible'}:configured=configured and bool(key)
    return {'status':'configured' if configured else 'setup','label':'Configured · discover models' if configured else 'Setup required','ready':False}

def knowledge_summary(workspace,docs,enabled=True):
    return {'workspace':workspace.get('name','General'),'documents':len(docs),'enabled':bool(enabled),'label':f"Knowledge {'On' if enabled else 'Off'} · {len(docs)} docs"}

def attachment_summary(items):
    active=[x for x in items if x.get('included')];return {'total':len(items),'included':len(active),'characters':sum(len(x.get('content') or '') for x in active)}
