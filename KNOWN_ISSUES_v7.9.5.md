
# Known Issues v7.9.5
- Streamlit executes a generation inside the active script run, so cancellation responsiveness still depends on rerun behavior and provider stream cleanup.
- Provider-side compute may continue briefly when an upstream SDK or gateway cannot cancel an in-flight request immediately.
- The application remains primarily a local, single-user deployment.
