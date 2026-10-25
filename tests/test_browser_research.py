
import socket, pytest
from browser_research import clean_text,relevance,build_context,ResearchSource,validate_public_url,UnsafeUrl

def test_clean_rank_context():
 s=ResearchSource('Local AI','https://example.com',clean_text('Local   AI\n\n\nmodels'),'now',relevance('local AI','Local AI models'))
 assert s.score>0 and '[Source 1]' in build_context('local AI',[s]) and 'untrusted evidence' in build_context('x',[s])
def test_blocks_localhost():
 with pytest.raises(UnsafeUrl): validate_public_url('http://localhost:8000')
def test_blocks_file_scheme():
 with pytest.raises(UnsafeUrl): validate_public_url('file:///etc/passwd')
