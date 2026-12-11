
from pathlib import Path
def test_v799_docs():
 r=Path(__file__).parents[1]; req=['AUDIT_v7.9.9.md','RELEASE_NOTES_v7.9.9.md','RELEASE_CHECKLIST_v7.9.9.md','ADDITIONS_v7.9.9.md','IMPROVEMENTS_v7.9.9.md','UPGRADE_GUIDE_v7.9.9.md','KNOWN_ISSUES_v7.9.9.md']; assert all((r/x).exists() for x in req); assert 'v7.10.0' in (r/'ROADMAP.md').read_text(encoding="utf-8")
