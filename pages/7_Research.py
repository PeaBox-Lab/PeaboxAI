import json,keyring,requests,streamlit as st
from providers import PROVIDER_PRESETS,chat
from storage import *
st.set_page_config(page_title='Research | PeaBox',page_icon='🔬',layout='wide');init_db();init_productivity();init_productivity_plus();st.title('Research Mode')
st.caption('Search the live web, collect sources, then synthesize a source-linked report with your selected LLM.')
config=load_config();enabled=[p for p in PROVIDER_PRESETS if config.get('providers',{}).get(p,{}).get('enabled',True)];a,b=st.columns(2);provider=a.selectbox('LLM provider',enabled);cfg=config.get('providers',{}).get(provider,{});model=b.text_input('Model',cfg.get('default_model',''));query=st.text_area('Research question',height=130);depth=st.selectbox('Search depth',['basic','advanced']);max_results=st.slider('Sources',3,10,5);tavily=keyring.get_password('PeaBoxStreamlitLLM','Tavily') or ''
if not tavily:st.info('Add the Tavily API key on Settings → Research API.')
if st.button('Run research',type='primary',disabled=not query or not tavily or not model):
 try:
  with st.status('Researching...',expanded=True) as status:
   st.write('Searching sources...');r=requests.post('https://api.tavily.com/search',headers={'Authorization':f'Bearer {tavily}','Content-Type':'application/json'},json={'query':query,'search_depth':depth,'max_results':max_results,'include_raw_content':False,'include_answer':False},timeout=60);r.raise_for_status();results=r.json().get('results',[])
   sources='\n\n'.join(f"[{i}] {x.get('title','')}\nURL: {x.get('url','')}\n{x.get('content','')}" for i,x in enumerate(results,1));st.write(f'Collected {len(results)} sources. Synthesizing...')
   prompt=f'''Research question: {query}\n\nSources:\n{sources}\n\nWrite a rigorous research report using only these sources for externally verifiable claims. Cite sources inline as [1], [2], etc. Include a Sources section preserving source titles and URLs. Explicitly identify conflicts or evidence gaps.'''
   settings=dict(cfg);settings.update(use_defaults=True,reasoning='Default');report,_=chat(provider,model,[{'role':'user','content':prompt}],[],settings,keyring.get_password('PeaBoxStreamlitLLM',provider) or '');save_research(query,provider,model,report,json.dumps(results));status.update(label='Research complete',state='complete',expanded=False)
  st.markdown(report);st.download_button('Download research report',report,file_name='peabox-research.md')
 except Exception as e:st.error(str(e))
st.divider();st.subheader('Research history')
for x in research_runs()[:10]:
 with st.expander(x['query']):st.caption(f"{x['provider']} · {x['model']} · {x['created_at']}");st.markdown(x['report'])
