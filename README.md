# PeaBox Streamlit LLM Workbench v7

Advanced Productivity release with P0, P1, P2 and P3 foundations.

## Included
- Dedicated Settings/API Vault
- Projects, Prompt Library, persistent Knowledge and Artifacts
- Parallel Model Compare
- Research Mode
- Presets, Favorites schema, Safe Local Tools
- Usage/Cost schema and Model Benchmark history
- Portable backup excluding credentials
- Existing SSH Ollama, Direct Ollama, cloud providers, vision, attachments and SQLite chats

## Safety boundaries
Local Tools do not expose shell, filesystem, arbitrary imports or network execution. LiteLLM mutation and untrusted arbitrary Python execution are intentionally not enabled.

## Run
Double-click `run_windows.bat`. Existing `%USERPROFILE%\.peabox_streamlit_llm` data is preserved.
