
from navigation import render_sidebar
import json,keyring,time,streamlit as st
from providers import PROVIDER_PRESETS,discover_models
from resilience import *
from reliability import migrate
from storage import *
st.set_page_config(page_title='Routing | PeaBox',page_icon='🛣️',layout='wide');init_db();migrate();st.title('Resilient Routing v7.8');st.caption('Opt-in retries and ordered fallback. PeaBox never switches models after partial output has started.')
render_sidebar('Resilient Routing')
config=load_config();enabled=[p for p in PROVIDER_PRESETS if config.get('providers',{}).get(p,{}).get('enabled',True)];profiles=routing_profiles();tab1,tab2,tab3=st.tabs(['Profiles','Provider Health','Routing Log'])
with tab1:
 name=st.text_input('Profile name','Reliable General');p=st.selectbox('Primary provider',enabled);model=st.text_input('Primary model',config.get('providers',{}).get(p,{}).get('default_model',''));retries=st.slider('Retries before fallback',0,3,1);backoff=st.number_input('Initial backoff seconds',0.25,10.0,1.0,.25);st.subheader('Ordered fallbacks');fallbacks=[]
 for i in range(2):
  a,b=st.columns(2);fp=a.selectbox(f'Fallback provider {i+1}',['None']+enabled,key=f'fp{i}');fm=b.text_input(f'Fallback model {i+1}',key=f'fm{i}')
  if fp!='None' and fm:fallbacks.append({'provider':fp,'model':fm})
 if st.button('Save routing profile',type='primary',disabled=not name or not model):save_profile(name,p,model,fallbacks,retries,backoff);st.success('Routing profile saved.');st.rerun()
 for r in routing_profiles():st.json({'name':r['name'],'primary':f"{r['primary_provider']} / {r['primary_model']}",'fallbacks':json.loads(r['fallback_json']),'retries':r['max_retries'],'backoff':r['backoff_seconds']})
with tab2:
 if st.button('Run provider health checks',type='primary'):
  from provider_intelligence import check_provider_health,cache_capabilities,infer_capabilities
  for provider in enabled:
   cfg=config.get('providers',{}).get(provider,{});started=time.perf_counter()
   try:
    result=check_provider_health(provider,cfg,keyring.get_password('PeaBoxStreamlitLLM',provider) or '')
    if result['status']=='healthy':
     models=result['models'];cache_capabilities([infer_capabilities(provider,m.id,m) for m in models])
     st.success(f"{provider}: healthy · {len(models)} models · {(time.perf_counter()-started)*1000:.0f} ms")
    else:st.error(f"{provider}: {result.get('error')}")
   except Exception as e:st.error(f'{provider}: {e}')
 from provider_intelligence import health_history,health_summaries
 summaries=health_summaries(enabled)
 for provider,summary in summaries.items():
  rate=summary['success_rate'];st.caption(f"{provider}: last={summary['last_status']} · success={('%.0f%%'%(rate*100)) if rate is not None else '—'} · checks={summary['checks']} · avg latency={('%.0f ms'%summary['avg_latency_ms']) if summary['avg_latency_ms'] is not None else '—'}")
 history=health_history(limit=100)
 if history:st.dataframe(history,use_container_width=True,hide_index=True)
 else:st.info('No recorded health checks yet. Chat completions and the button above record history here.')
with tab3:
 events=rows('SELECT * FROM routing_events ORDER BY id DESC LIMIT 200')
 if events:st.dataframe(events,use_container_width=True,hide_index=True)
 else:st.info('Routing events appear after a profile is used by the resilient-routing API.')
