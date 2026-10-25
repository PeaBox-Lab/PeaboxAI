
# Fixing WinError 32 During Backup

## Symptom
Windows reports that a temporary `workbench.db` file is being used by another process during cleanup.

## Cause
A SQLite connection can remain open even after leaving a `with sqlite3.connect(...)` block because the context manager commits/rolls back but does not guarantee closing in every affected code path.

## Fix in v7.9.3
PeaBox explicitly closes source, destination and integrity-check connections. Temporary files are created as closed named files and deletion is retried briefly when Windows still holds a handle.

## If it still occurs
1. Close other PeaBox windows.
2. Stop duplicate Streamlit processes from Task Manager.
3. Restart PeaBox and create the backup again.
4. Do not place the PeaBox data directory inside a synchronisation or antivirus quarantine workflow while backing up.
