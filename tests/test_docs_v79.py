
from pathlib import Path
def test_v79_docs():
 root=Path(__file__).parents[1]
 files=['FEATURES.md','USER_GUIDE.md','RELEASE_NOTES_v7.9.md','ADDITIONS_v7.9.md','IMPROVEMENTS_v7.9.md','UPGRADE_GUIDE_v7.9.md','KNOWN_ISSUES_v7.9.md','CHANGELOG.md','ROADMAP.md','VERSION_HISTORY.md','DOCUMENTATION_INDEX.md']
 assert all((root/f).exists() for f in files)
 assert len(list((root/'help').glob('*.md')))>=11
