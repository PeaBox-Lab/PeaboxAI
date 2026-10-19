import json,streamlit as st
from storage import *
st.set_page_config(page_title='Prompt Library | PeaBox',page_icon='📝',layout='wide');init_db();init_productivity();st.title('Prompt Library');q=st.text_input('Search');items=prompts(q)
for x in items:st.markdown(f"### {'⭐ ' if x['favorite'] else ''}{x['title']}\n`{x['category']}`\n\n{x['body']}")
st.divider();title=st.text_input('Prompt title');category=st.text_input('Category','General');body=st.text_area('Prompt template',height=220,placeholder='Use placeholders such as {topic} and {audience}.')
if st.button('Save prompt',type='primary') and title and body:save_prompt(title,category,body);st.rerun()
st.download_button('Export library',json.dumps(items,indent=2),file_name='peabox-prompts.json')
