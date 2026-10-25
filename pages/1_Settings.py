
from navigation import render_sidebar
import keyring,streamlit as st
from providers import PROVIDER_PRESETS,discover_models
from storage import *
st.set_page_config(page_title='Settings | PeaBox',page_icon='⚙️',layout='wide');init_db();st.title('Settings & API Vault');cfg=load_config();providers=cfg.setdefault('providers',{});p=st.selectbox('Provider',list(PROVIDER_PRESETS));pc=providers.setdefault(p,{});preset=PROVIDER_PRESETS[p]
render_sidebar('Settings & API Vault')
if p=='SSH Ollama':
 pc['host']=st.text_input('Host',pc.get('host',''));pc['user']=st.text_input('User',pc.get('user','opc'));pc['port']=st.number_input('Port',1,65535,int(pc.get('port',22)));pc['key_path']=st.text_input('Private key',pc.get('key_path',''))
else:
 pc['base_url']=st.text_input('Base URL',pc.get('base_url',preset.get('base_url','')));key=st.text_input('API key',type='password')
pc['default_model']=st.text_input('Default model',pc.get('default_model',''));pc['enabled']=st.toggle('Enabled',pc.get('enabled',True))
if st.button('Save',type='primary'):
 save_config(cfg)
 if p!='SSH Ollama' and key:keyring.set_password('PeaBoxStreamlitLLM',p,key)
 st.success('Saved securely.')
if st.button('Test and discover'):
 try:st.code('\n'.join(x.id for x in discover_models(p,pc,keyring.get_password('PeaBoxStreamlitLLM',p) or '')))
 except Exception as e:st.error(str(e))
st.divider();rk=st.text_input('Tavily research API key',type='password')
if st.button('Save research key') and rk:keyring.set_password('PeaBoxStreamlitLLM','Tavily',rk);st.success('Research key saved.')
st.divider();st.subheader('Alternative Research Providers')
brave=st.text_input('Brave Search API key',type='password',placeholder='Leave blank to retain saved key')
searxng=st.text_input('SearXNG base URL',value=cfg.setdefault('research',{}).get('searxng_url',''),placeholder='Your SearXNG instance URL')
if st.button('Save alternative research providers'):
 if brave:keyring.set_password('PeaBoxStreamlitLLM','Brave',brave)
 cfg['research']['searxng_url']=searxng.strip();save_config(cfg);st.success('Research provider settings saved.')
