
# Known Issues v7.9.2
- JSON-vector storage is suitable for personal/local workspaces, not million-chunk enterprise corpora.
- Semantic indexing makes one embedding request per chunk and can be slow on large Knowledge sets.
- Reranking is reciprocal-rank fusion, not a cross-encoder reranker.
- Provider-native constrained decoding is not used consistently across all providers; PeaBox validates after generation.
- Structured repair can still fail and remains bounded.
- Existing attachment extractors do not yet preserve full page/sheet/slide metadata in every path.
