from token_adapters import token_count,attachment_diagnostics,preview_health
def test_adapter_contract():
 r=token_count('hello world','OpenAI','test');assert r['tokens']>0 and r['method']=='character-estimate' and r['provider']=='OpenAI'
def test_attachment_diagnostics():
 d=attachment_diagnostics([{'name':'big.txt','included':1,'content':'x'*20}],max_chars=10)[0];assert d['truncated'] and d['omitted_characters']==10 and d['characters_used']==10
def test_preview_health():
 h=preview_health(900,1000,[{'truncated':True}]);assert h['status']=='critical' and h['truncated_attachments']==1
