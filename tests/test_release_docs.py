
from pathlib import Path

def test_release_documentation_present():
 root=Path(__file__).parents[1]
 required=['RELEASE_NOTES_v7.8.md','VERSION_HISTORY.md','ROADMAP.md','ROADMAP_v7.9.md','DOCUMENTATION_INDEX.md','ADDITIONS_v7.8.md','IMPROVEMENTS_v7.8.md','UPGRADE_GUIDE_v7.8.md','KNOWN_ISSUES_v7.8.md','CHANGELOG.md']
 assert all((root/name).exists() for name in required)

def test_cumulative_changelog_mentions_all_major_releases():
 text=(Path(__file__).parents[1]/'CHANGELOG.md').read_text(encoding='utf-8')
 for version in ['v1','v2','v3','v4','v5','v6','v7.0','v7.1','v7.2','v7.3','v7.4','v7.5','v7.6','v7.7','v7.8']:
  assert version in text
