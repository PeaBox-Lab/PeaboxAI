# Roadmap

## Released
- v7.12.0 Knowledge Intelligence, v7.13.0 Chat-first UX, v7.13.1 UX Hardening,
  v7.14.0/14.1 Context Automation & Hardening, v7.15.0 Knowledge Workflows,
  v7.15.1 Knowledge Scalability & Safety.
- v7.16.0 Provider Intelligence — capability discovery, provider health history,
  exact-tokenizer adapters where available, smarter Auto model routing
  (see RELEASE_NOTES_v7.16.0.md and AUDIT_v7.16.0.md).

## v7.17 Research Projects
Persistent research sessions built on the existing `research_runs_v710` /
`research_passages_v711` tables: evidence maps across runs, source-quality
scoring, targeted follow-up queries for evidence gaps, and one-click promotion
of a finished project (report + sources) into Workspace Knowledge.

## v7.18 Knowledge operations at scale
True asynchronous/background indexing (from KNOWN_ISSUES_v7.15.1), archived-duplicate
restore UI, FTS-first retrieval so full document text loads only for hits,
embedding-backed near-duplicate candidates to replace lexical blocking misses.

## v7.19 Engineering hardening
Behavioural tests for providers/storage (replacing string-presence assertions),
single-source VERSION constant for tests, full provider request-builder
unification (`chat`/`stream_chat`/`stream_chat_events`), move `foldercontext.py`
to `tools/`, dependency upper-bounds/lockfile with `pip-audit` gating, lazy
provider SDK imports, and staged ruff cleanup beyond the fatal-rules gate.

## v8.0 Tool & Plugin Platform
Typed Tool Registry, scoped permissions, sandbox workers, approvals, plugin SDK
and auditing — carried over from the original platform roadmap.

## Historical milestones
v7.9.9 release hardening. v7.10.0 integrated browser research. v7.11.0 Research
Intelligence. v7.12.0 Knowledge Intelligence. Earlier history: see CHANGELOG.md
and VERSION_HISTORY.md.
