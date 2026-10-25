
from navigation import render_sidebar
import io,json,keyring,statistics,streamlit as st
import pandas as pd
from providers import PROVIDER_PRESETS
from benchmarking import run_trial,check_response
from storage import *
st.set_page_config(page_title='Model Lab | PeaBox',page_icon='🧪',layout='wide');init_db();init_v76();st.title('Model Lab v7.6');st.caption('Repeatable multi-model benchmarks with measurable checks, latency, TTFT, throughput and exportable results.')
render_sidebar('Model Lab')
config=load_config();enabled=[p for p in PROVIDER_PRESETS if config.get('providers',{}).get(p,{}).get('enabled',True)];suites=benchmark_suites_v76();tab_run,tab_suite,tab_history=st.tabs(['Run benchmark','Suites','History & scoring'])
with tab_run:
 sid=st.selectbox('Benchmark suite',[x['id'] for x in suites],format_func=lambda x:next(s['name'] for s in suites if s['id']==x));cases=benchmark_cases_v76(sid);st.write(f'{len(cases)} test case(s)');repeats=st.slider('Repeated trials per case/model',1,5,2);models=[];count=st.slider('Models to compare',1,4,2)
 for i,col in enumerate(st.columns(count)):
  with col:
   p=st.selectbox(f'Provider {i+1}',enabled,key=f'bp{i}');m=st.text_input(f'Model {i+1}',config.get('providers',{}).get(p,{}).get('default_model',''),key=f'bm{i}');models.append((p,m))
 run_name=st.text_input('Run name','PeaBox benchmark')
 if st.button('Run benchmark',type='primary',disabled=any(not m for _,m in models)):
  rid=create_benchmark_run_v76(run_name,sid,repeats);progress=st.progress(0);total=len(cases)*len(models)*repeats;done=0
  for case in cases:
   for provider,model in models:
    pcfg=dict(config.get('providers',{}).get(provider,{}));pcfg.update(use_defaults=True,reasoning='Default')
    for repeat in range(1,repeats+1):
     try:
      trial=run_trial(provider,model,case['prompt'],pcfg,keyring.get_password('PeaBoxStreamlitLLM',provider) or '');passed,detail=check_response(trial['response'],case['check_type'],case['check_config']);add_benchmark_result_v76(run_id=rid,case_id=case['id'],provider=provider,model=model,repeat_no=repeat,status='completed',response=trial['response'],latency=trial['latency'],time_to_first_token=trial['ttft'],output_tokens=trial['output_tokens'],tokens_per_second=trial['tps'],check_passed=None if passed is None else int(passed),check_detail=detail,human_score=0,error_message='',created_at=now())
     except Exception as e:add_benchmark_result_v76(run_id=rid,case_id=case['id'],provider=provider,model=model,repeat_no=repeat,status='failed',response='',check_passed=0,check_detail='Request failed',human_score=0,error_message=str(e),created_at=now())
     done+=1;progress.progress(done/total)
  finish_benchmark_run_v76(rid);st.session_state.benchmark_run=rid;st.success('Benchmark complete.')
 rid=st.session_state.get('benchmark_run')
 if rid:
  data=benchmark_results_v76(rid);df=pd.DataFrame(data)
  if not df.empty:
   st.subheader('Results');st.dataframe(df[['case_name','provider','model','repeat_no','status','latency','time_to_first_token','output_tokens','tokens_per_second','check_passed','check_detail']],use_container_width=True,hide_index=True)
   good=df[df.status=='completed'];summary=good.groupby(['provider','model']).agg(trials=('id','count'),median_latency=('latency','median'),median_ttft=('time_to_first_token','median'),median_tps=('tokens_per_second','median'),automatic_pass_rate=('check_passed','mean')).reset_index();summary['automatic_pass_rate']=summary['automatic_pass_rate']*100;st.subheader('Model summary');st.dataframe(summary,use_container_width=True,hide_index=True)
   st.download_button('Export CSV',df.to_csv(index=False),file_name=f'peabox-benchmark-{rid}.csv',mime='text/csv');st.download_button('Export JSON',df.to_json(orient='records',indent=2),file_name=f'peabox-benchmark-{rid}.json',mime='application/json')
with tab_suite:
 st.subheader('Create benchmark suite');name=st.text_input('Suite name');description=st.text_area('Description');st.caption('Import cases as JSON: [{"name":"...","prompt":"...","check_type":"exact|contains|json_schema|none","check_config":{...}}]');raw=st.text_area('Cases JSON',height=220)
 if st.button('Save suite',disabled=not name or not raw):
  try:cases=json.loads(raw);save_benchmark_suite_v76(name,description,cases);st.success('Suite saved.');st.rerun()
  except Exception as e:st.error(str(e))
 with st.expander('Built-in suite details'):
  for case in cases if isinstance(cases,list) else []:st.write(case)
with tab_history:
 runs=benchmark_runs_v76();
 if not runs:st.info('No benchmark runs yet.')
 else:
  historic=st.selectbox('Run',[r['id'] for r in runs],format_func=lambda x:next(f"{r['name']} · {r['suite_name']} · {r['started_at']}" for r in runs if r['id']==x));data=benchmark_results_v76(historic);df=pd.DataFrame(data);st.dataframe(df[['case_name','provider','model','repeat_no','status','latency','time_to_first_token','tokens_per_second','check_passed','human_score']],use_container_width=True,hide_index=True)
  st.caption('Automatic checks measure explicit criteria only. They are not a general model-quality score. Human score remains separate.')
