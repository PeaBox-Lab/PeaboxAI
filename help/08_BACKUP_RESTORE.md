
# Backup and Restore
Create a verified backup before upgrades. The ZIP contains a SQLite snapshot, config and manifest with SHA-256 checksum. Restore validates structure, checksum and integrity, then creates an automatic pre-restore backup. Credentials remain in Windows Credential Manager and are excluded.
