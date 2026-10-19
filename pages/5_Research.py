import keyring,requests,streamlit as st
from storage import load_config
st.set_page_config(page_title='Research | PeaBox',page_icon='🔬',layout='wide');st.title('Research Mode');q=st.text_area('Research question');key=keyring.get_password('PeaBoxStreamlitLLM','Tavily') or ''
if not key:st.info('Store a Tavily key in Settings.')
if st.button('Search',type='primary',disabled=not q or not key):
 try:
  r=requests.post('https://api.tavily.com/search',headers={'Authorization':f'Bearer {key}'},json={'query':q,'search_depth':'advanced','max_results':8},timeout=60);r.raise_for_status()
  for i,x in enumerate(r.json().get('results',[]),1):st.markdown(f"### [{i}] {x.get('title','')}\n{x.get('content','')}\n\n[{x.get('url','')}]({x.get('url','')})")
 except Exception as e:st.error(str(e))
