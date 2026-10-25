
# Known Issues and Boundaries: v7.8

- Resilient routing is opt-in; ordinary Chat continues to use the explicitly selected provider and model unless the routing API is wired into a chosen workflow.
- A fallback is not attempted after partial response text has been received. This avoids mixing answers from different models.
- Provider health uses model discovery and may fail if an otherwise valid provider does not expose a model-list endpoint.
- Error classification is based on common status/error text and cannot cover every gateway implementation.
- Monetary cost remains unknown unless a trusted provider or gateway supplies it.
- Context Inspector token counts remain estimates unless a provider-specific tokenizer count is available.
- FTS5 availability depends on the SQLite build bundled with Python.
- The application remains intended primarily for a local, single-user deployment.
