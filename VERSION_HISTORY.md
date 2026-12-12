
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


### v7.9.5: Reliable Generation
- Added request-scoped generation ownership, stale-stream rejection and idempotent completion.
- Corrected stop finalisation, release version metadata and Knowledge source labels.


### v7.9.6: Focused Workspace
- Modernised chat history with a searchable conversation selector.
- Consolidated response controls into one compact Actions menu.
- Refined spacing, borders and visual hierarchy.

### v7.9.7: Natural Chat and Action Hierarchy
- Native Enter-to-send chat input and quiet overflow response actions.
- Added UX audit, expanded roadmap and regression coverage.

### v7.9.8: Accessibility & Visual QA
- Keyboard-visible focus, reduced motion, responsive safeguards and accessibility regression coverage.

### v7.9.9: Release Candidate Hardening
- Added release validation, provider contract regression tests and privacy-safe diagnostics/support bundles.
- Preserved the complete v7.9.8 feature set without introducing experimental browser research into the stable baseline.

### v7.10.0: Integrated Local Browser Research
- Unified API, local-browser, direct-URL and manual research.
- Added safe source collection, synthesis, persistence, Chat handoff, Knowledge save and export.
## v7.11.0: Research Intelligence
- Added research planning, reranking, evidence-gap and claim mapping foundations.

## v7.12.0: Knowledge Intelligence
- Added persistent Knowledge catalog, fingerprints, lifecycle visibility, statistics, duplicate detection and catalog search/refresh.

## v7.13.0
Chat-first interface with progressive disclosure and consolidated access to advanced tools.

## v7.13.1
Hardened the Chat-first experience and completed Research Intelligence UI integration.

## v7.14.0
Added context automation and request-selection transparency for long conversations.

## v7.14.1
Hardened Context Automation with counting adapters and request diagnostics.

## v7.15.0
Knowledge Workflows turns document retrieval foundations into a manageable operational experience.

## v7.15.1
Scaled Knowledge management and introduced safer duplicate resolution.

## v7.16.0
Provider Intelligence: capability discovery, health history, exact tokenizers and explainable Auto-routing, shipped with the v7.16 code audit fixes (Anthropic system prompt, SQLite hardening, Windows-green tests, real CI).

## v7.17.0
Research Projects: persistent project-scoped research with evidence maps, source-quality scoring, follow-up queries and Knowledge promotion, completing the v7.17 roadmap item.

## v7.18.0
Knowledge Scaling: FTS-first retrieval, background index jobs, archive restore UI and embedding-backed duplicate detection.

## v7.19.0
Engineering Hardening: lazy SDK imports, unified provider builders, single-source VERSION, behavioural tests, dependency bounds with pip-audit CI, and staged ruff cleanup.

## v8.0.0
Tool & Plugin Platform: typed registry, scoped permissions, approvals, sandbox workers, plugin SDK and auditing — completing the original platform roadmap.
