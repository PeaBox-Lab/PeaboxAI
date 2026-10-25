
# Generation Lifecycle and Recovery
PeaBox v7.9.5 assigns every Chat request a unique request ID and conversation owner. Only the active request may append output or persist the final assistant message. Completed responses are persisted once. If generation is interrupted, available partial output is preserved. If a stale request is detected after navigation or state replacement, it is discarded instead of being written into the active conversation.

For a stuck provider, stop the generation, close duplicate Streamlit processes, verify the provider endpoint, and review the rotating PeaBox log from Reliability & Recovery.
