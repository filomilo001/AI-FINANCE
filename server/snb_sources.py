import os,json,urllib.request,urllib.error
BASE='https://data.snb.ch/api/cube/snbmonagg/'
def fetch_monetary_aggregates(etag=None):
    if os.getenv('SNB_REUSE_VERIFIED')!='1':
        return {'status':'reuse_not_verified','source':'BNS','url':'https://data.snb.ch/fr','execution_allowed':False}
    headers={'If-None-Match':etag} if etag else {}
    try:
        req=urllib.request.Request(BASE+'data/json/en',headers=headers)
        with urllib.request.urlopen(req,timeout=15) as response:
            raw=response.read(2000001)
            if len(raw)>2000000:raise ValueError('Size limit')
            return {'status':'raw_unvalidated','data':json.loads(raw),'etag':response.headers.get('ETag'),'source':'BNS','execution_allowed':False}
    except urllib.error.HTTPError as exc:
        return {'status':'not_modified' if exc.code==304 else 'unavailable','execution_allowed':False}
    except Exception:
        return {'status':'unavailable','execution_allowed':False}
