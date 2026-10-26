from navigation import render_sidebar
import json,streamlit as st
from context_v79 import *
from knowledge_hybrid import retrieve
from knowledge_v77 import rebuild_workspace
from reliability import migrate
from storage import *
from knowledge_intelligence import fingerprint,search_documents,workspace_stats
from knowledge_workflows import duplicate_clusters,metadata,stale_ids
st.set_page_config(page_title='Knowledge | PeaBox',page_icon='🧠',layout='wide');init_db();migrate();render_sidebar('Knowledge')
st.title('Knowledge')
st.caption('Manage sources, retrieval, duplicates and index health without crowding Chat.')
ws=rows('SELECT * FROM workspaces ORDER BY name');wid=st.selectbox('Workspace',[w['id'] for w in ws],format_func=lambda x:next(w['name'] for w in ws if w['id']==x))
docs=rows('SELECT id,workspace_id,name,content FROM knowledge WHERE workspace_id=? ORDER BY id DESC',(wid,));cats=rows('SELECT * FROM knowledge_catalog_v712 WHERE workspace_id=?',(wid,));catmap={x['knowledge_id']:x for x in cats};stats=workspace_stats(docs);stale=stale_ids(docs,catmap);dupes=duplicate_clusters(docs)
a,b,c,d=st.columns(4);a.metric('Documents',stats['documents']);b.metric('Stale / new',len(stale));c.metric('Duplicate groups',len(dupes));d.metric('Characters',f"{stats['characters']:,}")
overview,documents,search,duplicates,index_health,settings=st.tabs(['Overview','Documents','Search','Duplicates','Index health','Settings'])
with overview:
 st.subheader('Knowledge health');st.write('Use **Documents** for source details, **Duplicates** to review exact/near matches, and **Index health** to refresh stale content.')
 if not docs:st.info('No Knowledge documents in this Workspace yet. Add documents from Projects or save a Research report to Knowledge.')
 else:
  st.dataframe([metadata(x,catmap.get(x['id'])) for x in docs[:100]],use_container_width=True,hide_index=True)
with documents:
 q=st.text_input('Filter documents');filtered=search_documents(q,docs) if q else docs
 for doc in filtered[:100]:
  cat=catmap.get(doc['id']);m=metadata(doc,cat)
  with st.expander(f"{doc['name']} · {m['status']} · {m['characters']:,} chars"):
   st.caption(f"SHA-256: {m['fingerprint'][:16]}… · Indexed: {m['indexed_at'] or 'Never'}")
   meta=rows('SELECT * FROM knowledge_source_metadata_v715 WHERE knowledge_id=?',(doc['id'],));cur=meta[0] if meta else {}
   source_type=st.selectbox('Source type',['knowledge','file','research','web','manual'],index=['knowledge','file','research','web','manual'].index(cur.get('source_type','knowledge')),key=f"type-{doc['id']}");uri=st.text_input('Source URI / path',value=cur.get('source_uri') or '',key=f"uri-{doc['id']}")
   if st.button('Save metadata',key=f"meta-{doc['id']}"):run("INSERT INTO knowledge_source_metadata_v715(knowledge_id,source_type,source_uri,updated_at) VALUES(?,?,?,?) ON CONFLICT(knowledge_id) DO UPDATE SET source_type=excluded.source_type,source_uri=excluded.source_uri,updated_at=excluded.updated_at",(doc['id'],source_type,uri,now()));st.toast('Metadata saved')
   st.text_area('Extracted text preview',doc['content'][:12000],height=180,disabled=True,key=f"preview-{doc['id']}")
with search:
 current=rows('SELECT * FROM workspace_retrieval_settings WHERE workspace_id=?',(wid,));cur=current[0] if current else {};mode=cur.get('mode','fts5');top_k=int(cur.get('top_k',6));rq=st.text_input('Test retrieval query')
 if rq:
  hits,ms=retrieve(wid,rq,mode,[{'name':x['name'],'content':x['content']} for x in docs],top_k);st.caption(f'{len(hits)} results · {ms:.1f} ms · {mode}')
  for i,h in enumerate(hits,1):
   with st.expander(f"[K{i}] {h['source_name']} · chunk {h.get('chunk_no',0)}"):st.write(h['content']);st.caption(f"Score: {h.get('score','n/a')}")
with duplicates:
 st.caption('Exact duplicates use SHA-256. Near duplicates use normalized sequence similarity ≥ 92%. Review before deleting anything.')
 if not dupes:st.success('No exact or near-duplicate groups detected.')
 for gi,group in enumerate(dupes,1):
  with st.expander(f"Duplicate group {gi} · {len(group)} documents"):
   st.dataframe([{'id':x['id'],'name':x['name'],'type':x['duplicate_type'],'similarity':round(x['similarity'],3),'characters':len(x.get('content') or '')} for x in group],use_container_width=True,hide_index=True)
   st.caption('Canonical candidate is the first/newest retrieved document. Deletion remains manual to prevent accidental data loss.')
with index_health:
 st.write(f'**{len(stale)}** document(s) require catalog refresh.')
 if stale:st.dataframe([{'id':x['id'],'name':x['name']} for x in docs if x['id'] in stale],use_container_width=True,hide_index=True)
 if st.button('Refresh stale catalog entries',type='primary',disabled=not stale):
  bar=st.progress(0,text='Refreshing Knowledge catalog…')
  targets=[x for x in docs if x['id'] in stale]
  for n,doc in enumerate(targets,1):
   h=fingerprint(doc['content']);run("INSERT INTO knowledge_catalog_v712(knowledge_id,workspace_id,content_hash,status,indexed_at,created_at,updated_at) VALUES(?,?,?,?,?,?,?) ON CONFLICT(knowledge_id) DO UPDATE SET content_hash=excluded.content_hash,status='indexed',indexed_at=excluded.indexed_at,error_message=NULL,updated_at=excluded.updated_at",(doc['id'],wid,h,'indexed',now(),now(),now()));run('INSERT INTO knowledge_workflow_log_v715(workspace_id,knowledge_id,action,details_json,created_at) VALUES(?,?,?,?,?)',(wid,doc['id'],'catalog_refresh','{}',now()));bar.progress(n/max(len(targets),1),text=f'Refreshed {n}/{len(targets)}')
  st.success(f'Refreshed {len(targets)} document(s).');st.rerun()
 if st.button('Rebuild FTS5 index'):st.success('FTS5 index rebuilt.') if rebuild_workspace(wid) else st.error('FTS5 unavailable.')
 logs=rows('SELECT * FROM knowledge_workflow_log_v715 WHERE workspace_id=? ORDER BY id DESC LIMIT 25',(wid,));
 if logs:st.dataframe(logs,use_container_width=True,hide_index=True)
with settings:
 current=rows('SELECT * FROM workspace_retrieval_settings WHERE workspace_id=?',(wid,));cur=current[0] if current else {};modes=['keyword','fts5','hybrid'];mode=st.selectbox('Retrieval mode',modes,index=modes.index(cur.get('mode','fts5')));top_k=st.slider('Top K',1,15,int(cur.get('top_k',6)));privacies=['standard','local-only','sensitive'];privacy=st.selectbox('Privacy policy',privacies,index=privacies.index(cur.get('privacy_mode','standard')))
 if st.button('Save retrieval settings',type='primary'):run("INSERT INTO workspace_retrieval_settings(workspace_id,mode,top_k,privacy_mode) VALUES(?,?,?,?) ON CONFLICT(workspace_id) DO UPDATE SET mode=excluded.mode,top_k=excluded.top_k,privacy_mode=excluded.privacy_mode",(wid,mode,top_k,privacy));st.success('Saved.')
