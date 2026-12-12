# Known Issues v7.19.0
- Upper bounds reflect the majors the code is exercised against (openai 3.x, anthropic 2.x, pandas 3.x in the dev environment). Live-provider behaviour is covered by fake-client tests, not real API calls in CI; bump a bound deliberately after a live smoke check.
- `keyring<26` is pinned tight; keyring 26+ will require a one-line bound bump after verification.
- pip-audit gates the freshly installed CI environment; a newly disclosed CVE in a transitive dependency can turn CI red until an upstream fix lands (that is the gate working as intended).
- The streaming paths still duplicate transport handling (requests vs SSH subprocess vs SDK streams); only request *building* is unified. Transport unification remains future work.
- Many older tests still assert source-code substrings (wiring checks). New work should follow the v7.19 behavioural pattern; wholesale migration of legacy string tests is gradual.
- Ruff still does not gate style rules (E501 dense one-liners, import sorting, blind-except) — only fatal rules + F401. See AUDIT_v7.16.0.md F-13.
- Carried over: in-process background jobs (v7.18) are interrupted by server shutdown; source-quality/evidence heuristics (v7.17) are guidance, not ground truth.
