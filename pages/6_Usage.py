
from navigation import render_sidebar
import pandas as pd,streamlit as st
from storage import *
st.set_page_config(page_title='Usage & Performance | PeaBox',page_icon='📊',layout='wide');init_db();init_v75();st.title('Usage & Performance v7.5');data=request_metrics_v75(1000)
render_sidebar('Usage & Performance')
if not data:st.info('Metrics appear after Chat requests are made with v7.5.');st.stop()
df=pd.DataFrame(data);c1,c2,c3,c4=st.columns(4);c1.metric('Requests',len(df));c2.metric('Completed',int((df.status=='completed').sum()));c3.metric('Stopped',int((df.status=='stopped').sum()));ttft=pd.to_numeric(df.time_to_first_token,errors='coerce');c4.metric('Average TTFT',f"{ttft.mean():.2f}s" if ttft.notna().any() else 'n/a')
st.subheader('Provider / model performance');summary=df.groupby(['provider','model'],dropna=False).agg(requests=('id','count'),avg_seconds=('total_seconds','mean'),avg_ttft=('time_to_first_token','mean'),avg_tps=('tokens_per_second','mean'),output_tokens=('output_tokens','sum')).reset_index();st.dataframe(summary,use_container_width=True,hide_index=True)
st.subheader('Token provenance');prov=df.groupby(['token_source','estimated'],dropna=False).size().reset_index(name='requests');st.dataframe(prov,use_container_width=True,hide_index=True)
st.subheader('Recent requests');cols=['created_at','status','provider','model','input_tokens','output_tokens','total_tokens','token_source','estimated','time_to_first_token','total_seconds','tokens_per_second','finish_reason'];st.dataframe(df[cols],use_container_width=True,hide_index=True)
st.caption('Provider token counts are kept separate from character-based estimates. Cost remains blank unless a trusted provider or gateway supplies it.')
