# PeaBox AI Workbench - Full Changelog

This cumulative changelog covers the known product evolution from v1 through v7.8. The v3 source snapshot is the earliest code baseline available in the current upgrade workspace; v1-v2 entries therefore document established product milestones rather than line-by-line source diffs.

## v1 - Initial Workbench
### Added
- Initial Streamlit-based LLM workbench concept.
- Basic conversational interface and local configuration.
- Foundation for a single-user desktop-style AI workspace.
### Direction
- Proved the core idea of bringing model interaction into a user-controlled workbench.

## v2 - Multi-Model Expansion
### Added
- Broader model switching and provider configuration concepts.
- Improved reusable chat workflow.
### Improved
- Stronger local-first architecture direction.
- Reduced dependence on a single model/runtime.

## v3 - Multi-Provider Foundation
### Added
- Direct Ollama support.
- Remote Ollama access over SSH.
- Cloud and OpenAI-compatible provider layer.
- SQLite-backed persistent conversations.
- PDF, DOCX, XLSX/XLSM, PPTX, text, code and image attachment processing.
- Model discovery.
- Reasoning/thinking controls and generation parameters.
### Improved
- PeaBox evolved from a simple model interface into a persistent multi-provider workbench.

## v4 - Multi-Provider Workbench
### Added
- Dedicated Settings & API Vault page.
- Provider enable/disable controls.
- Preferred/default model configuration.
- Connection testing and model discovery from Settings.
### Improved
- Provider configuration separated from the chat workspace.
- API-key storage retained through the operating-system credential store.
- Cleaner navigation and daily-use workflow.

## v5 - Productivity Foundation
### Added
- Projects / Workspaces.
- Prompt Library.
- Persistent Knowledge Base foundation.
- Model Compare foundation.
- Usage/performance foundation.
- Progressive response presentation.
### Improved
- PeaBox began moving from multi-LLM chat towards an AI productivity environment.

## v6 - Productivity Build
### Added
- Research Mode.
- Artifacts.
- Response actions.
- Usage & Cost foundations.
### Improved
- Completed the core eight-pillar Productivity Build concept.
- Connected model interaction with reusable outputs and research workflows.

## v7.0 - Advanced Productivity
### Added
- Modes and generation presets.
- Favourite-model foundations.
- Safe local tools.
- Model Lab foundation.
- LiteLLM visibility foundation.
- Backup foundation.
### Improved
- Introduced P1/P2/P3 platform structures for future expansion.

## v7.1 - Integration & Stabilisation
### Added
- Workspace selector in Chat.
- Preset selector in Chat.
- Prompt Library loading into the composer.
- Knowledge retrieval in the request path.
- Response-to-Artifact actions.
- Usage/latency logging.
### Improved
- Previously separate productivity features became part of one Chat request pipeline.
- Added untrusted-reference boundaries around retrieved Knowledge.

## v7.2 - Research & Evidence
### Added
- Full search-to-report Research pipeline.
- Search controls and source deduplication.
- Evidence packs.
- Selected-model synthesis.
- Citation-number validation.
- Research history.
- Research-to-Artifact saving.
- Markdown, DOCX and source-JSON export.
### Improved
- Research moved from search-result display to evidence-grounded report generation.

## v7.3 - Provider-Independent Research
### Added
- Brave Search integration.
- Self-hosted SearXNG support.
- Manual / Knowledge research mode with no search API requirement.
- Uploaded file and Workspace Knowledge evidence sources.
### Improved
- Tavily became optional instead of mandatory.
- Retrieval and synthesis providers became independently selectable.

## v7.4 - True Streaming
### Added
- Provider-level streaming for Direct Ollama.
- Streaming through SSH Ollama.
- Anthropic streaming.
- OpenAI-compatible streaming.
- Stop Generation.
- Partial-response preservation.
- Time-to-first-token and throughput telemetry.
### Improved
- Responses appear when provider chunks arrive rather than after full generation completes.
- Stream failures preserve already-generated output.

## v7.5 - Usage & Performance
### Added
- Provider-reported token usage where available.
- Exact-versus-estimated token provenance.
- Request status and finish reason.
- TTFT, total duration and throughput capture.
- Usage & Performance dashboard.
### Improved
- Provider token counts are separated from character-based estimates.
- Monetary cost remains unknown instead of being fabricated when authoritative cost data is unavailable.

## v7.6 - Model Lab
### Added
- Persisted benchmark suites and cases.
- 1-4 model benchmark runs.
- 1-5 repeated trials.
- Exact output checks.
- Required-text checks.
- JSON Schema validation.
- Median latency, TTFT and throughput summaries.
- CSV and JSON benchmark export.
### Improved
- Automatic measurable checks are kept separate from subjective human quality scoring.

## v7.7 - Reliability, Recovery & Knowledge
### Added
- Versioned SQL migration framework.
- Schema migration tracking.
- Verified backup creation via SQLite backup.
- SHA-256 backup manifests.
- SQLite integrity validation.
- Restore validation and automatic pre-restore backup.
- Reliability & Recovery page.
- Rotating operational logs.
- SQLite FTS5/BM25 Knowledge retrieval.
- Context Inspector.
- pytest smoke tests.
- GitHub Actions CI for Windows/Ubuntu and Python 3.11/3.12.
### Improved
- Knowledge retrieval gained an indexed local-first mode with fallback.
- Repository engineering and recovery safety improved substantially.

## v7.8 - Resilient Routing & Release Governance
### Added
- Named resilient-routing profiles.
- Primary provider/model plus ordered fallbacks.
- Bounded retries.
- Exponential backoff.
- Retryable/non-retryable error classification.
- Routing-event persistence.
- Provider health checks.
- Migration 002_v78_resilience.sql.
- Mandatory release documentation inside the ZIP: Release Notes, Version History, Roadmap, Additions, Improvements, Upgrade Guide, Known Issues and cumulative Changelog.
### Improved
- Fallback is attempted only before model output starts, avoiding mixed-model answers.
- Authentication and malformed-request failures stop early.
- Release ZIPs are self-documenting and contain forward roadmap information.

## v7.9 - Context Intelligence & Knowledge Quality
### Added
- Context budget calculations and request-view critical trimming.
- Model context profiles and reserved outputs.
- Internal [K1] Knowledge evidence IDs.
- Workspace retrieval settings and privacy modes.
- Keyword, FTS5 and hybrid selections.
- Retrieval evaluation records and Context & Knowledge page.
- Full Features, User Guide and Help Centre documentation.
### Improved
- Knowledge is more traceable and context use more visible.
- Original conversations remain stored even when request history is reduced.

## v7.9.1 - Hardening
- Enforced Local-only Workspace provider policy.
- Added Sensitive-context warnings and privacy audit events.
- Added persistent attachment controls and promotion to Knowledge.
- Added context preflight before requests.
- Added Conversation Memory without deleting original messages.
- Added response branching and edit-last-prompt actions.
- Added Knowledge citation identifier validation in Chat.
- Added searchable in-app Help Centre.
- Added Ruff, Bandit and pip-audit checks to CI.

## v7.9.2 - Retrieval & Structured Workflows
- Added real optional Ollama/OpenAI-compatible embeddings and persistent vector chunks.
- Added semantic search and reciprocal-rank hybrid fusion with FTS5.
- Added Structured Output contracts, JSON extraction, JSON Schema validation and bounded repair.
- Added persisted structured runs.
- Added Artifact versions and unified diffs.

## v7.9.3 - Stability & Navigation
- Fixed WinError 32 during verified backup cleanup by explicitly closing SQLite connections and using retryable named temporary-file cleanup.
- Replaced direct historical init calls with compatibility bootstrap plus formal migrations.
- Redesigned the left menu into Work, Knowledge & Outputs, Evaluate & Operate, and Setup & Help groups.
- Disabled duplicate automatic Streamlit page navigation.
- Added detailed menu and targeted troubleshooting Help articles.

## v7.9.4 - UI & Streaming Fixes
- Added one shared grouped sidebar across all Streamlit pages.
- Removed the successful-stream forced rerun that caused duplicate/flickering output.
- Stop consuming stream events immediately after an explicit done event.
- Replaced scattered response actions with a compact Save, Download, Reuse and More toolbar.
