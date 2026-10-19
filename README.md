# PeaBox Streamlit LLM Workbench v5

The Productivity Build adds all P0 capabilities to v4:

- Streaming response presentation
- Parallel Model Compare Arena for 2–4 models
- Searchable Prompt Library with reusable placeholders
- Projects and Workspaces with persistent instructions
- Workspace-scoped persistent Knowledge Base
- Usage and latency dashboard with provider-neutral token estimates

## Upgrade
Extract the ZIP and run `run_windows.bat`. Existing configuration, credentials and conversation history under `%USERPROFILE%\.peabox_streamlit_llm` are preserved. The database schema is extended automatically.

API keys remain in Windows Credential Manager. Knowledge retrieval uses transparent keyword ranking in v5 and does not silently require a paid embedding API.
