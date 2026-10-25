
# PeaBox v7.9.1 Release Checklist

## Required before publishing
- [x] Migration 004 included.
- [x] Python compilation passes.
- [x] Automated tests pass.
- [x] Local-only policy blocks cloud providers.
- [x] Sensitive-workspace warnings are logged.
- [x] Attachment include/exclude, preview, remove and promote-to-Knowledge are present.
- [x] Context preflight is shown before a provider request.
- [x] Conversation Memory preserves original messages.
- [x] Knowledge citation validation appears after answers.
- [x] Branch and edit-last-prompt actions are present.
- [x] In-app searchable Help Centre is present.
- [x] Ruff, Bandit and pip-audit are in CI.
- [x] Full release documentation and cumulative history are packaged.

## Manual release-candidate checks
- [ ] Test local-only Workspace against Direct Ollama and one cloud provider.
- [ ] Test Stop Generation with Direct Ollama, Anthropic and one OpenAI-compatible endpoint.
- [ ] Create, download, validate and restore a backup on Windows.
- [ ] Exercise an attachment through preview, include/exclude and Knowledge promotion.
- [ ] Generate Conversation Memory for a long conversation.
- [ ] Verify Help Centre search.
- [ ] Run GitHub Actions on Windows and Ubuntu.
