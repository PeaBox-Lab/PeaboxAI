
# Known Issues v7.9.4
- Streamlit runs generation synchronously in the active script; Stop Generation remains subject to Streamlit rerun behavior and provider connection cancellation support.
- Browser-native clipboard copy is not added because Streamlit has no universal first-party clipboard button in the current implementation.
- Very narrow browser widths may wrap toolbar labels; the overflow menu keeps secondary actions compact.
