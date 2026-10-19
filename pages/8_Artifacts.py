import streamlit as st
from storage import *
st.set_page_config(page_title='Artifacts | PeaBox',page_icon='📄',layout='wide');init_db();init_productivity_plus();st.title('Artifacts')
items=artifacts()
if not items:st.info('Save an assistant response as an artifact from Chat.')
for a in items:
 with st.expander(f"{a['title']} · {a['kind']}"):
  if a['kind']=='code':st.code(a['content'])
  else:st.markdown(a['content'])
  x,y=st.columns(2);x.download_button('Download',a['content'],file_name=a['title'].replace(' ','_')+'.md',key=f"d{a['id']}")
  if y.button('Delete',key=f"x{a['id']}"):delete_artifact(a['id']);st.rerun()
