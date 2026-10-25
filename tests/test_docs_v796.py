
from pathlib import Path
def test_v796_docs():
 root=Path(__file__).parents[1]
 required=['RELEASE_NOTES_v7.9.6.md','RELEASE_CHECKLIST_v7.9.6.md','ADDITIONS_v7.9.6.md','IMPROVEMENTS_v7.9.6.md','UPGRADE_GUIDE_v7.9.6.md','KNOWN_ISSUES_v7.9.6.md']
 assert all((root/x).exists() for x in required)
 assert (root/'help'/'21_FOCUSED_UX.md').exists()
