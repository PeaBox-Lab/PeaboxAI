
from navigation import render_sidebar
import streamlit as st
from context_v79 import *
from knowledge_hybrid import retrieve
from knowledge_v77 import rebuild_workspace
from reliability import migrate
from storage import *
from knowledge_intelligence import fingerprint,search_documents,workspace_stats
st.set_page_config(page_title='Context & Knowledge | PeaBox',page_icon='🧠',layout='wide');init_db();migrate();st.title('Context & Knowledge v7.12.0');ws=rows('SELECT * FROM workspaces ORDER BY name');wid=st.selectbox('Workspace',[w['id'] for w in ws],format_func=lambda x:next(w['name'] for w in ws if w['id']==x));current=rows('SELECT * FROM workspace_retrieval_settings WHERE workspace_id=?',(wid,));cur=current[0] if current else {};t1,t2,t3=st.tabs(['Retrieval settings','Knowledge search','Context calculator'])
render_sidebar('Context & Knowledge')
with t1:
 mode=st.selectbox('Retrieval mode',['keyword','fts5','hybrid'],index=['keyword','fts5','hybrid'].index(cur.get('mode','fts5')));top_k=st.slider('Top K',1,15,int(cur.get('top_k',6)));privacy=st.selectbox('Privacy policy',['standard','local-only','sensitive'],index=['standard','local-only','sensitive'].index(cur.get('privacy_mode','standard')))
 if st.button('Save retrieval settings',type='primary'):run("INSERT INTO workspace_retrieval_settings(workspace_id,mode,top_k,privacy_mode) VALUES(?,?,?,?) ON CONFLICT(workspace_id) DO UPDATE SET mode=excluded.mode,top_k=excluded.top_k,privacy_mode=excluded.privacy_mode",(wid,mode,top_k,privacy));st.success('Saved.')
 if st.button('Rebuild FTS5 index'):st.success('Index rebuilt.') if rebuild_workspace(wid) else st.error('FTS5 unavailable.')
with t2:
 q=st.text_input('Test retrieval query');docs=rows('SELECT name,content FROM knowledge WHERE workspace_id=?',(wid,))
 if q:
  hits,ms=retrieve(wid,q,mode,docs,top_k);st.caption(f'{len(hits)} results · {ms:.1f} ms')
  for i,h in enumerate(hits,1):
   with st.expander(f"[K{i}] {h['source_name']} · chunk {h.get('chunk_no',0)}"):st.write(h['content']);st.caption(f"Mode: {h.get('mode')} · score: {h.get('score')}")
 expected=st.text_input('Expected source for retrieval evaluation')
 if q and expected and st.button('Record retrieval evaluation'):
  hits,ms=retrieve(wid,q,mode,docs,top_k);rank=next((i for i,h in enumerate(hits,1) if expected.lower() in h['source_name'].lower()),None);run('INSERT INTO retrieval_evaluations(workspace_id,query,expected_source,retrieval_mode,top_k,rank_found,latency_ms,created_at) VALUES(?,?,?,?,?,?,?,?)',(wid,q,expected,mode,top_k,rank,ms,now()));st.success(f'Recorded. Rank: {rank or "not found"}')
with t3:
 context=st.number_input('Model context window',4096,2000000,128000,1024);reserve=st.number_input('Reserved output tokens',256,65536,8192,256);system=st.text_area('System / workspace text');history=st.text_area('Conversation text');knowledge=st.text_area('Knowledge context');attachments=st.text_area('Attachments context');prompt=st.text_area('Current prompt');result=budget([ContextPart('System & Workspace',system),ContextPart('Conversation',history),ContextPart('Knowledge',knowledge),ContextPart('Attachments',attachments),ContextPart('Prompt',prompt)],context,reserve);st.metric('Projected context',f"≈ {result['used']:,} tokens");st.progress(min(result['utilisation'],1.0));st.write(f"Status: **{result['status'].upper()}** · {result['utilisation']:.1%} of available input budget · provenance: {result['provenance']}");st.json(result['parts'])

st.divider();st.subheader('Knowledge Intelligence v7.12')
docs_all=rows('SELECT id,name,content FROM knowledge WHERE workspace_id=?',(wid,));stats=workspace_stats(docs_all);a,b,c=st.columns(3);a.metric('Documents',stats['documents']);b.metric('Characters',f"{stats['characters']:,}");c.metric('Duplicate contents',stats['duplicates'])
kq=st.text_input('Search Knowledge catalog',key='v712-catalog-search')
for d in search_documents(kq,docs_all)[:50] if kq else docs_all[:50]:
 h=fingerprint(d.get('content',''));cat=rows('SELECT * FROM knowledge_catalog_v712 WHERE knowledge_id=?',(d['id'],));status='new' if not cat else ('indexed' if cat[0]['content_hash']==h else 'stale');st.caption(f"{d['name']} · {status} · {len(d.get('content','')):,} chars")
if st.button('Refresh Knowledge catalog',type='primary'):
 for d in docs_all:
  h=fingerprint(d.get('content',''));run("INSERT INTO knowledge_catalog_v712(knowledge_id,workspace_id,content_hash,status,indexed_at,created_at,updated_at) VALUES(?,?,?,?,?,?,?) ON CONFLICT(knowledge_id) DO UPDATE SET content_hash=excluded.content_hash,status='indexed',indexed_at=excluded.indexed_at,updated_at=excluded.updated_at",(d['id'],wid,h,'indexed',now(),now(),now()))
 st.success('Knowledge catalog refreshed.');st.rerun()
