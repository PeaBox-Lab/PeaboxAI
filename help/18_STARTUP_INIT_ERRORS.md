
# Startup Initialisation Errors

## `NameError: init_v74 is not defined`
This usually indicates mixed files from different releases, such as a newer `app.py` beside an older `storage.py`.

## Fix in v7.9.3
Startup uses a compatibility bootstrap that discovers available `init_*` functions safely and then runs formal SQL migrations. A missing historical helper no longer causes an immediate NameError.

## Recommended clean upgrade
1. Extract each release into a new empty folder.
2. Do not overwrite an older source directory.
3. Keep application data in `%USERPROFILE%\.peabox_streamlit_llm`.
4. Start with `run_windows.bat` from the new folder.
