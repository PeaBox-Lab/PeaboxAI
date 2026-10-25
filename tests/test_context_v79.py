
from context_v79 import ContextPart,budget,knowledge_pack,citation_issues,trim_history

def test_budget_status():
 b=budget([ContextPart('x','a'*3600)],1000,100)
 assert b['status']=='critical'
def test_knowledge_citations():
 pack,m=knowledge_pack([{'source_name':'a.md','chunk_no':1,'content':'hello'}])
 assert '[K1]' in pack and citation_issues('use [K1] [K9]',m)[1]==['K9']
def test_trim_keeps_recent():
 msgs=[{'content':'x'*1000} for _ in range(10)]
 assert len(trim_history(msgs,1000,keep_recent=3))>=3
