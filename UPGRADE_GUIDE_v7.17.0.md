# UPGRADE_GUIDE_v7.17.0
## From v7.16.0
1. Replace the app files (or `git pull`). No manual database steps: migration 013 applies on first run, and the `project_id` column is added to `research_runs_v710` by a pragma-checked guard in `research_projects._ensure_schema`.
2. Existing research runs, projects-independent data, settings and credentials are untouched. New tables/columns are additive; older code ignores them, so rollback is: restore v7.16.0 files + a pre-upgrade backup.
3. Research Projects appears under Apps & Tools → Knowledge & creation and via a link at the top of the Research page. Create a project (question required), then use its "Research in project" tab — source/synthesis settings work exactly as on the classic Research page.
4. Tip: after a run, open the Follow-ups tab to research the evidence gaps directly, and Promote & export when the project is complete.
