
# Upgrade Guide: v7.7 to v7.8

1. Close any running PeaBox instance.
2. Create a verified v7.7 backup from Reliability & Recovery.
3. Extract the v7.8 ZIP into a new directory.
4. Run `run_windows.bat`.
5. PeaBox reuses `%USERPROFILE%\.peabox_streamlit_llm`.
6. Migration `002_v78_resilience.sql` is applied automatically.
7. Open Resilient Routing to create an optional routing profile.
8. Run Provider Health before relying on fallbacks.

## Rollback
- Close v7.8.
- Reopen v7.7 using the same data directory, provided no later incompatible migration has been introduced.
- For the safest rollback, restore the verified pre-upgrade backup from v7.7.

## Credentials
Credentials are not copied into the project directory. Existing Windows Credential Manager entries continue to be used.
