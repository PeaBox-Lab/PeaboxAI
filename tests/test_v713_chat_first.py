
from pathlib import Path
R=Path(__file__).parents[1]
def test_chat_first_identity_and_setup():
 a=(R/'app.py').read_text(encoding="utf-8");assert 'PeaBox AI v7.17.0' in a;assert 'with st.expander("Chat setup", expanded=False)' in a;assert 'Ask PeaBox anything' in a
def test_minimal_navigation():
 n=(R/'navigation.py').read_text(encoding="utf-8");assert 'Apps & Tools' in n;assert 'Model Lab' not in n;assert 'PRIMARY' in n
def test_apps_hub_preserves_advanced_capabilities():
 h=(R/'pages/16_Apps_Tools.py').read_text(encoding="utf-8");
 for name in ['Model Compare','Model Lab','Semantic Knowledge','Structured Output','Artifacts','Memory','Usage','Reliability','Routing']:assert name in h
def test_release_docs():
 for f in ['RELEASE_NOTES_v7.17.0.md','ADDITIONS_v7.17.0.md','UPGRADE_GUIDE_v7.17.0.md','KNOWN_ISSUES_v7.17.0.md','help/27_CHAT_FIRST_UI.md']:assert (R/f).exists()
