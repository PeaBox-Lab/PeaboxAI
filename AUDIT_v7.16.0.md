# PeaBox AI Workbench — Audit (v7.16.0, December 2026)

Scope: full repository at v7.15.1 (app.py, 16 pages, 29 root modules, 20 migrations
files 001–011, 33 test files, docs). Method: code inspection plus executed checks —
full pytest baseline, `ruff check`, migration review, credential/backup flow review.
Findings are severity-rated; **Fixed** = resolved in v7.16.0, **Planned** = roadmapped.

## Verdict
A genuinely capable local-first workbench (multi-provider streaming, resilient
routing, verified backups, SSRF-guarded browser research, privacy-mode enforcement,
generation lifecycle safeguards) whose main risks are no longer features but
**engineering hygiene**: the test suite did not run on the primary platform
(Windows), provider code paths had drifted apart with a real correctness bug,
advertised infrastructure (CI) did not exist, and several data-layer/schema assets
were created but never wired up. v7.16.0 fixes the P1 items and wires the dead
health schema into Provider Intelligence.

## Baseline measurements (v7.15.1, Windows, Python 3.11)
- Tests: 64 passed, 6 failed, 1 collection error (2 errors share one root cause, F-01).
- `ruff check .` (defaults): 174 findings (79 import-sort, 40 unused imports, 28 blind-except).
- Version literal `7.15.1` pinned in 3 code files and 8 test files.
- `provider_health` table: created in migration 001, referenced by **zero** lines of code.
- `.github/` absent despite CHANGELOG v7.7 claiming "GitHub Actions CI"; no `.gitignore`, no `pyproject.toml`.

## Findings

### F-01 — Test suite broken on Windows (HIGH) — Fixed
13 bare `Path.read_text()` calls in tests default to cp1252 on Windows and crash on
UTF-8 characters in `app.py` (e.g. the ⏹ stop icon), plus all files are read without
an explicit encoding everywhere. Linux CI would mask this entirely.
*Fix:* every test read now uses `read_text(encoding="utf-8")`; suite green on Windows,
and CI now includes a `windows-latest` job so it cannot regress silently.

### F-02 — Anthropic system prompt dropped in non-streaming path (HIGH) — Fixed
`providers.chat()` skipped `system` messages entirely, while `stream_chat()`/
`stream_chat_events()` forwarded them. Any non-streaming Anthropic caller (Model
Compare, Research synthesis, Structured Output, Conversation Memory) silently lost
workspace instructions, presets and memory summaries.
*Fix:* one shared `_anthropic_messages()` helper used by all three paths; regression
test `test_anthropic_messages_keep_system_prompt`.

### F-03 — OpenAI `chat()` parameter drift (MEDIUM) — Fixed
`max_tokens` was only sent when `use_defaults` was off, and reasoning `Max` was
silently dropped (only Low/Medium/High matched). *Fix:* `max_tokens` always sent;
`_reasoning_effort()` maps Max→high. Regression test added.

### F-04 — Dead schema: `provider_health` never used (MEDIUM) — Fixed (wired)
Created in migration 001; health checks in Routing/Reliability were ephemeral.
*Fix (v7.16):* `provider_intelligence.record_health/health_history/health_summary`,
written by Chat completions, Routing checks and the new page; summarised in
Routing + Reliability; nullable `model` column added by schema guard.

### F-05 — Capability inference false positives, no context data (MEDIUM) — Fixed
`infer_cloud_capabilities` used raw substrings (`"vl" in model` ⇒ vision for
`novl-2`; `"o1"` matches unrelated names). No context-window or tools capability.
*Fix:* `provider_intelligence.infer_capabilities` — token/prefix matching,
context catalogue with source/confidence, provider-reported Ollama data trusted.

### F-06 — Token counting always estimated despite "adapter" boundary (MEDIUM) — Fixed (partial)
`token_adapters` existed but `context_automation` called it without provider/model;
every count was `len//4`. *Fix:* tiktoken exact counts where available, Ollama
`/api/tokenize` via `count_tokens_exact`, method threaded through context strategy
and reported in provenance. Partial: Claude/Gemini exact APIs not yet wired.

### F-07 — SQLite connection hygiene (MEDIUM) — Fixed
`storage.connect()` had no busy timeout, foreign keys declared but never enforced,
no WAL despite Streamlit rerun concurrency, and default 5s lock timeout.
*Fix:* WAL + `busy_timeout=5000` + `foreign_keys=ON` (best-effort), 30s connect
timeout; restore deletes stale `-wal`/`-shm` sidecars.

### F-08 — No CI / packaging / ignore rules despite claims (MEDIUM) — Fixed
CHANGELOG v7.7 advertises GitHub Actions CI; none existed. No `pyproject.toml`
(ruff/pytest unconfigured — 174 ungated findings), no `.gitignore` (risk of
committing `*.db`, backups, logs). *Fix:* `.github/workflows/ci.yml`
(Ubuntu+Windows, 3.11/3.12), `pyproject.toml` (fatal-rules ruff gate), `.gitignore`.

### F-09 — Provider code triplication (MEDIUM) — Partially fixed
`chat`/`stream_chat`/`stream_chat_events` duplicate payload building per provider;
F-02/F-03 are direct consequences. v7.16 unified the Anthropic conversion and
reasoning mapping, but full unification into one request builder remains planned.

### F-10 — Performance hot spots (MEDIUM) — Planned
- app.py fallback `retrieve_knowledge` scans and `count()`s every knowledge
  document's full content per message; hybrid retrieval loads all workspace
  documents into memory (`rows('SELECT name,content …')`) on every chat turn.
- Every `rows()`/`run()` opens a new connection; `list_conversations()` is a full
  scan ordered in Python-side filters; no index on `messages(conversation_id)`.
- Near-duplicate detection is O(n·L) SequenceMatcher over full texts (mitigated
  by candidate blocking in v7.15.1, still CPU-bound).
*Planned:* FTS-first retrieval with content fetched only for hits, connection
reuse/context manager, pagination already started in v7.15.1 — continue in v7.18.

### F-11 — Documentation/version hygiene (LOW) — Fixed
`ROADMAP.md` contained the v7.15/v7.16 sections duplicated 3× with contradictions;
version string scattered and pinned in 8 test files (every bump is an 8-file edit).
*Fix:* ROADMAP rewritten (this release); version pins updated to 7.16.0. A single
`VERSION` import in tests remains planned (v7.19).

### F-12 — `foldercontext.py` shipped in app root (LOW) — Planned
A 1,200-line interactive folder-export utility sits in the release root beside app
modules. Harmless but confusing; move to `tools/` in v7.19.

### F-13 — Style debt ungated (LOW) — Partially fixed
174 default-ruff findings: dense one-liner modules, wildcard imports in pages
(`from storage import *` without `__all__`), 28 blind `except Exception`.
CI now gates fatal rules (E9/F63/F7/F82); full cleanup is a v7.19 track.
Note: the first import of `providers` takes ~15s on a cold Windows/AV-scanned
machine (OpenAI+Anthropic SDK import cost) — consider lazy SDK imports in v7.19.

### F-14 — Dependency risk (LOW) — Partially fixed
`requirements.txt` uses open lower bounds (`streamlit>=1.48`, no upper bounds or
lockfile) except playwright/beautifulsoup4. A breaking upstream release can break
installs silently. *Fix so far:* tiktoken added as optional-with-fallback;
pinning/lockfile planned (v7.19). `pip-audit`/`bandit` are declared but not gated.

### F-15 — Invalid page icon breaks page discovery (MEDIUM) — Fixed
Found by the v7.16 AppTest smoke run: `page_icon="▦"` (U+25A6) in
`pages/16_Apps_Tools.py` and the `navigation.py` TOOLS entry is rejected by
current Streamlit emoji validation, which can break startup page discovery.
*Fix:* icon changed to 🧩 in both places; regression test added.

## Security review (no critical findings)
Good: API keys only in the OS keyring (never `config.json`); backups are
SHA-256-manifested, integrity-checked, with automatic pre-restore backup and a
strict member allowlist on restore; browser research resolves DNS, blocks
non-global IPs, route-guards every subresource, and treats content as untrusted
evidence; `local-only` privacy mode hard-blocks cloud providers before send;
sensitive-pattern scanning warns (not blocks) — acceptable for a local tool.
Residuals: DNS-rebinding TOCTOU between validation and fetch in browser research
(guard re-validates per request, which largely closes it); `config.json` travels
inside backup ZIPs unencrypted (contains no keys, but do contain hostnames/URLs —
treat backup files as sensitive); exception text stored in `provider_health`
messages is truncated and type-only from Chat paths by design.

## Test quality
Suite is mostly source-string assertions (checks that code *contains* wiring) plus
some true behavioural units (lifecycle, resilience classification, chunking,
fingerprinting). Weaknesses found: no DB isolation (new v7.16 tests introduce the
`tmp_path` + `storage.DB_PATH` monkeypatch pattern), string-pinned versions,
Windows-blind encoding. Behavioural coverage around providers/storage is the
biggest gap — v7.19.

## What v7.16.0 built (the roadmap item)
Provider Intelligence: capability discovery (source/confidence), recorded health
history + summaries, explainable Auto-routing with audited decisions and one-click
Chat default, exact tokenizer adapters (tiktoken + Ollama), plus F-01/F-02/F-03/F-07
fixes and CI/packaging scaffolding. Details: RELEASE_NOTES_v7.16.0.md.
