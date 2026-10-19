import time,keyring,streamlit as st
from concurrent.futures import ThreadPoolExecutor
from providers import PROVIDER_PRESETS,chat
from storage import load_config
st.set_page_config(page_title='Model Compare | PeaBox',page_icon='🔀',layout='wide');st.title('Model Compare Arena');config=load_config();enabled=[p for p in PROVIDER_PRESETS if config.get('providers',{}).get(p,{}).get('enabled',True)];n=st.slider('Models',2,4,2);spec=[]
for i,col in enumerate(st.columns(n)):
 with col:
  p=st.selectbox(f'Provider {i+1}',enabled,key=f'p{i}');m=st.text_input(f'Model {i+1}',config.get('providers',{}).get(p,{}).get('default_model',''),key=f'm{i}');spec.append((p,m))
prompt=st.text_area('Shared prompt',height=160)
def run(x):
 p,m=x;cfg=dict(config.get('providers',{}).get(p,{}));cfg.update(use_defaults=True,reasoning='Default');t=time.perf_counter();a,_=chat(p,m,[{'role':'user','content':prompt}],[],cfg,keyring.get_password('PeaBoxStreamlitLLM',p) or '');return a,time.perf_counter()-t
if st.button('Run comparison',type='primary',disabled=not prompt or any(not m for _,m in spec)):
 with ThreadPoolExecutor(max_workers=n) as ex:results=list(ex.map(run,spec))
 for col,(p,m),(answer,latency) in zip(st.columns(n),spec,results):
  with col:st.subheader(m);st.caption(f'{p} · {latency:.2f}s');st.markdown(answer);st.download_button('Download',answer,file_name=f'{m}.md',key='d'+m)
