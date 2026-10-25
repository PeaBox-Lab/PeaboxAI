
# Release Notes: v7.9.3 Stability & Navigation

- Fixed Windows backup cleanup failure caused by lingering SQLite handles.
- Added explicit close semantics for snapshot, integrity check and validation databases.
- Removed the fragile direct `init_v74()` startup dependency through a compatibility bootstrap.
- Added grouped, collapsible left navigation and disabled duplicate Streamlit automatic page navigation.
- Expanded Help with a complete menu/options guide and specific WinError 32/startup troubleshooting articles.
