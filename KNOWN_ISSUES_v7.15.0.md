# Known Issues v7.15.0
- Near-duplicate similarity uses local normalized sequence matching and is intended for moderate personal Knowledge collections.
- Near-duplicate detection is O(n²); larger-corpus optimization remains future work.
- Background worker indexing is not yet included; catalog refresh shows synchronous progress.
- Duplicate groups are review-only in this release.
