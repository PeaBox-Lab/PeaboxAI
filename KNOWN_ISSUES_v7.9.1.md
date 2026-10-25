
# Known Issues: v7.9.1
- Secret detection intentionally covers a conservative set of key-like patterns and is not a complete DLP engine.
- Sensitive mode warns but does not block; Local-only blocks cloud/external providers.
- Conversation Memory uses a selected model and should be reviewed before relying on it.
- Attachment image persistence is not included in the text registry path; image uploads still rely on the existing request workflow.
- Knowledge citation validation checks identifier existence, not whether every cited claim is semantically supported.
