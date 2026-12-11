
from navigation import render_sidebar
import io,os,platform,sqlite3,sys,tempfile,time,zipfile,streamlit as st
from providers import PROVIDER_PRESETS,discover_models
from reliability import *
from storage import *
from knowledge_v77 import init_fts,rebuild_workspace
st.set_page_config(page_title='Reliability | PeaBox',page_icon='🩺',layout='wide');init_db();migrate();st.title('Reliability & Recovery v7.7');t1,t2,t3,t4=st.tabs(['Diagnostics','Backup & Restore','Provider Health','Knowledge Index'])
render_sidebar('Reliability & Recovery')
with t1:
 a,b,c,d=st.columns(4);a.metric('PeaBox',VERSION);b.metric('Python',platform.python_version());c.metric('Schema',schema_version());d.metric('Database',f"{DB_PATH.stat().st_size/1024/1024:.2f} MB" if DB_PATH.exists() else '0 MB')
 if st.button('Run health check',type='primary'):
  checks={'Database integrity':db_integrity(),'Credential backend':'Available','FTS5':'Available' if init_fts() else 'Unavailable'};st.json(checks)
 st.code(str(LOG_DIR/'peabox.log'));st.caption('Logs are rotated and intended for operational metadata. PeaBox does not intentionally log prompts, document content, or API keys.')
with t2:
 if st.button('Create verified backup'):
  path=APP_DIR/'peabox-v77-backup.zip';manifest=create_backup(path);st.session_state.backup=(path.read_bytes(),manifest)
 if st.session_state.get('backup'):
  raw,manifest=st.session_state.backup;st.json(manifest);st.download_button('Download backup',raw,file_name='peabox-v7.7-backup.zip')
 up=st.file_uploader('Restore backup',type=['zip'])
 if up:
  try:manifest=validate_backup(up.getvalue());st.success('Backup validated');st.json(manifest)
  except Exception as e:st.error(str(e));manifest=None
  if manifest and st.button('Restore verified backup',type='primary'):
   pre=restore_backup(up.getvalue());st.success(f'Restored. Automatic pre-restore backup: {pre}. Restart PeaBox.')
with t3:
 config=load_config();enabled=[p for p in PROVIDER_PRESETS if config.get('providers',{}).get(p,{}).get('enabled',True)];st.write('Recorded provider health history (v7.16.0). Run checks from Routing → Provider Health, or generate them by chatting. Credentials are never shown.')
 from provider_intelligence import health_summaries
 for p,summary in health_summaries(enabled).items():
  rate=summary['success_rate'];lat=summary['avg_latency_ms']
  st.write(f"{'✓' if summary['last_status']=='healthy' else '✗'} {p}: last={summary['last_status']} · success={('%.0f%%'%(rate*100)) if rate is not None else 'no data'} · checks={summary['checks']} · avg latency={('%.0f ms'%lat) if lat is not None else '—'} · last checked={summary['last_checked_at'] or '—'}")
with t4:
 ws=rows('SELECT * FROM workspaces ORDER BY name');wid=st.selectbox('Workspace',[w['id'] for w in ws],format_func=lambda x:next(w['name'] for w in ws if w['id']==x))
 if st.button('Build / rebuild FTS5 index',type='primary'):
  if rebuild_workspace(wid):st.success('FTS5 knowledge index rebuilt.')
  else:st.error('FTS5 is unavailable in this Python/SQLite build.')
