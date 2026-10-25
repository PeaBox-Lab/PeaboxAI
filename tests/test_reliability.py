
def test_chunking():
 from knowledge_v77 import chunk
 parts=chunk('a'*8000,3500,500)
 assert len(parts)>=3
 assert parts[0][-500:]==parts[1][:500]
