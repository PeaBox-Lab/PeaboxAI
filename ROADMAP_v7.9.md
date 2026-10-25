
# PeaBox AI Workbench v7.9 Roadmap

## Release theme
**Context Intelligence & Knowledge Quality**

V7.9 should deepen the quality of the context sent to models before v8 introduces more autonomous tool execution. The release should focus on knowing what context PeaBox is sending, keeping that context inside model limits, improving Knowledge retrieval, and making internal sources traceable.

## P0 - Context Budget Manager
### Goal
Prevent conversations, Knowledge and attachments from silently overflowing model context windows.
### Planned capabilities
- Model context-window metadata in provider/model profiles.
- Configurable reserved output-token budget.
- Pre-send context calculation.
- Context usage status: Safe, Warning, Critical.
- Context contribution breakdown for System, Workspace, Prompt, Conversation, Knowledge and Attachments.
- User-selectable trimming policy when the projected context exceeds the budget.
- Never silently discard the current user prompt.

## P0 - Conversation Compaction
### Goal
Keep long conversations usable without deleting history.
### Planned capabilities
- Summarise older turns into a persisted conversation-memory block.
- Preserve the most recent turns verbatim.
- Manual "Compact conversation" action.
- Optional automatic compaction when a configurable context threshold is crossed.
- Preserve the original full chat in SQLite even when the model receives a compacted view.
- Clearly label generated summaries as summaries rather than original conversation text.

## P0 - Knowledge Citations
### Goal
Make internal Knowledge-assisted answers traceable.
### Planned capabilities
- Stable Knowledge source identifiers such as [K1], [K2].
- Source name and chunk number in retrieved context.
- Preserve page, slide or worksheet metadata when extractors can supply it.
- Display "Knowledge used" with source-level detail under answers.
- Artifact export retains Knowledge citations.
- Citation validator checks that cited Knowledge IDs exist in the retrieved context set.

## P1 - Hybrid Knowledge Retrieval
### Goal
Improve recall without forcing cloud embeddings.
### Planned retrieval modes
1. Keyword fallback.
2. SQLite FTS5/BM25.
3. Optional embeddings.
4. Hybrid lexical + vector ranking.
### Planned capabilities
- Local embedding option using a configured Ollama embedding model.
- OpenAI-compatible embedding option for users who choose cloud/gateway embeddings.
- Workspace-specific retrieval configuration.
- Adjustable top-k.
- Optional reranking stage.
- Re-index controls and index diagnostics.

## P1 - Retrieval Evaluation in Model Lab
### Goal
Measure whether Knowledge retrieval actually finds the correct evidence.
### Planned metrics
- Hit@K.
- Mean Reciprocal Rank for labelled retrieval cases.
- Source recall for human-labelled expected documents/chunks.
- Retrieval latency.
- Index mode comparison: BM25 vs embedding vs hybrid.
### Principle
Retrieval metrics remain objective; PeaBox will not convert them into an invented overall model-quality score.

## P1 - Attachment Context Controls
### Goal
Give users direct control over what an attachment contributes to a request.
### Planned capabilities
- Attachment preview before send.
- Include/exclude toggle per file.
- Extracted character/token estimate per attachment.
- Truncation warning.
- Persistent attachments within a conversation.
- Promote an attachment to Workspace Knowledge.

## P1 - Exact Token Counting Adapters
### Goal
Improve on the existing character-based context estimate when a reliable tokenizer is available.
### Planned design
- Provider/model-specific token-count adapter interface.
- Authoritative/provider tokenizer results labelled Exact only when appropriate.
- Character approximation remains available as Estimated.
- Context Inspector always shows provenance of the count.

## P2 - Knowledge Lifecycle Management
- Document fingerprinting and duplicate detection.
- Re-index when file content changes.
- Knowledge document status: indexed, stale, failed.
- Workspace Knowledge search and filters.
- Bulk remove/re-index.
- Document ingestion error reporting.
- Knowledge statistics by workspace.

## P2 - Privacy-aware Context Policy
- Workspace setting: Local models only.
- Warn before sending Knowledge marked sensitive to a cloud provider.
- Optional patterns for secrets and personal data detection before cloud requests.
- User-controlled redaction preview rather than silent destructive editing.

## P2 - Context Inspector 2.0
- Token-count provenance.
- Projected context window utilisation percentage.
- Reserved output tokens.
- Retrieved Knowledge chunks with scores.
- Conversation turns selected for the request.
- Full request preview with secrets masked.

## Engineering
- Migration 003_v79_context_knowledge.sql.
- Unit tests for budgeting, compaction and citation mapping.
- Retrieval benchmark fixtures.
- CI validation of migration sequence 001 -> 002 -> 003.
- Backup/restore coverage for v7.9 data structures.
- Documentation set updated from v1 through v7.9.

## Acceptance criteria
V7.9 is complete when:
1. PeaBox can calculate and display a context budget before sending a request.
2. Long chat history can be compacted without deleting the original conversation.
3. Knowledge-assisted answers can expose valid internal source IDs.
4. FTS5 remains usable without embeddings.
5. Embeddings are optional and provider-selectable.
6. Retrieval quality can be evaluated through repeatable Model Lab cases.
7. Context-count provenance distinguishes exact counts from estimates.
8. Backup, migrations and CI cover all v7.9 additions.

## Explicitly deferred to v7.10 / v8
- Arbitrary tool calling.
- Sandboxed Python execution.
- Autonomous agent loops.
- Plugin SDK.
- Multi-user permissions.
- Enterprise authentication.

These remain deferred so v7.9 can strengthen context quality before PeaBox expands model autonomy.
