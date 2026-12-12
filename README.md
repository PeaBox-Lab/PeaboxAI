
# PeaBox AI Workbench v8.0.0
A local-first, multi-provider Streamlit AI workbench for local, remote and cloud LLMs.

## v8.0.0 Tool & Plugin Platform
- Typed tool registry (JSON-Schema contracts) with built-in tools
- Per-workspace permissions (allow / ask / deny) and an approval queue
- Sandbox subprocess workers for plugin + calculator tools
- Plugin SDK: drop files into `tools/plugins/` to register new tools
- Complete audit trail of every tool call

## v7.19.0 Engineering Hardening
- Lazy provider SDK imports (cold `import providers` ~14s → ~0.5s)
- Unified provider request builders for chat/stream/events
- Single-source VERSION (`version.py`) for app, reliability, navigation, tests
- Behavioural provider/storage tests; bounded requirements + pip-audit CI gate

## v7.18.0 Knowledge Scaling
- FTS-first retrieval (full text loads only on keyword fallback)
- Background indexing jobs: FTS rebuild, catalog refresh, embedding index
- Archived-duplicate restore from the Knowledge page
- Embedding-similar duplicate grouping

## v7.17.0 Research Projects
- Persistent project-scoped research with saved runs and source passages
- Evidence maps: quality-scored sources, claim support, coverage and gaps
- Gap-driven follow-up queries, runnable in one click
- One-click promotion of a finished project into Workspace Knowledge

## v7.16.0 Provider Intelligence
- Capability discovery with source/confidence per model
- Recorded provider health history (Chat, Routing, Reliability)
- Explainable Auto-routing with audited decisions
- Exact tokenizer adapters where available (tiktoken / Ollama), honest estimates elsewhere

## v7.15.1 Knowledge Scalability & Safety
- Candidate-blocked duplicate analysis
- Paginated Knowledge documents
- Safe canonical selection and recoverable duplicate archive

## v7.15.0 Knowledge Workflows
- Operational Knowledge workspace
- Exact and near-duplicate grouping
- Source metadata
- Batch stale/new catalog refresh
- Index health and workflow logging

## v7.14.1 Context Hardening
- Token adapter interface
- Attachment size/truncation diagnostics
- Improved request preview and utilisation health

## v7.14.0 Context Automation
- Automatic memory thresholds
- Smarter context selection
- Configurable recent-turn retention
- Optional request preview

## v7.13.1 UX Hardening
- Inline provider/model readiness
- Inline Knowledge toggle
- Universal context surface
- Three-tab Chat layout
- Responsive/touch hardening
- Live Research Intelligence inspector

## v7.13.0 Chat-first UX
- Conversation-first home screen
- Minimal sidebar
- Progressive disclosure
- Central Apps & Tools hub

## v7.12.0 Knowledge Intelligence
- Persistent Knowledge catalog
- SHA-256 content fingerprints
- Indexed/stale lifecycle visibility
- Workspace Knowledge statistics
- Exact duplicate-content detection
- Searchable catalog and refresh workflow

## Core capabilities
Multi-provider chat, true streaming, Workspaces, Prompt Library, Knowledge retrieval, semantic/hybrid retrieval, Research, Model Compare, Model Lab, Structured Output, versioned Artifacts, Usage, resilient routing, backup/restore, privacy, attachments, conversation memory and Help Centre.

## Run
On Windows, double-click `run_windows.bat`, or run `streamlit run app.py`. Data remains in `%USERPROFILE%\.peabox_streamlit_llm` and credentials remain outside release archives.

## Documentation
See `USER_GUIDE.md`, `FEATURES.md`, `CHANGELOG.md`, `VERSION_HISTORY.md`, `ROADMAP.md`, `RELEASE_NOTES_v7.12.0.md`, and `help/`.
