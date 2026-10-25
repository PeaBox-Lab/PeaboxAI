
from navigation import render_sidebar
import keyring,streamlit as st
from embeddings_v792 import *
from knowledge_v77 import search as fts_search
from reliability import migrate
from storage import *
st.set_page_config(page_title='Semantic Knowledge | PeaBox',page_icon='🔎',layout='wide');init_db();migrate();st.title('Semantic Knowledge v7.9.2');ws=rows('SELECT * FROM workspaces ORDER BY name');wid=st.selectbox('Workspace',[x['id'] for x in ws],format_func=lambda x:next(w['name'] for w in ws if w['id']==x));provider=st.selectbox('Embedding provider',['Ollama','OpenAI-compatible']);config=load_config()
render_sidebar('Semantic Knowledge')
if provider=='Ollama':base=st.text_input('Ollama URL',config.get('providers',{}).get('Direct Ollama',{}).get('base_url','http://localhost:11434'));key=''
else:base=st.text_input('Base URL',config.get('providers',{}).get('OpenAI',{}).get('base_url','https://api.openai.com/v1'));key=keyring.get_password('PeaBoxStreamlitLLM','OpenAI') or ''
model=st.text_input('Embedding model',placeholder='e.g. nomic-embed-text or text-embedding-3-small');docs=rows('SELECT name,content FROM knowledge WHERE workspace_id=?',(wid,))
if st.button('Build semantic index',type='primary',disabled=not model or not docs):
 try:
  with st.spinner('Embedding Knowledge chunks...'):count=index_workspace(wid,docs,provider,model,base,key)
  st.success(f'Indexed {count} chunks.')
 except Exception as e:st.error(str(e))
q=st.text_input('Test semantic / hybrid query')
if q and model:
 try:
  vectors=vector_search(wid,q,provider,model,base,key,10);lex=fts_search(wid,q,10);hybrid=hybrid_fuse(lex,vectors,6);tab1,tab2=st.tabs(['Semantic','Hybrid'])
  with tab1:
   for i,h in enumerate(vectors[:6],1):st.write(f"**{i}. {h['source_name']} · chunk {h['chunk_no']} · cosine {h['vector_score']:.3f}**");st.caption(h['content'][:500])
  with tab2:
   for i,h in enumerate(hybrid,1):st.write(f"**{i}. {h['source_name']} · chunk {h.get('chunk_no',0)} · fused {h['fusion_score']:.5f}**");st.caption(h['content'][:500])
 except Exception as e:st.error(str(e))
