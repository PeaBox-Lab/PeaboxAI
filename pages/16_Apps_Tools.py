
import streamlit as st
from navigation import render_sidebar
st.set_page_config(page_title="Apps & Tools · PeaBox",page_icon="🧩",layout="wide")
render_sidebar("Apps & Tools")
st.title("Apps & Tools")
st.caption("Advanced capabilities live here so Chat can stay focused.")
GROUPS={
"Models":[("Model Compare","Compare responses side by side","pages/3_Model_Compare.py"),("Model Lab","Test models and benchmarks","pages/7_Model_Lab.py"),("Routing","Fallback and provider routing","pages/9_Routing.py"),("Provider Intelligence","Capabilities, health history & auto-routing","pages/17_Provider_Intelligence.py")],
"Knowledge & creation":[("Semantic Knowledge","Inspect retrieval and embeddings","pages/15_Semantic_Knowledge.py"),("Structured Output","Generate schema-controlled output","pages/13_Structured_Output.py"),("Artifacts","Review saved output versions","pages/14_Artifact_Versions.py"),("Memory","Manage conversation memory","pages/12_Conversation_Memory.py"),("Research Projects","Persistent research, evidence maps & follow-ups","pages/18_Research_Projects.py")],
"Operations":[("Usage","Performance and usage insights","pages/6_Usage.py"),("Reliability","Backups, recovery and diagnostics","pages/8_Reliability.py"),("Advanced Tools","Specialist utilities","pages/4_Advanced.py"),("Tools Platform","Typed tools, approvals, sandbox & plugins","pages/19_Tools_Platform.py")],
}
for group,items in GROUPS.items():
 st.subheader(group)
 cols=st.columns(3)
 for idx,(name,desc,path) in enumerate(items):
  with cols[idx%3]:
   with st.container(border=True):
    st.markdown(f"**{name}**");st.caption(desc);st.page_link(path,label=f"Open {name}",icon="→")
