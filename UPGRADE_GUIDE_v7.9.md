
# Upgrade Guide: v7.8 to v7.9
1. Create a verified v7.8 backup.
2. Close PeaBox.
3. Extract v7.9 into a new folder.
4. Run `run_windows.bat`.
5. Migration `003_v79_context_knowledge.sql` is applied automatically.
6. Open Context & Knowledge, select each active Workspace, and rebuild its FTS5 index.
7. Configure context windows for models that differ from the 32K default.
8. Run the automated tests or GitHub Actions before publishing changes.
