# Roadmap

## Released
- v7.12.0 Knowledge Intelligence, v7.13.0 Chat-first UX, v7.13.1 UX Hardening,
  v7.14.0/14.1 Context Automation & Hardening, v7.15.0 Knowledge Workflows,
  v7.15.1 Knowledge Scalability & Safety.
- v7.16.0 Provider Intelligence — capability discovery, provider health history,
  exact-tokenizer adapters where available, smarter Auto model routing
  (see RELEASE_NOTES_v7.16.0.md and AUDIT_v7.16.0.md).
- v7.17.0 Research Projects — persistent project-scoped research on
  `research_runs_v710` / `research_passages_v711`, evidence maps, source-quality
  scoring, gap-driven follow-ups and one-click Knowledge promotion
  (see RELEASE_NOTES_v7.17.0.md).
- v7.18.0 Knowledge Scaling — FTS-first retrieval, background index jobs,
  archived-duplicate restore UI and embedding-backed duplicate grouping
  (see RELEASE_NOTES_v7.18.0.md).

- v7.19.0 Engineering Hardening — lazy provider SDK imports, unified provider
  request builders, single-source VERSION, behavioural provider/storage tests,
  bounded requirements with a pip-audit CI gate, F401 ruff gate,
  `foldercontext.py` moved to `tools/` (see RELEASE_NOTES_v7.19.0.md).

Remaining hardening debt (post-v7.19): migrate legacy string-presence tests to
behavioural ones, unify provider *transport* handling (not just request
building), and widen the ruff gate beyond fatal rules + F401.

## v8.0 Tool & Plugin Platform
Typed Tool Registry, scoped permissions, sandbox workers, approvals, plugin SDK
and auditing — carried over from the original platform roadmap.

## Historical milestones
v7.9.9 release hardening. v7.10.0 integrated browser research. v7.11.0 Research
Intelligence. v7.12.0 Knowledge Intelligence. Earlier history: see CHANGELOG.md
and VERSION_HISTORY.md.
