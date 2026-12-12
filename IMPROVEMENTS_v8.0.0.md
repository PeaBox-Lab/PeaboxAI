# Improvements v8.0.0
- Tool execution is uniformly governed: validation → permission → (approval) → sandboxed/in-process run → audit, instead of ad-hoc helper calls scattered across pages (the pre-v8.0 "safe local tools" in Advanced had no schema, permission or audit trail).
- Sandbox subprocesses inherit a whitelisted environment plus the parent's database profile (`PEABOX_APP_DIR`), so workers cannot silently read/write a different PeaBox profile and never receive API keys (they are not in the whitelist).
- Plugin loading is failure-isolated: syntax errors, raising `register()`, or a missing entry point are recorded per plugin while other plugins and built-ins keep working (verified in tests).
- Approval re-checks the *current* permission at approval time, so revoking a tool between queueing and approval takes effect.
- Audit storage is capped (arguments/results truncated) so text-heavy tools cannot bloat the database unboundedly.
