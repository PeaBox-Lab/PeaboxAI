
from knowledge_intelligence import fingerprint,document_status,search_documents,workspace_stats
def test_fingerprint_and_status():
 h=fingerprint('abc');assert document_status('abc',h)[0]=='indexed';assert document_status('abcd',h)[0]=='stale'
def test_search_and_stats():
 docs=[{'name':'A','content':'alpha beta'},{'name':'B','content':'alpha beta'},{'name':'C','content':'gamma'}]
 assert search_documents('gamma',docs)[0]['name']=='C';s=workspace_stats(docs);assert s['documents']==3 and s['duplicates']==1
