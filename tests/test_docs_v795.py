
from pathlib import Path
def test_v795_docs():
 root=Path(__file__).parents[1]
 required=['RELEASE_NOTES_v7.9.5.md','RELEASE_CHECKLIST_v7.9.5.md','ADDITIONS_v7.9.5.md','IMPROVEMENTS_v7.9.5.md','UPGRADE_GUIDE_v7.9.5.md','KNOWN_ISSUES_v7.9.5.md','FEATURES.md','DOCUMENTATION_INDEX.md']
 assert all((root/x).exists() for x in required)
 assert (root/'help'/'20_GENERATION_LIFECYCLE.md').exists()
