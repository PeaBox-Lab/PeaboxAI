from research_intelligence import plan_queries,semantic_rerank,evidence_gaps,claim_evidence_map
def test_plan_and_rerank():
 assert plan_queries('Compare Ollama and OpenAI')
 r=semantic_rerank('local model',[{'title':'Local model','content':'local model runtime'},{'title':'Other','content':'x'}]);assert r[0]['title']=='Local model'
def test_gaps_and_claims():
 assert 'privacy' in evidence_gaps('research privacy controls',[{'content':'research controls'}])
 m=claim_evidence_map('Claim one [1]. Claim two.',[{'title':'x'}]);assert m[0]['supported'] and not m[1]['supported']
