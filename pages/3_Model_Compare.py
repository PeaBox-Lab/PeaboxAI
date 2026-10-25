
from navigation import render_sidebar
import time,keyring,streamlit as st
from concurrent.futures import ThreadPoolExecutor
from providers import PROVIDER_PRESETS,chat
from storage import load_config
st.set_page_config(page_title='Compare | PeaBox',page_icon='🔀',layout='wide');st.title('Model Compare');cfg=load_config();enabled=list(PROVIDER_PRESETS);n=st.slider('Models',2,4,2);spec=[]
render_sidebar('Compare Models')
for i,c in enumerate(st.columns(n)):
 with c:p=st.selectbox(f'Provider {i+1}',enabled,key=f'p{i}');m=st.text_input(f'Model {i+1}',cfg.get('providers',{}).get(p,{}).get('default_model',''),key=f'm{i}');spec.append((p,m))
prompt=st.text_area('Shared prompt')
def call(x):
 p,m=x;s=dict(cfg.get('providers',{}).get(p,{}));s.update(use_defaults=True,reasoning='Default');t=time.perf_counter();a,_=chat(p,m,[{'role':'user','content':prompt}],[],s,keyring.get_password('PeaBoxStreamlitLLM',p) or '');return a,time.perf_counter()-t
if st.button('Compare',type='primary',disabled=not prompt or any(not m for _,m in spec)):
 with ThreadPoolExecutor(max_workers=n) as ex:r=list(ex.map(call,spec))
 for c,(p,m),(a,t) in zip(st.columns(n),spec,r):
  with c:st.subheader(m);st.caption(f'{p} · {t:.2f}s');st.markdown(a)
