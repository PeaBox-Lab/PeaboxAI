
import json
from jsonschema import validate,ValidationError,SchemaError
def check_response(text,check_type,config_text):
 try:config=json.loads(config_text or '{}')
 except Exception:return False,'Invalid check configuration'
 if check_type=='none':return None,'No automatic check'
 if check_type=='exact':
  expected=str(config.get('value',''));ok=text.strip()==expected;return ok,f'Expected exact value: {expected}'
 if check_type=='contains':
  vals=[str(x).lower() for x in config.get('values',[])];missing=[x for x in vals if x not in text.lower()];return not missing,'Passed' if not missing else 'Missing: '+', '.join(missing)
 if check_type=='json_schema':
  try:data=json.loads(text);validate(data,config);return True,'Valid JSON matching schema'
  except (json.JSONDecodeError,ValidationError,SchemaError) as e:return False,str(e).splitlines()[0]
 return False,'Unknown check type'
