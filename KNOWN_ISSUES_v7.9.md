
# Known Issues and Boundaries: v7.9
- Character-based token counts remain estimates unless an exact tokenizer is implemented.
- Hybrid mode does not fabricate embeddings; v7.9 uses existing lexical retrieval architecture and fallback.
- Page/sheet/slide metadata is limited by the current extraction path.
- Automatic conversation summarisation is not enabled because it would require a separate model call and validation workflow; v7.9 performs safe history trimming while preserving full storage.
- Privacy modes are recorded and surfaced; policy enforcement across every provider workflow should continue to be hardened.
- FTS5 depends on the Python SQLite build.
