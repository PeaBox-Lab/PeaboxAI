
from __future__ import annotations
import json,time
from jsonschema import validate,ValidationError,SchemaError
from providers import stream_chat_events

from checks import check_response

def run_trial(provider,model,prompt,settings,key):
    started=time.perf_counter();first=None;parts=[];usage={}
    for event in stream_chat_events(provider,model,[{'role':'user','content':prompt}],[],settings,key):
        if event.get('type')=='text':
            if first is None:first=time.perf_counter()
            parts.append(event.get('text',''))
        elif event.get('type')=='usage':usage.update(event)
    elapsed=max(time.perf_counter()-started,.001);ttft=(first-started) if first else None;text=''.join(parts);out=usage.get('output_tokens');estimated=not isinstance(out,int);out=out if isinstance(out,int) else max(len(text)//4,1);tps=out/max(elapsed-(ttft or 0),.001)
    return {'response':text,'latency':elapsed,'ttft':ttft,'output_tokens':out,'tps':tps,'estimated':estimated}
