import json,sys,urllib.request,urllib.error
base=sys.argv[1].rstrip('/')
def get(path,method='GET'):
    req=urllib.request.Request(base+path, method=method, data=b'{}' if method=='POST' else None)
    try:
        with urllib.request.urlopen(req,timeout=10) as resp: return resp.status,resp.read()
    except urllib.error.HTTPError as e: return e.code,e.read()
status,body=get('/')
assert status==200 and b'Sample-data replay' in body, 'read-only demo landing page missing'
for path in ['/api/upload','/API/upload','/api/training/train-model','/api/simulation/run','/api/dateranges/validate','/./api/upload','/api%2fupload']:
    for method in ['GET','POST']:
        status,_=get(path,method)
        assert status in (403,404,405), (path,method,status)
status,body=get('/demo-results.json')
assert status==200
results=json.loads(body)
assert len(results['rows'])==60 and results['stats']['total']==60
assert results['stats']['pass']+results['stats']['fail']==60
assert all(row['prediction'] in ('Pass','Fail') for row in results['rows'])
assert all(0<=results['metrics'][k]<=1 for k in ['accuracy','precision','recall','f1Score'])
assert get('/demo-results.json','POST')[0] in (403,405)
print('PASS: public sample, 60 real model results, protected API routes and methods')
