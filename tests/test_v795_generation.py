
from generation_lifecycle import GenerationSession, GenerationStatus, claim_persistence, is_active

def test_generation_owner_and_stale_rejection():
    s=GenerationSession(7,'Direct Ollama','qwen')
    assert is_active(s,s.request_id,7)
    assert not is_active(s,'stale',7)
    assert not is_active(s,s.request_id,8)

def test_completion_is_idempotent():
    s=GenerationSession(1,'OpenAI','model')
    assert s.append('hello')
    assert claim_persistence(s) is True
    assert claim_persistence(s) is False
    s.complete()
    assert s.status==GenerationStatus.COMPLETED
    assert not s.append('late')

def test_cancel_blocks_late_chunks():
    s=GenerationSession(1,'Anthropic','model')
    s.append('partial');s.cancel()
    assert s.status==GenerationStatus.CANCELLED
    assert not s.append('late')
