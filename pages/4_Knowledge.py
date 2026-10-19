import streamlit as st
from attachments import extract_uploaded_file
from storage import *
st.set_page_config(page_title='Knowledge | PeaBox',page_icon='🧠',layout='wide');init_db();init_productivity();st.title('Persistent Knowledge Base');ws=workspaces();wid=st.selectbox('Workspace',[w['id'] for w in ws],format_func=lambda x:next(w['name'] for w in ws if w['id']==x));files=st.file_uploader('Knowledge files',accept_multiple_files=True)
if st.button('Index files',type='primary',disabled=not files):
 for f in files:add_knowledge(wid,f.name,extract_uploaded_file(f)[:500000])
 st.success('Files indexed.');st.rerun()
for d in knowledge(wid):st.write(f"**{d['name']}** · {d['size']:,} characters")
st.caption('V5 uses transparent keyword retrieval so local installations do not require a separate embedding API.')
