
from navigation import render_sidebar
import ast,io,json,sqlite3,zipfile,streamlit as st
from storage import *
st.set_page_config(page_title='Advanced | PeaBox',page_icon='🧰',layout='wide');init_db();init_v7();st.title('P1/P2/P3 Advanced Center');a,b,c,d=st.tabs(['Presets & Favorites','Safe Tools','Usage & Benchmarks','Backup'])
render_sidebar('Advanced Tools')
with a:
 n=st.text_input('Preset name');sys=st.text_area('System prompt');temp=st.slider('Temperature',0.0,2.0,.6);reason=st.selectbox('Reasoning',['Default','Low','Medium','High'])
 if st.button('Save preset') and n:run("INSERT INTO presets(name,system_prompt,temperature,top_p,reasoning,max_tokens) VALUES(?,?,?,?,?,?) ON CONFLICT(name) DO UPDATE SET system_prompt=excluded.system_prompt,temperature=excluded.temperature,reasoning=excluded.reasoning",(n,sys,temp,.95,reason,4096));st.rerun()
 st.dataframe(rows('SELECT * FROM presets'))
with b:
 tool=st.selectbox('Tool',['Calculator','JSON formatter','Text statistics']);text=st.text_area('Input')
 if st.button('Run'):
  try:
   if tool=='Calculator':
    tree=ast.parse(text,mode='eval');allowed=(ast.Expression,ast.Constant,ast.BinOp,ast.UnaryOp,ast.Add,ast.Sub,ast.Mult,ast.Div,ast.Pow,ast.Mod,ast.USub,ast.UAdd)
    if not all(isinstance(x,allowed) for x in ast.walk(tree)):raise ValueError('Unsafe expression')
    out=str(eval(compile(tree,'','eval'),{'__builtins__':{}},{}))
   elif tool=='JSON formatter':out=json.dumps(json.loads(text),indent=2)
   else:out=json.dumps({'characters':len(text),'words':len(text.split()),'lines':len(text.splitlines())},indent=2)
   st.code(out)
  except Exception as e:st.error(str(e))
with c:
 st.dataframe(rows('SELECT provider,model,count(*) requests,sum(tokens) tokens,round(avg(latency),2) latency,round(sum(cost),4) cost FROM usage_v7 GROUP BY provider,model'),use_container_width=True);st.caption('Cost is recorded only when exact provider data exists. PeaBox does not fabricate prices.')
 st.subheader('Model Lab history');st.dataframe(rows('SELECT name,provider,model,latency,score,created_at FROM benchmarks ORDER BY id DESC'),use_container_width=True)
with d:
 def backup():
  x=io.BytesIO()
  with zipfile.ZipFile(x,'w',zipfile.ZIP_DEFLATED) as z:
   if DB_PATH.exists():z.write(DB_PATH,'workbench.db')
   if CONFIG_PATH.exists():z.write(CONFIG_PATH,'config.json')
  return x.getvalue()
 st.download_button('Create portable backup',backup(),file_name='peabox-v7-backup.zip',type='primary');st.caption('Credentials are excluded because they remain in Windows Credential Manager.')
