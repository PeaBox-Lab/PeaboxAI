from __future__ import annotations
from context_v79 import estimate_tokens

def token_count(text,provider='',model=''):
    """Stable adapter boundary. Falls back to PeaBox character estimation."""
    value=estimate_tokens(text or '')
    return {'tokens':int(value),'method':'character-estimate','provider':provider or 'unknown','model':model or 'unknown'}

def attachment_diagnostics(items,max_chars=120000):
    out=[]
    for item in items or []:
        content=item.get('content') or '';included=bool(item.get('included'));chars=len(content);used=min(chars,max_chars) if included else 0
        out.append({'name':item.get('name',''),'included':included,'characters':chars,'characters_used':used,'truncated':included and chars>max_chars,'omitted_characters':max(chars-max_chars,0) if included else 0})
    return out

def preview_health(projected,available,attachments):
    ratio=(projected/max(available,1));truncated=sum(1 for x in attachments if x.get('truncated'))
    return {'status':'safe' if ratio<.70 else ('warning' if ratio<.90 else 'critical'),'utilisation':ratio,'truncated_attachments':truncated}
