
from embeddings_v792 import cosine,hybrid_fuse
from structured_v792 import validate_output,extract_json
from artifacts_v792 import unified_diff

def test_cosine_and_fusion():
 assert round(cosine([1,0],[1,0]),4)==1.0
 out=hybrid_fuse([{'source_name':'a','chunk_no':1,'content':'x'}],[{'source_name':'a','chunk_no':1,'content':'x','vector_score':.9}],1)
 assert out[0]['source_name']=='a'
def test_structured_validation():
 schema={'type':'object','properties':{'x':{'type':'integer'}},'required':['x']}
 assert validate_output('```json\n{"x":1}\n```',schema)[0] is True
 assert validate_output('{"x":"no"}',schema)[0] is False
def test_unified_diff():
 assert '+b' in unified_diff('a','a\nb')
