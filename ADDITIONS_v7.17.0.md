# Additions v7.17.0
- `research_projects.py` — source-quality scoring (`score_source`/`score_sources`), `evidence_map`, `follow_up_queries`, project CRUD (`create_project`, `list_projects`, `get_project`, `set_project_status`, `delete_project`), `save_project_run` (writes passages), `list_project_runs`/`list_run_passages`, `project_summary`, `project_markdown`, `promote_project_to_knowledge`, and shared orchestration (`collect_results`, `synthesize_report`, `run_research`).
- `migrations/013_v717_research_projects.sql` — `research_projects_v717` + indexes on projects, runs, passages.
- `pages/18_Research_Projects.py` — project workspace: create/open projects, run research into a project, evidence-map and follow-up tabs, promote/export/delete. Linked from Research page and Apps & Tools.
- `help/34_RESEARCH_PROJECTS.md`.
- `tests/test_v717_research_projects.py` — 13 tests (quality scoring, evidence maps, follow-ups, project/passage persistence, promotion incl. source metadata, offline Manual collection, injected-chat synthesis, migration chain 006+007+013).
