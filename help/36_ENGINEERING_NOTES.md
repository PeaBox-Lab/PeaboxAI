# Engineering notes (v7.19.0)

## Versioning
The version lives in exactly one place: `VERSION` in `version.py`. Reliability,
navigation, the app title and `pyproject.toml` derive from it, and tests import
it. To cut a release: bump `version.py` (and `pyproject.toml`, which tests check
against it), add the doc bundle, and the suite follows automatically.

## Provider layer
`providers.py` builds requests through one builder per family —
`_ollama_request`, `_anthropic_request`, `_openai_request` — shared by `chat()`,
`stream_chat()` and `stream_chat_events()`. Change request shape there, not in
three places. Cloud SDK clients are lazy (`_openai_client`,
`_anthropic_client`): importing providers must stay cheap and must not require
the SDKs for local-Ollama-only use. A subprocess test enforces that neither SDK
is in `sys.modules` after `import providers`.

## Testing conventions
New tests should be behavioural: fake transports/clients for providers,
tmp_path databases with `storage.DB_PATH` monkeypatched, and injected
functions instead of network. Legacy tests still include source-string wiring
assertions; don't add new ones for logic that can be executed.

## Dependencies & CI
Every requirement carries an upper bound; CI runs pytest + ruff (fatal rules +
F401) on Ubuntu and Windows and a hard pip-audit job. Bump a bound only after a
live smoke check of the new major. `bandit` is declared for ad-hoc security
runs (`bandit -r . -x tests,tools`) but is not (yet) a CI gate.
