
from hardening_v791 import privacy_decision,scan_sensitive,redact_preview
PRESETS={'OpenAI':{'kind':'openai_compatible'},'Direct Ollama':{'kind':'direct_ollama'},'SSH Ollama':{'kind':'ssh_ollama'}}

def test_local_only_blocks_cloud():
 assert privacy_decision('local-only','OpenAI',PRESETS)[0] is False
 assert privacy_decision('local-only','Direct Ollama',PRESETS)[0] is True
 assert privacy_decision('local-only','SSH Ollama',PRESETS)[0] is True

def test_secret_scan_and_redaction():
 text='Bearer abcdefghijklmnopqrstuvwxyz'
 assert 'bearer' in scan_sensitive(text)
 assert '[REDACTED:bearer]' in redact_preview(text)
