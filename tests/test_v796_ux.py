
from pathlib import Path

def test_focused_chat_ux_is_preserved_in_later_release():
 text=(Path(__file__).parents[1]/'app.py').read_text(encoding='utf-8')
 assert 'Conversation history' in text
 assert 'Find a conversation' in text
 assert 'with st.popover("•••"' in text
 assert 'for conv in conversations[:40]' not in text

def test_current_version_supersedes_v796():
 root=Path(__file__).parents[1]
 from version import VERSION;import navigation,reliability;assert reliability.VERSION==VERSION and navigation.VERSION==f'v{VERSION}'
 assert 'APP_VERSION' in (root/'app.py').read_text(encoding="utf-8")
