"""Single source of truth for the PeaBox version (v7.19.0).

``reliability.VERSION``, ``navigation.VERSION`` and the app title all derive
from here, and tests import ``VERSION`` instead of pinning literal strings in
eight files (the pre-v7.19 arrangement). Bump only this file per release.
"""
from __future__ import annotations

VERSION = "7.19.0"
