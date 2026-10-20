from pathlib import Path

def test_every_page_renders_shared_sidebar():
 root=Path(__file__).parents[1]
 for page in (root/'pages').glob('*.py'):
  text=page.read_text(encoding='utf-8')
  assert 'from navigation import render_sidebar' in text, page.name
  assert 'render_sidebar(' in text, page.name

def test_no_forced_rerun_after_completed_stream():
 text=(Path(__file__).parents[1]/'app.py').read_text(encoding='utf-8')
 marker='st.session_state.last_completed_response=answer'
 assert marker in text
 tail=text[text.index(marker):text.index(marker)+120]
 assert 'st.rerun()' not in tail

def test_shared_navigation_groups():
 from navigation import NAV_GROUPS
 assert len(NAV_GROUPS)==4
 assert sum(len(items) for _,items in NAV_GROUPS)>=15
