from pathlib import Path
R=Path(__file__).parents[1]
def test_inline_chat_state():
 a=(R/'app.py').read_text(encoding="utf-8");assert 'Use Knowledge' in a and 'attachment(s)' in a and 'provider_state' in a
def test_simplified_tabs():
 a=(R/'app.py').read_text(encoding="utf-8");assert 'st.tabs(["Chat", "Context & files", "Advanced"])' in a
def test_research_intelligence_is_wired():
 r=(R/'pages/5_Research.py').read_text(encoding="utf-8");assert 'plan_queries' in r and 'evidence_gaps' in r and 'claim_map' in r and 'Research intelligence' in r
def test_ux_docs():
 from version import VERSION;assert (R/f'RELEASE_NOTES_v{VERSION}.md').exists() and (R/'help/28_UX_HARDENING.md').exists()
