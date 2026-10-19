# PeaBox Streamlit LLM Workbench v6 · Productivity Build

This release completes the eight-part Productivity Build:

1. Model Compare: parallel 2–4 model arena.
2. Streaming responses: Streamlit `st.write_stream` presentation.
3. Projects / Workspaces: persistent project contexts.
4. Persistent Knowledge Base: reusable workspace documents.
5. Prompt Library: searchable reusable prompt templates.
6. Research Mode: Tavily live search + LLM synthesis + source-linked Markdown report and history.
7. Usage & Cost Dashboard: request, estimated-token, latency and tracked-cost reporting. Cost remains zero unless actual cost data is available.
8. Artifacts + response actions: save assistant outputs as persistent artifacts and download responses.

## Upgrade
Extract the ZIP and run `run_windows.bat`. Existing `%USERPROFILE%\.peabox_streamlit_llm` data is reused. New SQLite tables/columns are created automatically. API keys remain in Windows Credential Manager.

## Research Mode
Open Settings and save a Tavily API key under Research API. Research Mode searches Tavily, passes the returned source set to the selected PeaBox model, and asks the model for inline numbered source citations.
