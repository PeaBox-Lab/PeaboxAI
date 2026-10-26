from knowledge_workflows import blocked_candidate_pairs,duplicate_clusters_blocked,paginate,duplicate_resolution_plan
def test_blocking_reduces_pairs():
 docs=[{'id':i,'content':f'unique{i} alpha beta' if i<2 else f'other{i} zz'} for i in range(10)];p=blocked_candidate_pairs(docs);assert len(p)<45 and (0,1) in p
def test_blocked_duplicates():
 d=[{'id':1,'name':'a','content':'alpha beta gamma'},{'id':2,'name':'b','content':'alpha beta gamma'},{'id':3,'name':'c','content':'elsewhere'}];g=duplicate_clusters_blocked(d,.9);assert len(g)==1 and len(g[0])==2
def test_paginate():
 x,meta=paginate(list(range(120)),2,50);assert len(x)==50 and x[0]==50 and meta['pages']==3
def test_resolution_plan():
 p=duplicate_resolution_plan([{'id':1},{'id':2},{'id':3}],2);assert p['canonical_id']==2 and p['duplicate_ids']==[1,3]
