from knowledge_workflows import similarity,duplicate_clusters,stale_ids,metadata
from knowledge_intelligence import fingerprint
def test_duplicate_groups_exact_and_near():
 docs=[{'id':1,'name':'a','content':'alpha beta gamma delta'},{'id':2,'name':'b','content':'alpha beta gamma delta'},{'id':3,'name':'c','content':'unrelated'}];g=duplicate_clusters(docs,.90);assert len(g)==1 and g[0][1]['duplicate_type']=='exact'
def test_similarity():
 assert similarity('Hello   World','hello world')==1.0;assert similarity('abc','xyz')<.5
def test_stale_ids():
 docs=[{'id':1,'content':'a'},{'id':2,'content':'b'}];cats={1:{'content_hash':fingerprint('a')}};assert stale_ids(docs,cats)==[2]
def test_metadata():
 m=metadata({'id':7,'name':'x','content':'hello'});assert m['characters']==5 and len(m['fingerprint'])==64 and m['status']=='new'
