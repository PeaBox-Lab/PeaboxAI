# PeaBox AI v7.17.0 Release Notes
## Research Projects
- Persistent research projects: group related research runs under a project (workspace-scoped, status active/completed/archived) in the new Research Projects page (Apps & Tools → Knowledge & creation, also linked from Research).
- Every project run now also writes its source passages to `research_passages_v711` (created in v7.11 but never written until now).
- Evidence maps per run: scored sources, claim↔citation support, coverage metrics (support ratio, average quality, high-quality source count) and detected evidence gaps.
- Source-quality scoring (0–100, deterministic): relevance 40, authority 25 (.gov/.edu/.ac., Wikipedia, HTTPS), completeness 25, recency 10 — with tier and component breakdown.
- Gap-driven follow-ups: targeted follow-up queries generated from the latest run's evidence gaps, runnable in one click as new project runs.
- One-click promotion: a finished project (all runs, reports, scored sources, evidence summaries) becomes a single Workspace Knowledge document, with `research-project` source metadata when the v7.15 metadata table is present. Markdown export included.

## Notes
- The classic Research page is unchanged behaviourally; it now links to Research Projects.
- `project_id` is added to `research_runs_v710` by a pragma-checked guard (no destructive migration). Migration 013 adds the projects table and indexes.

## Upgrade
Run the app once; migration 013 applies automatically. Existing research runs stay unassigned (project_id NULL) and remain visible on the Research page history paths that read them.
