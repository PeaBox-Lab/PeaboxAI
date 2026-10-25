
from navigation import render_sidebar
import streamlit as st
from storage import *
st.set_page_config(page_title='Productivity | PeaBox',page_icon='🚀',layout='wide');init_db();init_v7();st.title('Projects, Prompts, Knowledge & Artifacts');t1,t2,t3,t4=st.tabs(['Workspaces','Prompt Library','Knowledge','Artifacts'])
render_sidebar('Workspaces & Prompts')
with t1:
 for x in rows('SELECT * FROM workspaces ORDER BY name'):st.write('📁',x['name'])
 n=st.text_input('Workspace name');ins=st.text_area('Instructions')
 if st.button('Save workspace') and n:run("INSERT INTO workspaces(name,instructions) VALUES(?,?) ON CONFLICT(name) DO UPDATE SET instructions=excluded.instructions",(n,ins));st.rerun()
with t2:
 q=st.text_input('Search prompts');items=rows('SELECT * FROM prompts WHERE title LIKE ? OR body LIKE ? ORDER BY favorite DESC,title',(f'%{q}%',f'%{q}%'))
 for x in items:st.markdown(f"### {'⭐ ' if x['favorite'] else ''}{x['title']}\n`{x['category']}`\n\n{x['body']}")
 title=st.text_input('Prompt title');cat=st.text_input('Category','General');body=st.text_area('Template')
 if st.button('Save prompt') and title and body:run('INSERT INTO prompts(title,category,body) VALUES(?,?,?)',(title,cat,body));st.rerun()
with t3:
 wid=st.selectbox('Workspace',[x['id'] for x in rows('SELECT * FROM workspaces')],format_func=lambda i:next(x['name'] for x in rows('SELECT * FROM workspaces') if x['id']==i));files=st.file_uploader('Files',accept_multiple_files=True)
 if st.button('Index') and files:
  from attachments import extract_uploaded_file
  for f in files:run('INSERT INTO knowledge(workspace_id,name,content) VALUES(?,?,?)',(wid,f.name,extract_uploaded_file(f)[:500000]))
 for x in rows('SELECT name,length(content) size FROM knowledge WHERE workspace_id=?',(wid,)):st.write(f"🧠 {x['name']} · {x['size']:,} chars")
with t4:
 for x in rows('SELECT * FROM artifacts ORDER BY id DESC'):
  with st.expander(x['title']):st.markdown(x['content']);st.download_button('Download',x['content'],file_name=x['title']+'.md',key=x['id'])
