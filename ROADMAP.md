# PeaBox Roadmap

## v7.9.8: Accessibility & Visual QA (Delivered)
- Keyboard-visible focus treatment.
- Reduced-motion preference support.
- Responsive safeguards below 900 px.
- Clearer text-first response actions.
- Accessibility audit and regression tests.

## v7.9.9: Release Candidate Hardening
### Essentials
- Provider contract tests for Ollama, Anthropic and OpenAI-compatible adapters.
- Fault-injection tests for timeouts, disconnects, cancellation and malformed responses.
- Upgrade, backup and restore validation.
- Performance profiling for long chats and larger knowledge stores.
- Security and dependency review.
### Good to have
- Browser screenshot regression tests and automated viewport checks.
- First-run diagnostics and exportable support bundle.

## v8.0: Tool & Plugin Platform
- Typed Tool Registry, permission scopes, sandbox worker, plugin SDK, approval workflow and tool-call auditing.
