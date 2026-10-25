
from pathlib import Path
def test_v791_docs_and_help():
 root=Path(__file__).parents[1]
 required=['RELEASE_NOTES_v7.9.1.md','RELEASE_CHECKLIST_v7.9.1.md','ADDITIONS_v7.9.1.md','IMPROVEMENTS_v7.9.1.md','UPGRADE_GUIDE_v7.9.1.md','KNOWN_ISSUES_v7.9.1.md']
 assert all((root/x).exists() for x in required)
 assert len(list((root/'help').glob('*.md')))>=13
