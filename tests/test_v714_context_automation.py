from context_automation import context_strategy,request_preview
def test_memory_threshold_and_recent_history():
 h=[{'content':'x'*1000} for _ in range(12)];s=context_strategy(h,prompt='q',context_window=5000,reserved_output=500,memory_text='summary',threshold=.5,keep_recent=4);assert s['use_memory'] and len(s['selected_history'])<=4 and s['trimmed_messages']>=8
def test_no_memory_below_threshold():
 s=context_strategy([{'content':'short'}],prompt='q',context_window=32000,reserved_output=4000,memory_text='summary',threshold=.7);assert not s['use_memory']
def test_request_preview_is_metadata_only():
 s={'use_memory':True,'selected_history':[1,2],'trimmed_messages':3,'projected':100,'available':1000,'provenance':'character-estimate'};p=request_preview('secret system','summary',['K1'],[{'name':'a.pdf','included':1}],5,s);assert p['history_messages_trimmed']==3 and p['attachments']==['a.pdf'] and 'secret system' not in str(p)
