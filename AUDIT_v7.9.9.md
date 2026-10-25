
# PeaBox AI Workbench v7.9.9 Audit

## Release-candidate focus
v7.9.9 intentionally does not add the experimental local-browser research pack. It hardens the complete v7.9.8 baseline before the larger v7.10 integration.

## Essentials added
- Release validation script for required assets and compilation.
- Provider contract/source checks covering streaming entry points and cleanup primitives.
- Local diagnostics module and privacy-safe support bundle generator.
- Full inherited regression-suite execution.
- Version alignment to v7.9.9.

## Risk controls retained
- v7.9.5 generation ownership and stale-stream controls.
- v7.9.6 focused navigation.
- v7.9.7 native chat input and progressive-disclosure actions.
- v7.9.8 focus-visible, reduced-motion and responsive safeguards.

## Deferred to v7.10
Unified Tavily + Local Browser + Direct URL research, persistent research runs, Save to Knowledge and request/redirect-level browser network policy.
