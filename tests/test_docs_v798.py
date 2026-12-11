
from pathlib import Path
def test_docs():
 r=Path(__file__).parents[1]; req=['ACCESSIBILITY_AUDIT_v7.9.8.md','RELEASE_NOTES_v7.9.8.md','RELEASE_CHECKLIST_v7.9.8.md','ADDITIONS_v7.9.8.md','IMPROVEMENTS_v7.9.8.md','UPGRADE_GUIDE_v7.9.8.md','KNOWN_ISSUES_v7.9.8.md']; assert all((r/x).exists() for x in req) and 'v7.9.9' in (r/'ROADMAP.md').read_text(encoding="utf-8")
