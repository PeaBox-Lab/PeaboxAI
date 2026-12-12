
from pathlib import Path
R=Path(__file__).parents[1]; A=(R/'app.py').read_text(encoding="utf-8")
def test_a11y_css(): assert ':focus-visible' in A and 'prefers-reduced-motion: reduce' in A and '@media (max-width: 900px)' in A
def test_chat_and_actions(): assert 'st.chat_input(' in A and 'with st.popover("•••"' in A
def test_version():
 from version import VERSION;import reliability;assert reliability.VERSION==VERSION and 'APP_VERSION' in A
