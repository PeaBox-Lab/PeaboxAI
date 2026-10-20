from pathlib import Path

def test_focused_chat_ux():
 text=(Path(__file__).parents[1]/'app.py').read_text(encoding='utf-8')
 assert 'Conversation history' in text
 assert 'Find a conversation' in text
 assert 'Actions  ·  Save, reuse, download' in text
 assert 'for conv in conversations[:40]' not in text

def test_v796_version_alignment():
 root=Path(__file__).parents[1]
 assert 'v7.9.6' in (root/'app.py').read_text()
 assert "VERSION='7.9.6'" in (root/'reliability.py').read_text()
 assert 'v7.9.6' in (root/'navigation.py').read_text()
