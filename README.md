# PeaBox AI Workbench v7.9.9

A local-first, multi-provider Streamlit workspace for local, remote and cloud LLMs.

## v7.9.9 Reliability Release
- Single-owner generation sessions with unique request IDs.
- Stale request and late-chunk rejection.
- Idempotent assistant-response persistence.
- Corrected Stop Generation finalisation and removed an undefined-variable path.
- No forced rerun after successful completion.
- Version-correct backup manifests and diagnostics.
- Corrected Knowledge source-label encoding.
- Regression tests for lifecycle, documentation and prior v7.9.4 behavior.

## Run
On Windows, double-click `run_windows.bat`, or run `streamlit run app.py`. Application data remains under `%USERPROFILE%\.peabox_streamlit_llm`. Credentials remain outside release archives.

## Documentation
See `USER_GUIDE.md`, `FEATURES.md`, `CHANGELOG.md`, `VERSION_HISTORY.md`, `ROADMAP.md`, `RELEASE_NOTES_v7.9.9.md`, and `help/`.

## Focused UX
Conversation history is now searchable and compact. Secondary answer actions are grouped into one quiet Actions menu so responses remain the visual focus.

## Natural chat
Press Enter to send, Shift+Enter for a new line, and use the quiet three-dot menu for response actions.

## v7.9.9 Release Candidate
Adds release validation, provider contract regression coverage and privacy-safe diagnostics while keeping the v7.9.8 UX/accessibility baseline stable.
