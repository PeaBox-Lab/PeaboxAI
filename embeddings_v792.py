
from __future__ import annotations
import hashlib,json,math,requests
from storage import connect,now
from knowledge_v77 import chunk

def cosine(a,b):
 if not a or not b:return 0.0
 dot=sum(x*y for x,y in zip(a,b));na=math.sqrt(sum(x*x for x in a));nb=math.sqrt(sum(y*y for y in b))
 return dot/(na*nb) if na and nb else 0.0

def embed(text,provider,model,base_url='',api_key=''):
 if provider=='Ollama':
  r=requests.post(base_url.rstrip('/')+'/api/embed',json={'model':model,'input':text},timeout=120);r.raise_for_status();return r.json()['embeddings'][0]
 if provider=='OpenAI-compatible':
  from openai import OpenAI
  r=OpenAI(api_key=api_key or 'not-required',base_url=base_url).embeddings.create(model=model,input=[text]);return r.data[0].embedding
 raise ValueError('Unsupported embedding provider')
def index_workspace(wid,docs,provider,model,base_url='',api_key=''):
 count=0
 with connect() as c:
  for doc in docs:
   for n,text in enumerate(chunk(doc['content'])):
    h=hashlib.sha256(text.encode()).hexdigest();vec=embed(text,provider,model,base_url,api_key)
    c.execute("INSERT INTO knowledge_embeddings(workspace_id,source_name,chunk_no,content,embedding_json,embedding_provider,embedding_model,content_hash,created_at) VALUES(?,?,?,?,?,?,?,?,?) ON CONFLICT(workspace_id,source_name,chunk_no,embedding_provider,embedding_model) DO UPDATE SET content=excluded.content,embedding_json=excluded.embedding_json,content_hash=excluded.content_hash,created_at=excluded.created_at",(wid,doc['name'],n,text,json.dumps(vec),provider,model,h,now()));count+=1
 return count
def vector_search(wid,query,provider,model,base_url='',api_key='',limit=10):
 q=embed(query,provider,model,base_url,api_key);out=[]
 with connect() as c:rows=c.execute('SELECT * FROM knowledge_embeddings WHERE workspace_id=? AND embedding_provider=? AND embedding_model=?',(wid,provider,model)).fetchall()
 for r in rows:out.append({'source_name':r['source_name'],'chunk_no':r['chunk_no'],'content':r['content'],'vector_score':cosine(q,json.loads(r['embedding_json']))})
 return sorted(out,key=lambda x:x['vector_score'],reverse=True)[:limit]
def hybrid_fuse(lexical,vector,limit=6):
 scores={};items={}
 for rank,x in enumerate(lexical,1):
  key=(x['source_name'],x.get('chunk_no',0));scores[key]=scores.get(key,0)+1/(60+rank);items[key]=dict(x)
 for rank,x in enumerate(vector,1):
  key=(x['source_name'],x.get('chunk_no',0));scores[key]=scores.get(key,0)+1/(60+rank);items[key]=dict(x)
 return [dict(items[k],fusion_score=scores[k],mode='hybrid-vector') for k in sorted(scores,key=scores.get,reverse=True)[:limit]]
