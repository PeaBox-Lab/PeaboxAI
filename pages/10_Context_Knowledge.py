from navigation import render_sidebar
import json,streamlit as st
from context_v79 import *
from knowledge_hybrid import retrieve
from knowledge_v77 import rebuild_workspace
from reliability import migrate
from storage import *
from knowledge_intelligence import fingerprint,search_documents,workspace_stats
from knowledge_workflows import duplicate_clusters_blocked,duplicate_clusters_with_embeddings,document_vectors,list_archived,restore_archived,metadata,stale_ids,paginate,duplicate_resolution_plan
from knowledge_indexing import list_jobs,start_background_job
st.set_page_config(page_title='Knowledge | PeaBox',page_icon='🧠',layout='wide');init_db();migrate();render_sidebar('Knowledge')
st.title('Knowledge')
st.caption('Manage sources, retrieval, duplicates and index health without crowding Chat.')
ws=rows('SELECT * FROM workspaces ORDER BY name');wid=st.selectbox('Workspace',[w['id'] for w in ws],format_func=lambda x:next(w['name'] for w in ws if w['id']==x))
docs=rows('SELECT id,workspace_id,name,content FROM knowledge WHERE workspace_id=? ORDER BY id DESC',(wid,));cats=rows('SELECT * FROM knowledge_catalog_v712 WHERE workspace_id=?',(wid,));catmap={x['knowledge_id']:x for x in cats};stats=workspace_stats(docs);stale=stale_ids(docs,catmap);dupes=duplicate_clusters_blocked(docs)
a,b,c,d=st.columns(4);a.metric('Documents',stats['documents']);b.metric('Stale / new',len(stale));c.metric('Duplicate groups',len(dupes));d.metric('Characters',f"{stats['characters']:,}")
overview,documents,search,duplicates,index_health,settings=st.tabs(['Overview','Documents','Search','Duplicates','Index health','Settings'])
with overview:
 st.subheader('Knowledge health');st.write('Use **Documents** for source details, **Duplicates** to review exact/near matches, and **Index health** to refresh stale content.')
 if not docs:st.info('No Knowledge documents in this Workspace yet. Add documents from Projects or save a Research report to Knowledge.')
 else:
  st.dataframe([metadata(x,catmap.get(x['id'])) for x in docs[:100]],use_container_width=True,hide_index=True)
with documents:
 q=st.text_input('Filter documents');filtered=search_documents(q,docs) if q else docs
 sort_mode=st.selectbox('Sort',['Newest first','Name A-Z','Name Z-A'],horizontal=True)
 if sort_mode=='Name A-Z':filtered=sorted(filtered,key=lambda x:x['name'].lower())
 elif sort_mode=='Name Z-A':filtered=sorted(filtered,key=lambda x:x['name'].lower(),reverse=True)
 page_size=st.selectbox('Rows per page',[25,50,100],index=1);page=st.number_input('Page',1,max((len(filtered)+page_size-1)//page_size,1),1)
 visible,pageinfo=paginate(filtered,page,page_size);st.caption(f"Showing {pageinfo['start']}-{pageinfo['end']} of {pageinfo['total']} · Page {pageinfo['page']} of {pageinfo['pages']}")
 for doc in visible:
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
  hits,ms=retrieve(wid,rq,mode,None,top_k);st.caption(f'{len(hits)} results · {ms:.1f} ms · {mode}')
  for i,h in enumerate(hits,1):
   with st.expander(f"[K{i}] {h['source_name']} · chunk {h.get('chunk_no',0)}"):st.write(h['content']);st.caption(f"Score: {h.get('score','n/a')}")
with duplicates:
 st.caption('Exact duplicates use SHA-256. Near duplicates use normalized sequence similarity ≥ 92%. Review before deleting anything.')
 use_emb=st.checkbox('Also group embedding-similar documents (v7.18)',help='Requires an embedding index for this Workspace (Semantic Knowledge page). Catches paraphrases that share little vocabulary.')
 if use_emb:
  emb_kind=st.selectbox('Embedding provider kind',['Ollama','OpenAI-compatible'],key='dup-emb-kind');emb_model=st.text_input('Embedding model',placeholder='e.g. nomic-embed-text',key='dup-emb-model')
  if emb_model:
   emb_vectors=document_vectors(wid,emb_kind,emb_model)
   if emb_vectors:dupes=duplicate_clusters_with_embeddings(docs,emb_vectors);st.caption(f'Embedding vectors loaded for {len(emb_vectors)} document(s).')
   else:st.caption('No embedding vectors found for that provider/model yet — build the semantic index first.')
 if not dupes:st.success('No exact or near-duplicate groups detected.')
 for gi,group in enumerate(dupes,1):
  with st.expander(f"Duplicate group {gi} · {len(group)} documents"):
   st.dataframe([{'id':x['id'],'name':x['name'],'type':x['duplicate_type'],'similarity':round(x['similarity'],3),'characters':len(x.get('content') or '')} for x in group],use_container_width=True,hide_index=True)
   ids=[x['id'] for x in group];canonical=st.selectbox('Keep as canonical',ids,format_func=lambda x:next(y['name'] for y in group if y['id']==x),key=f'canon-{gi}');plan=duplicate_resolution_plan(group,canonical)
   st.caption(f"Resolution plan: keep 1, archive {plan['count']} duplicate(s). Archived content remains recoverable in SQLite.")
   confirm=st.checkbox('I reviewed this group and want to archive its duplicates',key=f'confirm-{gi}')
   if st.button('Archive duplicates',key=f'archive-{gi}',disabled=not confirm or not plan['duplicate_ids']):
    for did in plan['duplicate_ids']:
     d=next(x for x in group if x['id']==did);run('INSERT INTO knowledge_archive_v7151(original_knowledge_id,workspace_id,name,content,reason,archived_at) VALUES(?,?,?,?,?,?)',(did,wid,d['name'],d['content'],f'duplicate of {canonical}',now()));run('DELETE FROM knowledge WHERE id=?',(did,));run('DELETE FROM knowledge_catalog_v712 WHERE knowledge_id=?',(did,));run('DELETE FROM knowledge_source_metadata_v715 WHERE knowledge_id=?',(did,));run('INSERT INTO knowledge_workflow_log_v715(workspace_id,knowledge_id,action,details_json,created_at) VALUES(?,?,?,?,?)',(wid,did,'archive_duplicate',json.dumps({'canonical_id':canonical}),now()))
    rebuild_workspace(wid);st.success(f"Archived {plan['count']} duplicate(s).");st.rerun()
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
 st.divider();st.write('**Background indexing (v7.18)** — jobs run in a background thread so this page stays responsive; refresh to see progress.')
 job_kind=st.selectbox('Job kind',['fts-rebuild','catalog-refresh','embed-index'],key='job-kind')
 if job_kind=='embed-index':
  emb_job_kind=st.selectbox('Embedding provider kind',['Ollama','OpenAI-compatible'],key='job-emb-kind');emb_job_model=st.text_input('Embedding model',placeholder='e.g. nomic-embed-text',key='job-emb-model')
 if st.button('Start background job',type='primary'):
  if job_kind=='embed-index':
   if not emb_job_model:st.error('Enter an embedding model first.')
   else:
    job_cfg=load_config();job_pc=job_cfg.get('providers',{})
    if emb_job_kind=='Ollama':job_base=job_pc.get('Direct Ollama',{}).get('base_url','http://localhost:11434');job_key=''
    else:job_base=job_pc.get('OpenAI',{}).get('base_url','https://api.openai.com/v1');import keyring as _kr;job_key=_kr.get_password('PeaBoxStreamlitLLM','OpenAI') or ''
    job_id=start_background_job(wid,'embed-index',{'provider':emb_job_kind,'model':emb_job_model,'base_url':job_base},api_key=job_key);st.success(f'Embedding job #{job_id} started in background.')
  else:
   job_id=start_background_job(wid,job_kind);st.success(f'Job #{job_id} ({job_kind}) started in background.')
 jobs=list_jobs(wid,10)
 if jobs:st.dataframe([{k:v for k,v in j.items() if k!='detail_json'} for j in jobs],use_container_width=True,hide_index=True)
 if st.button('Refresh job status'):st.rerun()
 archived=list_archived(wid)
 if archived:
  with st.expander(f'Archived duplicates ({len(archived)}) — restore v7.18'):
   st.dataframe([{k:v for k,v in x.items() if k!='content'} for x in archived],use_container_width=True,hide_index=True)
   for arch in archived:
    if st.button(f"Restore '{arch['name']}'",key=f"restore-{arch['id']}"):
     new_id=restore_archived(arch['id']);rebuild_workspace(wid);st.success(f"Restored as document #{new_id} and FTS index rebuilt.");st.rerun()
 logs=rows('SELECT * FROM knowledge_workflow_log_v715 WHERE workspace_id=? ORDER BY id DESC LIMIT 25',(wid,));
 if logs:st.dataframe(logs,use_container_width=True,hide_index=True)
with settings:
 current=rows('SELECT * FROM workspace_retrieval_settings WHERE workspace_id=?',(wid,));cur=current[0] if current else {};modes=['keyword','fts5','hybrid'];mode=st.selectbox('Retrieval mode',modes,index=modes.index(cur.get('mode','fts5')));top_k=st.slider('Top K',1,15,int(cur.get('top_k',6)));privacies=['standard','local-only','sensitive'];privacy=st.selectbox('Privacy policy',privacies,index=privacies.index(cur.get('privacy_mode','standard')))
 if st.button('Save retrieval settings',type='primary'):run("INSERT INTO workspace_retrieval_settings(workspace_id,mode,top_k,privacy_mode) VALUES(?,?,?,?) ON CONFLICT(workspace_id) DO UPDATE SET mode=excluded.mode,top_k=excluded.top_k,privacy_mode=excluded.privacy_mode",(wid,mode,top_k,privacy));st.success('Saved.')
