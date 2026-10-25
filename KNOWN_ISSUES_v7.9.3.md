
# Known Issues v7.9.3
- A backup can still be blocked by third-party antivirus, synchronisation or database-inspection software holding the snapshot file.
- Compatibility bootstrap prevents missing-helper NameErrors, but mixed release folders remain unsupported; always extract to a clean directory.
- Streamlit page transitions may collapse expanded menu groups because each page is a separate rerun.
- Help articles are Markdown-based and do not yet provide context-sensitive popovers on every control.
