from __future__ import annotations
import streamlit as st

NAV_GROUPS = [
    ("💬 Work", [
        ("app.py", "Chat", "💬"),
        ("pages/2_Productivity.py", "Workspaces & Prompts", "🚀"),
        ("pages/5_Research.py", "Research", "🔬"),
        ("pages/3_Model_Compare.py", "Compare Models", "🔀"),
    ]),
    ("🧠 Knowledge & Outputs", [
        ("pages/10_Context_Knowledge.py", "Context & Knowledge", "🧠"),
        ("pages/15_Semantic_Knowledge.py", "Semantic Knowledge", "🔎"),
        ("pages/13_Structured_Output.py", "Structured Output", "🧩"),
        ("pages/14_Artifact_Versions.py", "Artifact Versions", "📄"),
        ("pages/12_Conversation_Memory.py", "Conversation Memory", "🗜️"),
    ]),
    ("📊 Evaluate & Operate", [
        ("pages/6_Usage.py", "Usage & Performance", "📊"),
        ("pages/7_Model_Lab.py", "Model Lab", "🧪"),
        ("pages/9_Routing.py", "Resilient Routing", "🛣️"),
        ("pages/8_Reliability.py", "Reliability & Recovery", "🩺"),
        ("pages/4_Advanced.py", "Advanced Tools", "🧰"),
    ]),
    ("⚙️ Setup & Help", [
        ("pages/1_Settings.py", "Settings & API Vault", "⚙️"),
        ("pages/11_Help.py", "Help Centre", "❓"),
    ]),
]

def render_sidebar(active: str = ""):
    with st.sidebar:
        st.markdown("### 🟣 PeaBox AI")
        st.caption("v7.10.0 · Integrated Research")
        st.page_link("app.py", label="＋ New Chat / Home", icon="🏠")
        st.divider()
        for idx,(group,items) in enumerate(NAV_GROUPS):
            expanded = any(label == active for _,label,_ in items) or (not active and idx == 0)
            with st.expander(group, expanded=expanded):
                for path,label,icon in items:
                    st.page_link(path,label=label,icon=icon)
        st.divider()
        st.caption("Use Help Centre for guidance on every option.")
