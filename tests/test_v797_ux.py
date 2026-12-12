
from pathlib import Path
ROOT=Path(__file__).parents[1]; APP=(ROOT/'app.py').read_text(encoding='utf-8')
def test_native_chat_input():
 assert 'st.chat_input(' in APP and 'Enter to send · Shift+Enter for a new line' in APP
 assert 'st.text_area("Composer"' not in APP and 'st.button("Send"' not in APP
def test_action_hierarchy():
 assert 'with st.popover("•••"' in APP
 for label in ['Save to Artifacts','Use as a new prompt','Download Markdown','Branch from here','Edit previous prompt','Add to Prompt Library']: assert label in APP
def test_version():
 assert 'v7.17.0' in APP and "VERSION='7.17.0'" in (ROOT/'reliability.py').read_text(encoding="utf-8")
