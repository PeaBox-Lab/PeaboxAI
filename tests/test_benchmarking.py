
def test_exact_check():
 from checks import check_response
 ok,_=check_response('PEABOX','exact','{\"value\":\"PEABOX\"}')
 assert ok is True
