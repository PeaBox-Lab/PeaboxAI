
# PeaBox AI Workbench: Cumulative Version History

This log consolidates the known evolution of the PeaBox Streamlit LLM Workbench from the early releases through v7.8. Early v1–v3 entries describe the established product milestones available from the project history; the repository snapshot used for the current upgrade began with v3.

## v1: Initial Workbench
- Established the first Streamlit-based LLM workspace.
- Introduced basic model conversation and local configuration.
- Focused on proving a practical single-user AI workbench concept.

## v2: Multi-Model Expansion
- Expanded beyond the initial model connection.
- Improved provider configuration and model switching.
- Strengthened the local-first direction and reusable conversation workflow.

## v3: Multi-Provider Foundation
- Added Direct Ollama and remote Ollama over SSH.
- Added cloud and OpenAI-compatible provider architecture.
- Added SQLite conversation persistence.
- Added document, spreadsheet, presentation, code, and vision attachments.
- Added model discovery, reasoning controls, and generation parameters.

## v4: Multi-Provider Workbench
- Introduced the dedicated Settings & API Vault page.
- Separated provider configuration from day-to-day Chat.
- Added provider enable/disable, preferred models, connection testing, and cleaner navigation.
- Retained secure API-key storage through Windows Credential Manager.

## v5: Productivity Build
- Added Projects and Workspaces.
- Added Prompt Library.
- Added persistent Knowledge Base.
- Added Model Compare.
- Added Usage and Performance foundations.
- Added progressive response presentation.

## v6: Complete Productivity Pillars
- Added Research Mode.
- Added Artifacts and response actions.
- Expanded Usage into Usage and Cost foundations.
- Completed the eight-part Productivity Build.

## v7.0: Advanced Productivity
- Added modes, presets, favourite-model foundations, safe local tools, Model Lab foundations, LiteLLM visibility, and backup foundations.
- Added P1, P2, and P3 platform structures.

## v7.1: Integration and Stabilisation
- Integrated Workspace instructions, presets, Prompt Library, Knowledge retrieval, usage logging, and Artifacts into Chat.
- Added conversation search and response actions.

## v7.2: Research and Evidence
- Rebuilt Research Mode into search, evidence collection, synthesis, citation validation, history, artifacts, and export.

## v7.3: Provider-Independent Research
- Removed the hard Tavily dependency.
- Added Brave Search, SearXNG, and API-free Manual/Knowledge research.

## v7.4: True Streaming
- Added provider-level streaming for Ollama, SSH Ollama, Anthropic, and OpenAI-compatible providers.
- Added Stop Generation and partial-response preservation.
- Added TTFT, total duration, and estimated throughput.

## v7.5: Usage and Performance
- Added provider-reported token capture where available.
- Distinguished exact provider usage from character-based estimates.
- Added request status, finish reason, TTFT, throughput, and model-level dashboards.

## v7.6: Model Lab
- Added reusable benchmark suites, repeated trials, multi-model runs, exact/contains/JSON Schema checks, median summaries, and CSV/JSON export.

## v7.7: Reliability, Recovery and Knowledge
- Added formal SQL migration tracking.
- Added verified backup/restore, SHA-256 manifests, integrity checks, and automatic pre-restore backup.
- Added diagnostics, rotating logs, SQLite FTS5/BM25 retrieval, Context Inspector, tests, and GitHub Actions CI.

## v7.8: Resilient Routing and Release Governance
- Added bounded retries, exponential backoff, ordered provider/model fallbacks, health checks, and routing audit logs.
- Introduced the mandatory documentation bundle for every future ZIP: release notes, roadmap, additions, improvements, cumulative version history, upgrade guide, and known issues.

## v7.9: Context Intelligence & Knowledge Quality
- Added context budgets, Knowledge citation IDs, retrieval configuration, retrieval evaluation, critical request-history trimming, privacy modes and comprehensive help/user documentation.

## v7.9.1: Hardening
- Closed key v7.9 audit gaps in privacy enforcement, attachment UX, context preflight, conversation memory, response actions, Knowledge citation checking, in-app Help and CI quality gates.

## v7.9.2: Retrieval & Structured Workflows
- Completed the v7.9 line with optional semantic retrieval, hybrid fusion, validated/repairable structured output and versioned Artifacts.

## v7.9.3: Stability & Navigation
- Resolved Windows backup locking and startup initialisation failures, simplified navigation and substantially expanded option-level help.

## v7.9.4: UI & Streaming Fixes
- Restored navigation across all pages, removed duplicate final response rendering and consolidated response actions.


## v7.9.5: Reliable Generation
- Added request-scoped generation sessions and request IDs.
- Added stale-generation rejection and idempotent response persistence.
- Corrected Stop Generation finalisation.
- Removed forced rerun after successful streaming completion.
- Corrected backup version metadata and Knowledge label encoding.
- Added lifecycle and release regression tests.


## v7.9.6: Focused Workspace
- Searchable, compact conversation history.
- Progressive-disclosure response actions.
- Refined sidebar and chat visual hierarchy.

## v7.9.7: Natural Chat and Action Hierarchy
- Replaced the manual composer/Send control with native chat input.
- Consolidated six response actions into one overflow menu.

## v7.9.8
- Added accessibility and responsive UX hardening plus tests and documentation.

## v7.9.9: Release Candidate Hardening
- Added release validator, provider-contract tests and diagnostics/support bundle primitives.
- Updated roadmap for a fully integrated v7.10.0 Unified Research release.

## v7.10.0
- Integrated Playwright browser research into the complete application and existing Research page.
## v7.11.0: Research Intelligence
- Added research planning, reranking, evidence-gap and claim mapping foundations.

## v7.12.0: Knowledge Intelligence
- Added persistent Knowledge catalog, fingerprints, lifecycle visibility, statistics, duplicate detection and catalog search/refresh.

## v7.13.0: Chat-first UX
- Simplified primary navigation, added Apps & Tools, collapsed Chat setup and refined the main conversation canvas.

## v7.13.1: UX Hardening
- Added inline provider readiness, Knowledge control, context status, responsive/touch improvements and live Research Intelligence inspection.

## v7.14.0: Context Automation
- Added automatic memory thresholds, smarter history selection, recent-turn retention and request preview.

## v7.14.1: Context Hardening
- Added token-adapter boundary, attachment diagnostics and richer request preview.

## v7.15.0: Knowledge Workflows
- Redesigned Knowledge management and added duplicate grouping, source metadata, stale refresh and workflow logs.

## v7.15.1: Knowledge Scalability & Safety
- Added candidate blocking, pagination and recoverable duplicate archiving.

## v7.16.0: Provider Intelligence
- Capability discovery (source/confidence), recorded provider health history, exact tokenizer adapters (tiktoken/Ollama) and explainable Auto-routing with audited decisions; new Provider Intelligence page.
- Audit fixes: Anthropic system prompt preserved in non-streaming chat, OpenAI max_tokens/reasoning-Max handling unified, SQLite WAL/busy-timeout/foreign keys, Windows-green tests (explicit UTF-8), CI + pyproject + .gitignore added. See AUDIT_v7.16.0.md.

## v7.17.0: Research Projects
- Persistent project-scoped research on the v7.10/v7.11 stores: projects, per-run passages (v7.11 table now written), evidence maps with claim support and coverage, deterministic source-quality scoring, gap-driven follow-up queries, and one-click promotion/export of a whole project into Workspace Knowledge. New Research Projects page linked from Research and Apps & Tools.

## v7.18.0: Knowledge Scaling
- FTS-first retrieval with lazy document loading (docs=None) in Chat and Knowledge search; Knowledge toggle now honoured on the FTS path too.
- Background indexing jobs (FTS rebuild, catalog refresh, embedding index) persisted in knowledge_index_jobs_v718 with stale-job recovery; API keys never stored.
- Archived-duplicate restore UI with metadata/catalog handling and workflow logging.
- Embedding-backed duplicate grouping (cosine pairs over averaged chunk vectors) complementing lexical blocking.

## v7.19.0: Engineering Hardening
- Lazy OpenAI/Anthropic SDK imports (providers import ~14s -> ~0.5s cold), unified request builders (_ollama_request/_anthropic_request/_openai_request) across chat/stream/events, single-source VERSION in version.py with tests importing it, behavioural provider/storage tests, upper-bounded requirements + hard pip-audit CI job, F401 added to the ruff gate (40 unused imports removed), foldercontext.py moved to tools/.

## v8.0.0: Tool & Plugin Platform
- Typed Tool Registry (JSON-Schema arguments, risk levels) with built-ins: text_stats, text_transform, json_pretty, hash_text, calculator, knowledge_search.
- Per-workspace scoped permissions (allow/ask/deny, safe defaults), approval queue, and complete audit logging (tools_audit_v80).
- Sandbox subprocess workers (tool_sandbox) with timeouts, env whitelisting and output caps for the calculator and all plugin tools; AST-whitelist calculator (no eval).
- Plugin SDK: tools/plugins/*.py register(registry) files, failure-isolated loading, persistent enable/disable, example plugin included. New Tools Platform page (registry, runner, approvals, audit, plugins), linked from Chat Advanced and Apps & Tools.
