
# PeaBox AI Workbench v7.8 Release Notes

## Release theme
**Resilient Routing and Release Governance**

V7.8 adds opt-in retry and fallback profiles, live provider health checks, routing-event auditing, and a complete release-documentation set inside the distributable ZIP.

## Additions
- Routing profiles with one primary target and up to two ordered fallbacks.
- Configurable retry count from 0 to 3.
- Exponential backoff based on a configurable initial delay.
- Error classification for retryable, non-retryable, and unknown failures.
- Provider health checks using model discovery and measured latency.
- Persistent routing-event log.
- New Resilient Routing page.
- Complete cumulative product history from v1 through v7.8.
- Separate Roadmap, Additions, Improvements, Upgrade Guide, Known Issues, and Release Notes files.

## Improvements
- Fallback is attempted only before any output is emitted.
- If a stream fails after partial output, PeaBox preserves the partial answer and does not mix output from another model.
- Authentication and bad-request failures are not repeatedly retried.
- Rate limits, temporary gateway failures, and timeouts can use bounded retries.
- Operational routing events are logged without API keys or prompt content.

## Upgrade notes
V7.8 reuses `%USERPROFILE%\.peabox_streamlit_llm`. Migration `002_v78_resilience.sql` creates only new routing tables. Existing chats, workspaces, knowledge, usage, research, benchmarks, and v7.7 backups remain unchanged.
