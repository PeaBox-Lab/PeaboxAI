# Known Issues v8.0.0
- **No in-Chat tool calling yet**: models cannot invoke tools during a conversation. Tools run via the Tools Platform page and `execute_tool(...)`. Automatic provider tool-calling (OpenAI/Ollama formats, streaming round-trips) is planned for v8.1.
- Sandbox is process isolation, not a container: plugin code runs as the same OS user (with env scrubbing, timeout and output cap). Do not load plugins you would not import in-process.
- Sandbox workers re-import the registry (and thus storage) per call: ~0.3–1s startup overhead per sandboxed call on Windows. A persistent worker pool is future work.
- Plugin enable/disable is global (not per-workspace); permissions are per-workspace. A plugin tool's risk can be overridden per workspace but its sandbox execution cannot be turned off.
- Audit arguments/results are capped at 4,000 stored characters — full payloads of very large text tools are truncated in the log (by design).
- Calculator rejects anything outside its AST whitelist (no functions, names, or attribute access); `2**100` style inputs are rejected by exponent guards.
- Registry plugin reload (UI button) rebuilds the registry for the server process; other already-open browser sessions keep their old registry until their next full page load.
- Carried over: legacy source-string tests remain for older pages; provider transport unification and live-API CI coverage are still open debt.
