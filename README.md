# PeaBox Streamlit LLM Workbench v7

Advanced Productivity release with P0, P1, P2 and P3 foundations.

## Included
- Dedicated Settings/API Vault
- Projects, Prompt Library, persistent Knowledge and Artifacts
- Parallel Model Compare
- Research Mode
- Presets, Favorites schema, Safe Local Tools
- Usage/Cost schema and Model Benchmark history
- Portable backup excluding credentials
- Existing SSH Ollama, Direct Ollama, cloud providers, vision, attachments and SQLite chats

## Safety boundaries
Local Tools do not expose shell, filesystem, arbitrary imports or network execution. LiteLLM mutation and untrusted arbitrary Python execution are intentionally not enabled.

## Run
Double-click `run_windows.bat`. Existing `%USERPROFILE%\.peabox_streamlit_llm` data is preserved.

## v7.2 Research Mode
Research Mode now runs a complete evidence workflow: configurable Tavily retrieval, source deduplication, source-pack construction, selected-LLM synthesis, inline numbered citations, citation-number validation, persistent history, artifact saving, and Markdown/DOCX/JSON exports.

Retrieved web content is explicitly treated as untrusted evidence rather than instructions. Reports instruct the model to identify conflicting evidence and evidence gaps instead of silently combining inconsistent claims.

## v7.3 Provider-Independent Research
Research Mode no longer depends on Tavily. PeaBox can use Tavily, Brave Search, a configured SearXNG instance, or Manual / Knowledge mode. Manual mode requires no web-search API and combines pasted evidence, uploaded research files and persistent workspace Knowledge before using the selected LLM for source-grounded synthesis.

## v7.4 True Streaming and Stop Generation
Chat responses are now consumed from provider streaming APIs rather than being animated after completion. Direct Ollama uses newline-delimited streaming, SSH Ollama uses a cancellable `curl -N` process, Anthropic uses its message stream, and OpenAI-compatible providers use streamed chat completions. The Chat interface includes Stop Generation, preserves partial output, and displays time to first token, total generation time, and estimated generation speed.

## v7.5 Usage & Performance
Streaming telemetry now distinguishes provider-reported token counts from PeaBox character-based estimates. OpenAI-compatible providers request final stream usage, Anthropic records final message usage, and Ollama reads metrics from its final streaming chunk. The Usage & Performance page shows request status, time to first token, total duration, throughput, token provenance and per-model aggregates. PeaBox does not invent monetary cost when a trusted cost source is unavailable.

## v7.6 Model Lab
Model Lab adds repeatable benchmark suites across 1–4 selected models with configurable repeated trials. Each trial records latency, time to first token, output tokens, throughput, request status and explicit test results. Built-in checks support exact output, required text, and JSON Schema validation. Model summaries use medians for latency/TTFT/throughput and report automatic-check pass rates separately from human quality scores. Benchmark results can be exported as CSV or JSON.

## v7.7 Reliability, Recovery & Knowledge
V7.7 adds versioned schema migration tracking, verified backup/restore with SHA-256 manifests and SQLite integrity checks, rotating operational logs, a Reliability & Recovery diagnostics page, SQLite FTS5/BM25 knowledge retrieval with fallback, and a context inspector. The repository also gains pytest smoke tests and GitHub Actions CI across Windows/Ubuntu and Python 3.11/3.12.

## v7.8 Resilient Routing and Release Governance
V7.8 adds opt-in bounded retries, exponential backoff, ordered provider/model fallbacks, provider health checks, and persistent routing events. Fallbacks occur only before output begins, so PeaBox does not combine partial answers from different models.

Every distributable ZIP now includes complete release documentation:
- Release notes
- Cumulative version history
- Roadmap
- Additions
- Improvements
- Upgrade guide
- Known issues
- Changelog

## Detailed release history and roadmap
This package now includes a full cumulative `CHANGELOG.md` covering v1 through v7.8 and a detailed `ROADMAP_v7.9.md` for the next Context Intelligence & Knowledge Quality release. `DOCUMENTATION_INDEX.md` lists the complete documentation bundle.

# v7.9 Documentation
- `FEATURES.md`: complete feature catalogue.
- `USER_GUIDE.md`: end-to-end usage guide.
- `help/`: task-oriented Help Centre articles.
- `RELEASE_NOTES_v7.9.md`: current release details.
- `CHANGELOG.md` and `VERSION_HISTORY.md`: cumulative history.
- `ROADMAP.md`: next releases.
- `UPGRADE_GUIDE_v7.9.md` and `KNOWN_ISSUES_v7.9.md`: safe adoption guidance.

# v7.9.2 Retrieval & Structured Workflows
This release adds real optional semantic embeddings, hybrid FTS5/vector retrieval, JSON Schema structured outputs with validation and bounded repair, and versioned Artifacts with unified diffs. See the current release documentation and Help Centre for setup and boundaries.

# v7.9.3 Stability & Navigation
This maintenance release fixes Windows backup file locking, removes fragile startup dependencies on historical init helpers, reorganizes the left menu into four collapsible groups and expands Help for each PeaBox option.

# v7.9.4 UI & Streaming Fixes
V7.9.4 keeps the grouped left navigation visible on every page, prevents the final streamed response from appearing twice, and consolidates response actions into a compact toolbar.
