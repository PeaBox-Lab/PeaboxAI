
from __future__ import annotations
import json,re
from jsonschema import validate,ValidationError,SchemaError

def extract_json(text):
 text=(text or '').strip()
 if text.startswith('```'):
  text=re.sub(r'^```(?:json)?\s*|\s*```$','',text,flags=re.I|re.S).strip()
 try:return json.loads(text)
 except json.JSONDecodeError:
  starts=[i for i in (text.find('{'),text.find('[')) if i>=0]
  if not starts:raise
  start=min(starts);end=max(text.rfind('}'),text.rfind(']'))
  if end<=start:raise
  return json.loads(text[start:end+1])
def validate_output(text,schema):
 try:data=extract_json(text);validate(data,schema);return True,data,''
 except (json.JSONDecodeError,ValidationError,SchemaError) as e:return False,None,str(e).splitlines()[0]
def schema_instruction(schema):return 'Return only valid JSON matching this JSON Schema. Do not use Markdown fences.\n\n'+json.dumps(schema,indent=2)
def repair_prompt(raw,schema,error):return f'''Repair the following output so it is valid JSON matching the supplied schema. Return JSON only. Do not add commentary.\n\nSCHEMA:\n{json.dumps(schema,indent=2)}\n\nVALIDATION ERROR:\n{error}\n\nINVALID OUTPUT:\n{raw}'''
