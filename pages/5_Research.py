from navigation import render_sidebar
import json,keyring,streamlit as st
from providers import PROVIDER_PRESETS,chat
from research import search_tavily,search_brave,search_searxng,manual_sources,dedupe,report_prompt
from browser_research import LocalBrowserResearch,build_context
from research_intelligence import plan_queries,semantic_rerank,evidence_gaps,claim_evidence_map,source_passages
from storage import *
st.set_page_config(page_title='Research | PeaBox',page_icon='🔬',layout='wide');init_db();init_v7();init_v72();render_sidebar('Research')
st.title('Research')
st.caption('v7.11.0 Research Intelligence: multi-query planning, reranking, evidence-gap detection, claim mapping and durable passages.')
config=load_config(); enabled=[p for p in PROVIDER_PRESETS if config.get('providers',{}).get(p,{}).get('enabled',True)]
ws=rows('SELECT * FROM workspaces ORDER BY name'); wid=st.selectbox('Workspace',[w['id'] for w in ws],format_func=lambda x:next(w['name'] for w in ws if w['id']==x))
tkey=keyring.get_password('PeaBoxStreamlitLLM','Tavily') or ''; bkey=keyring.get_password('PeaBoxStreamlitLLM','Brave') or ''; searx=config.get('research',{}).get('searxng_url','')
available=['Auto','Local Browser','Direct URLs','Manual / Knowledge']+(['Tavily'] if tkey else [])+(['Brave Search'] if bkey else [])+(['SearXNG'] if searx else [])
a,b,c=st.columns(3); source=a.selectbox('Research source',available); depth=b.selectbox('Depth',['Quick','Balanced','Deep'],index=1); limit=c.slider('Maximum sources',1,10,5)
query=st.text_area('Research question',height=100,placeholder='What should PeaBox investigate?')
manual='';urls=''
if source=='Direct URLs':urls=st.text_area('URLs, one per line')
elif source=='Manual / Knowledge':manual=st.text_area('Paste source text; separate sources with ---',height=180)
with st.expander('Advanced browser settings'):
 visible=st.toggle('Show browser',False); timeout=st.slider('Page timeout',5,30,15)
provider=st.selectbox('Synthesis provider',enabled);pcfg=dict(config.get('providers',{}).get(provider,{}));model=st.text_input('Synthesis model',pcfg.get('default_model',''))
if st.button('Research and synthesise',type='primary',disabled=not query.strip()):
 try:
  chosen=source
  if source=='Auto': chosen='Tavily' if tkey else 'Local Browser'
  planned=plan_queries(query) if source=='Auto' else [query]
  if chosen=='Tavily': results=search_tavily(tkey,query,max_results=limit)
  elif chosen=='Brave Search': results=search_brave(bkey,query,max_results=limit)
  elif chosen=='SearXNG': results=search_searxng(searx,query,max_results=limit)
  elif chosen=='Manual / Knowledge': results=manual_sources(manual)
  else:
   direct=[x.strip() for x in urls.splitlines() if x.strip()] if chosen=='Direct URLs' else None
   src=LocalBrowserResearch(headless=not visible,timeout_ms=timeout*1000,page_limit=limit).research(query,depth,direct)
   results=[{'title':x.title,'url':x.url,'content':x.text,'published_date':x.retrieved_at} for x in src]
  results=semantic_rerank(query,dedupe(results))[:limit]
  if not results:st.warning('No usable sources were collected.');st.stop()
  prompt=report_prompt(query,results,depth)
  answer=chat(provider,model,[{'role':'user','content':prompt}],[],pcfg,keyring.get_password('PeaBoxStreamlitLLM',provider) or '')
  if not isinstance(answer,str):answer=''.join(str(x) for x in answer)
  st.session_state['research_results']=results;st.session_state['research_report']=answer
  run('CREATE TABLE IF NOT EXISTS research_runs_v710(id INTEGER PRIMARY KEY AUTOINCREMENT,workspace_id INTEGER,query TEXT,source TEXT,report TEXT,sources_json TEXT,created_at TEXT)')
  run('INSERT INTO research_runs_v710(workspace_id,query,source,report,sources_json,created_at) VALUES(?,?,?,?,?,?)',(wid,query,chosen,answer,json.dumps(results),now()))
  rid=rows('SELECT max(id) id FROM research_runs_v710')[0]['id']
  for sp in source_passages(results): run('INSERT INTO research_passages_v711(research_run_id,source_no,title,url,passage,created_at) VALUES(?,?,?,?,?,?)',(rid,sp['source_no'],sp['title'],sp['url'],sp['passage'],now()))
  cmap=claim_evidence_map(answer,results)
  for cm in cmap: run('INSERT INTO research_claim_evidence_v711(research_run_id,claim_no,claim_text,source_ids_json,supported,created_at) VALUES(?,?,?,?,?,?)',(rid,cm['claim_no'],cm['claim'],json.dumps(cm['source_ids']),int(cm['supported']),now()))
  st.session_state['research_plan']=planned;st.session_state['research_gaps']=evidence_gaps(query,results);st.session_state['research_claim_map']=cmap
 except Exception as exc:st.error(f'Research failed: {exc}')
if st.session_state.get('research_report'):
 st.subheader('Research report');st.markdown(st.session_state.research_report)
 report=st.session_state.research_report;results=st.session_state.research_results
 x,y,z=st.columns(3)
 if x.button('Use in Chat',use_container_width=True):st.session_state.composer=f"Research question: {query}\n\n{report}";st.switch_page('app.py')
 if y.button('Save to Knowledge',use_container_width=True):run('INSERT INTO knowledge(workspace_id,name,content) VALUES(?,?,?)',(wid,f'Research: {query[:70]}',report));st.toast('Saved to Knowledge')
 z.download_button('Export Markdown',report,file_name='peabox-research.md',use_container_width=True)
 with st.expander('Research intelligence'):
  st.write('Planned queries:',st.session_state.get('research_plan',[query]));st.write('Evidence gaps:',st.session_state.get('research_gaps',[]) or 'None detected');st.dataframe(st.session_state.get('research_claim_map',[]),use_container_width=True,hide_index=True)
 st.subheader('Sources')
 for i,r in enumerate(results,1):
  with st.expander(f"{i}. {r.get('title','Source')}"):
   if r.get('url'):st.link_button('Open source',r['url'])
   st.write(r.get('content','')[:4000])