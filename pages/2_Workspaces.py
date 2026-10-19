import streamlit as st
from storage import *
st.set_page_config(page_title='Workspaces | PeaBox',page_icon='📁',layout='wide');init_db();init_productivity();st.title('Projects & Workspaces')
for w in workspaces():st.write(f"**{w['name']}** · {w['default_provider'] or 'No preferred provider'} · {w['default_model'] or 'No preferred model'}")
st.divider();st.subheader('Create or update workspace');name=st.text_input('Name');instructions=st.text_area('Persistent instructions',height=160);provider=st.text_input('Preferred provider');model=st.text_input('Preferred model')
if st.button('Save workspace',type='primary') and name:save_workspace(name,instructions,provider,model);st.success('Workspace saved.');st.rerun()
