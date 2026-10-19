# Improvements in v7.8

- Retries are bounded and use exponential backoff.
- Authentication and malformed-request failures stop early.
- Fallback occurs only before output starts, preventing mixed-model responses.
- Partial streamed output remains attributable to one provider/model.
- Routing attempts are auditable without storing prompts or credentials.
- Distribution ZIPs now document what changed, what remains, and what comes next.
- Application title and package metadata are aligned to v7.8.
