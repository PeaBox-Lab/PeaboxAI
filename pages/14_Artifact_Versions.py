
from navigation import render_sidebar
import streamlit as st
from artifacts_v792 import *
from reliability import migrate
from storage import *
st.set_page_config(page_title='Artifact Versions | PeaBox',page_icon='📄',layout='wide');init_db();migrate();st.title('Artifact Versions & Diff v7.9.2');arts=rows('SELECT * FROM artifacts ORDER BY id DESC')
render_sidebar('Artifact Versions')
if not arts:st.info('Save an assistant response as an Artifact first.');st.stop()
aid=st.selectbox('Artifact',[a['id'] for a in arts],format_func=lambda x:next(a['title'] for a in arts if a['id']==x));art=next(a for a in arts if a['id']==aid);ensure_version(aid,art['content']);vs=versions(aid);current=vs[0];edited=st.text_area('Content',current['content'],height=360);note=st.text_input('Change note')
if st.button('Save new version',type='primary',disabled=edited==current['content']):add_version(aid,edited,note);run('UPDATE artifacts SET content=? WHERE id=?',(edited,aid));st.rerun()
if len(vs)>=2:
 left,right=st.columns(2);v1=left.selectbox('From version',[v['version_no'] for v in vs],index=min(1,len(vs)-1));v2=right.selectbox('To version',[v['version_no'] for v in vs],index=0);a=next(v['content'] for v in vs if v['version_no']==v1);b=next(v['content'] for v in vs if v['version_no']==v2);st.code(unified_diff(a,b,f'v{v1}',f'v{v2}'),language='diff')
st.dataframe(vs,use_container_width=True,hide_index=True)
