
from __future__ import annotations
import json,time
from dataclasses import dataclass
from reliability import logger
from storage import connect,now

RETRYABLE_TOKENS=('429','rate limit','timeout','timed out','502','503','504','connection reset','connection aborted','temporarily unavailable')
NON_RETRYABLE_TOKENS=('401','403','unauthorized','forbidden','invalid api key','authentication','bad request','400')

def classify_error(exc):
 text=str(exc).lower()
 if any(x in text for x in NON_RETRYABLE_TOKENS):return 'non_retryable'
 if any(x in text for x in RETRYABLE_TOKENS):return 'retryable'
 return 'unknown'

def routing_profiles():
 with connect() as c:return [dict(x) for x in c.execute('SELECT * FROM routing_profiles ORDER BY name')]
def save_profile(name,provider,model,fallbacks,max_retries,backoff,enabled=True):
 with connect() as c:c.execute("INSERT INTO routing_profiles(name,primary_provider,primary_model,fallback_json,max_retries,backoff_seconds,enabled,created_at) VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(name) DO UPDATE SET primary_provider=excluded.primary_provider,primary_model=excluded.primary_model,fallback_json=excluded.fallback_json,max_retries=excluded.max_retries,backoff_seconds=excluded.backoff_seconds,enabled=excluded.enabled",(name,provider,model,json.dumps(fallbacks),max_retries,backoff,int(enabled),now()))
def record_event(profile_id,provider,model,attempt,outcome,exc=None,elapsed=None):
 with connect() as c:c.execute('INSERT INTO routing_events(profile_id,provider,model,attempt,outcome,error_type,error_message,elapsed_seconds,created_at) VALUES(?,?,?,?,?,?,?,?,?)',(profile_id,provider,model,attempt,outcome,type(exc).__name__ if exc else None,str(exc)[:1000] if exc else None,elapsed,now()))
 logger().info('routing_event provider=%s model=%s attempt=%s outcome=%s error=%s',provider,model,attempt,outcome,type(exc).__name__ if exc else '')
def stream_with_resilience(route,messages,images,settings_for,key_for):
 from providers import stream_chat_events
 """Retry only before first output. Once output starts, preserve partial output and do not switch models silently."""
 targets=[{'provider':route['primary_provider'],'model':route['primary_model']}]+json.loads(route.get('fallback_json') or '[]')
 errors=[]
 for target_index,target in enumerate(targets):
  provider,model=target['provider'],target['model'];attempts=max(int(route.get('max_retries',1)),0)+1
  for attempt in range(1,attempts+1):
   started=time.perf_counter();emitted=False
   try:
    for event in stream_chat_events(provider,model,messages,images,settings_for(provider),key_for(provider)):
     if event.get('type')=='text':emitted=True
     event['route_provider']=provider;event['route_model']=model;event['route_attempt']=attempt;yield event
    record_event(route.get('id'),provider,model,attempt,'success',elapsed=time.perf_counter()-started);return
   except Exception as exc:
    classification=classify_error(exc);record_event(route.get('id'),provider,model,attempt,'partial_failure' if emitted else classification,exc,time.perf_counter()-started);errors.append(f'{provider}/{model}: {exc}')
    if emitted:raise RuntimeError('Stream interrupted after partial output; fallback was not attempted to avoid mixing model responses.') from exc
    if classification=='non_retryable':break
    if attempt<attempts:time.sleep(float(route.get('backoff_seconds',1.0))*(2**(attempt-1)))
 raise RuntimeError('All routing targets failed. '+' | '.join(errors))
