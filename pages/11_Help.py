
from navigation import render_sidebar
from pathlib import Path
import streamlit as st
st.set_page_config(page_title='Help Centre | PeaBox',page_icon='❓',layout='wide');st.title('PeaBox Help Centre v7.9.1');root=Path(__file__).parents[1]/'help';articles=sorted(x for x in root.glob('*.md') if x.name!='README.md');q=st.text_input('Search help articles');matches=[]
render_sidebar('Help Centre')
for p in articles:
 text=p.read_text('utf-8')
 if not q or q.lower() in text.lower() or q.lower() in p.stem.lower():matches.append((p,text))
if not matches:st.info('No help article matches the search.')
for p,text in matches:
 with st.expander(text.splitlines()[0].lstrip('# ').strip()):st.markdown(text)
