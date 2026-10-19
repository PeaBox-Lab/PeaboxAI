import pandas as pd,streamlit as st
from storage import *
st.set_page_config(page_title='Usage | PeaBox',page_icon='📊',layout='wide');init_db();init_productivity();init_productivity_plus();st.title('Usage & Performance');data=usage_detailed()
if data:
 df=pd.DataFrame(data);a,b,c,d=st.columns(4);a.metric('Requests',int(df.requests.sum()));b.metric('Estimated tokens',f"{int(df.tokens.sum()):,}");c.metric('Average latency',f"{df.latency.mean():.2f}s");d.metric('Tracked cost',f"${df.cost.sum():.4f}");st.dataframe(df,use_container_width=True,hide_index=True);st.bar_chart(df.set_index('model').requests)
else:st.info('Usage appears after prompts are run in v5.')
st.caption('Token figures are provider-neutral estimates. Cost stays $0 unless an exact provider/gateway cost is recorded; PeaBox does not fabricate pricing.')
