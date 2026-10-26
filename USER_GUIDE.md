
# PeaBox AI Workbench v7.9 User Guide

## Start
Run `run_windows.bat`, open Settings & API Vault, configure a provider, test it, then return to Chat and discover models.

## Create a Workspace
Open Productivity Center, create a Workspace, add persistent instructions, then select it in Chat.

## Add Knowledge
Upload documents in Productivity Center. Open Context & Knowledge, rebuild the FTS5 index, choose Keyword, FTS5 or Hybrid, and test retrieval.

## Manage context
Open Context & Knowledge > Context Calculator. Enter the model context window and output reserve. Safe is below 70%, Warning is 70-89%, Critical is 90% or higher. In Chat, critical history is trimmed from the request view while the original SQLite conversation remains stored.

## Read Knowledge citations
Knowledge supplied to the model is labelled [K1], [K2], etc. These IDs identify the retrieved source and chunk, not a public web citation.

## Research
Choose Tavily, Brave, SearXNG or Manual/Knowledge. Select the synthesis model, run research, check citations, and export Markdown, DOCX or source JSON.

## Model Lab
Select a suite and 1-4 models, set repeats, run, then compare median latency, TTFT, throughput and explicit test pass rates.

## Reliability
Use Reliability & Recovery to create a verified backup before upgrades. Use Resilient Routing only when opt-in retry/fallback behaviour is wanted.

## v7.9.1 privacy and attachments
Set a Workspace to Local-only to block cloud/external providers. Sensitive mode warns before transmission. In Context, add files, include/exclude each one, preview text, remove it, or promote it to Workspace Knowledge. Use Conversation Memory to summarise older turns while retaining the original conversation.

## Semantic Knowledge
Choose Ollama or OpenAI-compatible embeddings, enter a real embedding model, build the index and compare Semantic and Hybrid results. No vector results are simulated when embeddings are not configured.

## Structured Output
Create or paste a JSON Schema, choose the model and repair limit, then generate. PeaBox extracts JSON, validates it and optionally asks the model to repair invalid output.

## Artifact Versions
Open an Artifact, edit it, add a change note and save a new version. Compare any two saved versions using the unified diff view.

## Navigating v7.9.3
Use the four sidebar groups: Work, Knowledge & Outputs, Evaluate & Operate, and Setup & Help. The Help Centre article `Menu and Option Guide` explains every destination. Always extract upgrades to a new folder to avoid mixing `app.py` and `storage.py` from different versions.

## Response actions in v7.9.4
Use Save, Download and Reuse directly below an assistant response. Open the More menu for Branch conversation, Edit previous prompt and Save as prompt. The grouped navigation remains available on every page.


### Reliable generation in v7.9.5
Each Chat request has a unique request ID. PeaBox ignores stale generations and persists a completed assistant response once. If a stream is interrupted, partial text is retained where available.


### Focused workspace in v7.9.6
Use the sidebar search and conversation selector to move between chats. Open the compact Actions menu below an assistant answer for save, download, reuse, branch, edit and prompt-library actions.

### Chat input in v7.9.7
Press Enter to send and Shift+Enter to add a line. Open the three-dot menu below an answer for response actions.

### Accessibility in v7.9.8
Keyboard focus is visibly highlighted, reduced-motion preferences are respected, and the main workspace adapts for narrower browser widths.

### Diagnostics in v7.9.9
v7.9.9 includes privacy-safe diagnostic and support-bundle primitives for troubleshooting environment and startup issues. Credentials and conversation content are excluded by design.

## Knowledge Intelligence in v7.12.0
Open Context & Knowledge. Select a Workspace, inspect Knowledge statistics and document lifecycle states, search the catalog, and use Refresh Knowledge catalog after ingestion or document changes. Exact duplicate content is identified using SHA-256 fingerprints.

## v7.13.0 navigation
Start in Chat. Open Chat setup only when changing Workspace, prompt, provider or model. Use Apps & Tools for specialist model, output, memory and operational capabilities.

## v7.13.1 Chat workflow
Keep Chat setup collapsed for normal work. The status line above the composer shows the active provider/model, Knowledge state and included attachment count. Open Context & files to toggle Workspace Knowledge or upload files. Advanced contains generation and conversation-management controls.

## v7.14.0 Context Automation
In Chat > Advanced configure the memory threshold and recent-message retention. Existing stored memory can be injected when projected context reaches the threshold. Original chat history remains intact.

## v7.14.1 Request diagnostics
Enable Request preview in Chat > Advanced. Check utilisation, trimmed-history count, Knowledge sources and flagged oversized attachments before sending.

## v7.15.0 Knowledge workflow
Open Knowledge. Review Overview, inspect sources in Documents, test RAG in Search, review duplicate groups, then use Index health to refresh new/stale catalog entries.

## v7.15.1 Duplicate resolution
Open Knowledge > Duplicates, select the canonical document, review the archive count, confirm, then archive duplicates. Source content is retained in the Knowledge archive table rather than permanently discarded.
