# Improvements v7.17.0
- `research_passages_v711` (v7.11) is now actually written on every project run, so source passages survive independently of the JSON blob in the run row.
- Research collection/synthesis orchestration extracted into `research_projects.collect_results` / `synthesize_report` / `run_research` for reuse by project pages and follow-ups (classic Research page inline flow unchanged).
- Follow-up research reuses the previous run's source/provider settings instead of forcing reconfiguration.
- Promotion composes one readable project document (all runs chronologically, scored sources, evidence summaries) instead of the single-report "Save to Knowledge" used by the classic page.
- Indexes added on `research_runs_v710` and `research_passages_v711` for project/run lookups.
