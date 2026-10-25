
from navigation import render_sidebar
import keyring,streamlit as st
from providers import chat
from reliability import migrate
from storage import *
st.set_page_config(page_title='Conversation Memory | PeaBox',page_icon='🗜️',layout='wide');init_db();migrate();st.title('Conversation Memory v7.9.1');st.caption('Create a persisted summary without deleting or rewriting original messages.')
render_sidebar('Conversation Memory')
convs=list_conversations();cid=st.selectbox('Conversation',[c['id'] for c in convs],format_func=lambda x:next(c['title'] for c in convs if c['id']==x));msgs=load_messages(cid);config=load_config();providers=[p for p,cfg in config.get('providers',{}).items() if cfg.get('enabled',True)];p=st.selectbox('Summarisation provider',providers);cfg=dict(config.get('providers',{}).get(p,{}));model=st.text_input('Model',cfg.get('default_model',''));keep=st.slider('Keep recent messages verbatim',2,20,6)
existing=rows('SELECT * FROM conversation_memories WHERE conversation_id=?',(cid,));
if existing:st.info('Existing memory');st.markdown(existing[0]['summary'])
if st.button('Create / refresh conversation memory',type='primary',disabled=not model or len(msgs)<=keep):
 older=msgs[:-keep];source='\n\n'.join(f"{m['role'].upper()}: {m['content']}" for m in older);prompt='Summarise this conversation history into durable working memory. Preserve decisions, requirements, constraints, names, unresolved questions and important facts. Do not invent anything.\n\n'+source;cfg.update(use_defaults=True,reasoning='Default');summary,_=chat(p,model,[{'role':'user','content':prompt}],[],cfg,keyring.get_password('PeaBoxStreamlitLLM',p) or '');run("INSERT INTO conversation_memories(conversation_id,summary,through_message_id,created_at,updated_at) VALUES(?,?,?,?,?) ON CONFLICT(conversation_id) DO UPDATE SET summary=excluded.summary,through_message_id=excluded.through_message_id,updated_at=excluded.updated_at",(cid,summary,None,now(),now()));st.success('Conversation memory saved. Original messages were not changed.');st.rerun()
