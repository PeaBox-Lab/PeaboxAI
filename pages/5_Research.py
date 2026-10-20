from navigation import render_sidebar
import io,json,keyring,streamlit as st
from docx import Document
from attachments import extract_uploaded_file
from providers import PROVIDER_PRESETS,chat
from research import *
from storage import *
st.set_page_config(page_title='Research | PeaBox',page_icon='🔬',layout='wide');init_db();init_v7();init_v72();st.title('Research Mode v7.3');st.caption('Provider-independent research: Tavily, Brave Search, SearXNG or manual/local sources.')
render_sidebar('Research')
config=load_config();enabled=[p for p in PROVIDER_PRESETS if config.get('providers',{}).get(p,{}).get('enabled',True)];ws=rows('SELECT * FROM workspaces ORDER BY name');tkey=keyring.get_password('PeaBoxStreamlitLLM','Tavily') or '';bkey=keyring.get_password('PeaBoxStreamlitLLM','Brave') or '';searx=config.get('research',{}).get('searxng_url','');available=['Manual / Knowledge']+(['Tavily'] if tkey else [])+(['Brave Search'] if bkey else [])+(['SearXNG'] if searx else [])
a,b,c,d=st.columns(4);wid=a.selectbox('Workspace',[w['id'] for w in ws],format_func=lambda x:next(w['name'] for w in ws if w['id']==x));search_provider=b.selectbox('Search source',available);provider=c.selectbox('Synthesis provider',enabled);pcfg=dict(config.get('providers',{}).get(provider,{}));model=d.text_input('Synthesis model',pcfg.get('default_model',''));q=st.text_area('Research question',height=110)
x,y,z=st.columns(3);limit=x.slider('Maximum sources',3,12,6);tr=y.selectbox('Time range',['all','day','week','month','year']);report_depth=z.select_slider('Report depth',['Concise','Detailed','Deep'],value='Detailed')
manual='';uploads=[]
if search_provider=='Tavily':
 depth=st.selectbox('Tavily search depth',['basic','advanced'],index=1);inc,exc=st.columns(2);include=inc.text_input('Include domains');exclude=exc.text_input('Exclude domains')
elif search_provider=='Manual / Knowledge':
 st.info('No search API is required. Use workspace Knowledge, uploaded files, pasted source text, or any combination.')
 manual=st.text_area('Paste sources',height=180,placeholder='Source title\nhttps://source-url\nRelevant source text\n\n---\n\nNext source...');uploads=st.file_uploader('Add research files',accept_multiple_files=True)
if st.button('Run full research',type='primary',disabled=not q.strip() or not model.strip()):
 try:
  with st.status('Research in progress...',expanded=True) as status:
   status.write('Collecting evidence...')
   if search_provider=='Tavily':results=search_tavily(tkey,q,depth,limit,'general',clean_domains(include),clean_domains(exclude),tr)
   elif search_provider=='Brave Search':results=search_brave(bkey,q,limit,tr)
   elif search_provider=='SearXNG':results=search_searxng(searx,q,limit,tr)
   else:
    results=manual_sources(manual)
    for u in uploads or []:results.append({'title':u.name,'url':'','content':extract_uploaded_file(u)[:50000],'published_date':''})
    for kd in rows('SELECT name,content FROM knowledge WHERE workspace_id=?',(wid,)):results.append({'title':'Workspace Knowledge: '+kd['name'],'url':'','content':kd['content'][:50000],'published_date':''})
   results=dedupe(results)[:limit]
   if not results:raise RuntimeError('No evidence is available. Add manual sources/files/knowledge or configure a search provider.')
   status.write(f'Collected {len(results)} unique evidence sources. Synthesizing...');settings=dict(pcfg);settings.update(use_defaults=True,reasoning='Default');answer,_=chat(provider,model,[{'role':'user','content':report_prompt(q,results,report_depth)}],[],settings,keyring.get_password('PeaBoxStreamlitLLM',provider) or '');cited,invalid=citation_issues(answer,len(results));opts={'search_provider':search_provider,'limit':limit,'time_range':tr,'report_depth':report_depth};save_research_v72(wid,q,provider,model,opts,results,answer,{'used':cited,'invalid':invalid});run('INSERT INTO artifacts(conversation_id,title,kind,content,created_at) VALUES(?,?,?,?,?)',(None,'Research - '+q[:60],'research',answer,now()));status.update(label='Research complete',state='complete',expanded=False);st.session_state.latest_research={'question':q,'report':answer,'sources':results,'invalid':invalid,'provider':search_provider}
 except Exception as exc:st.error(f'Research failed: {exc}')
r=st.session_state.get('latest_research')
if r:
 st.success(f"Research source: {r['provider']}");
 if r['invalid']:st.warning('Invalid citation numbers: '+', '.join(map(str,r['invalid'])))
 st.markdown(r['report']);st.subheader('Evidence used')
 for i,s in enumerate(r['sources'],1):st.markdown(f"**[{i}] {s['title']}**  \n{s.get('url','')}  \n{s.get('content','')[:600]}")
 doc=Document();doc.add_heading('PeaBox Research Report',0);doc.add_paragraph(r['question']);doc.add_paragraph(r['report']);bio=io.BytesIO();doc.save(bio);a,b,c=st.columns(3);a.download_button('Markdown',r['report'],file_name='peabox-research.md');b.download_button('Word',bio.getvalue(),file_name='peabox-research.docx');c.download_button('Sources JSON',json.dumps(r['sources'],indent=2),file_name='peabox-sources.json')
