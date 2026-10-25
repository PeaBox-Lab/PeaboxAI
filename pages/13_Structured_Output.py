
from navigation import render_sidebar
import json,keyring,streamlit as st
from providers import chat,PROVIDER_PRESETS
from structured_v792 import *
from reliability import migrate
from storage import *
st.set_page_config(page_title='Structured Output | PeaBox',page_icon='🧩',layout='wide');init_db();migrate();st.title('Structured Output v7.9.2');config=load_config();enabled=[p for p in PROVIDER_PRESETS if config.get('providers',{}).get(p,{}).get('enabled',True)];contracts=rows('SELECT * FROM structured_output_contracts ORDER BY name');t1,t2=st.tabs(['Generate','Contracts'])
render_sidebar('Structured Output')
with t1:
 p=st.selectbox('Provider',enabled);pcfg=dict(config.get('providers',{}).get(p,{}));model=st.text_input('Model',pcfg.get('default_model',''));cid=st.selectbox('Contract',[0]+[x['id'] for x in contracts],format_func=lambda x:'Paste schema below' if x==0 else next(c['name'] for c in contracts if c['id']==x));current=next((x for x in contracts if x['id']==cid),None);schema_text=st.text_area('JSON Schema',current['schema_json'] if current else '{\n  "type": "object",\n  "properties": {},\n  "required": []\n}',height=260);prompt=st.text_area('Task',height=140);repairs=st.slider('Repair attempts',0,2,int(current['repair_attempts']) if current else 1)
 if st.button('Generate structured output',type='primary',disabled=not model or not prompt):
  try:
   schema=json.loads(schema_text);settings=dict(pcfg);settings.update(use_defaults=True,reasoning='Default');raw,_=chat(p,model,[{'role':'system','content':schema_instruction(schema)},{'role':'user','content':prompt}],[],settings,keyring.get_password('PeaBoxStreamlitLLM',p) or '');valid,data,error=validate_output(raw,schema);count=0;final=raw
   while not valid and count<repairs:
    count+=1;final,_=chat(p,model,[{'role':'user','content':repair_prompt(final,schema,error)}],[],settings,keyring.get_password('PeaBoxStreamlitLLM',p) or '');valid,data,error=validate_output(final,schema)
   run('INSERT INTO structured_output_runs(conversation_id,contract_id,provider,model,raw_output,final_output,valid,repair_count,validation_error,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)',(None,cid or None,p,model,raw,final,int(valid),count,error,now()));st.success(f'Valid JSON: {valid} · repairs: {count}') if valid else st.error(error);st.code(json.dumps(data,indent=2) if valid else final,language='json');st.download_button('Download JSON',json.dumps(data,indent=2) if valid else final,file_name='structured-output.json')
  except Exception as e:st.error(str(e))
with t2:
 name=st.text_input('Contract name');desc=st.text_input('Description');schema=st.text_area('Contract schema',height=240,key='contract-schema');attempts=st.slider('Default repairs',0,2,1)
 if st.button('Save contract',disabled=not name or not schema):
  try:json.loads(schema);run('INSERT INTO structured_output_contracts(name,description,schema_json,repair_attempts,created_at) VALUES(?,?,?,?,?) ON CONFLICT(name) DO UPDATE SET description=excluded.description,schema_json=excluded.schema_json,repair_attempts=excluded.repair_attempts',(name,desc,schema,attempts,now()));st.rerun()
  except Exception as e:st.error(str(e))
