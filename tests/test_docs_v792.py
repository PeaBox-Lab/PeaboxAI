
from pathlib import Path
def test_docs_v792():
 root=Path(__file__).parents[1]
 required=['RELEASE_NOTES_v7.9.2.md','RELEASE_CHECKLIST_v7.9.2.md','ADDITIONS_v7.9.2.md','IMPROVEMENTS_v7.9.2.md','UPGRADE_GUIDE_v7.9.2.md','KNOWN_ISSUES_v7.9.2.md']
 assert all((root/x).exists() for x in required)
 assert len(list((root/'help').glob('*.md')))>=16
