
# Release Notes: v7.9.4 UI & Streaming Fixes

- Fixed missing left navigation on secondary pages by introducing a shared navigation component rendered by every page.
- Fixed duplicate response rendering by removing the forced post-stream rerun.
- Streaming now exits immediately on the provider done event.
- Consolidated response actions into one compact toolbar with a More menu.
- Disabled duplicate automatic Streamlit navigation while preserving the shared custom sidebar.
