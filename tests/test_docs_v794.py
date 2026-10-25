
from pathlib import Path
def test_v794_docs():
 root=Path(__file__).parents[1]
 required=['RELEASE_NOTES_v7.9.4.md','RELEASE_CHECKLIST_v7.9.4.md','ADDITIONS_v7.9.4.md','IMPROVEMENTS_v7.9.4.md','UPGRADE_GUIDE_v7.9.4.md','KNOWN_ISSUES_v7.9.4.md']
 assert all((root/x).exists() for x in required)
 assert len(list((root/'help').glob('*.md')))>=20
