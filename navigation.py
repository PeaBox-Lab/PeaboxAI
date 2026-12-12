
from __future__ import annotations
import streamlit as st

from version import VERSION as _VERSION

VERSION = f"v{_VERSION}"

PRIMARY = [
    ("app.py", "Chat", "💬"),
    ("pages/5_Research.py", "Research", "🌐"),
    ("pages/10_Context_Knowledge.py", "Knowledge", "🧠"),
    ("pages/2_Productivity.py", "Projects", "📁"),
]
NAV_GROUPS = [("Main", PRIMARY), ("Models", []), ("Knowledge", []), ("System", [])]

TOOLS = [
    ("pages/16_Apps_Tools.py", "Apps & Tools", "🧩"),
    ("pages/1_Settings.py", "Settings", "⚙️"),
    ("pages/11_Help.py", "Help", "❓"),
]

def render_sidebar(active: str = ""):
    with st.sidebar:
        st.markdown('<div class="pb-nav-label">MAIN</div>', unsafe_allow_html=True)
        for path,label,icon in PRIMARY:
            st.page_link(path,label=label,icon=icon)
        st.divider()
        for path,label,icon in TOOLS:
            st.page_link(path,label=label,icon=icon)
