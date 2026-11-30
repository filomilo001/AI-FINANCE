import json,os,time,urllib.request,urllib.parse,tempfile
ENDPOINTS={'actions':'stocks','etf':'etf','forex':'forex_pairs','crypto':'cryptocurrencies','indices':'indices','matieres':'commodities'}
def catalog(category,refresh=False):
    if category not in ENDPOINTS:raise ValueError('Unknown category')
    path='state/catalog_'+category+'.json'
    old=None
    try:
        with open(path,encoding='utf-8') as f:old=json.load(f)
    except (OSError,ValueError):pass
    if old and not refresh and time.time()-old['retrieved_at']<86400:return old
    key=os.getenv('TWELVE_DATA_API_KEY')
    if not key:return dict(old,status='cached_no_key') if old else {'status':'not_configured','instruments':[]}
    from provider_quota import reserve
    from provider_policy import PROVIDERS
    if not reserve('twelve_data',PROVIDERS['twelve_data']['daily_limit']):
        return dict(old,status='cached_quota_unavailable') if old else {'status':'quota_unavailable','instruments':[]}
    try:
        url='https://api.twelvedata.com/'+ENDPOINTS[category]+'?'+urllib.parse.urlencode({'apikey':key})
        with urllib.request.urlopen(url,timeout=30) as response:
            raw=response.read(32*1024*1024+1)
        if len(raw)>32*1024*1024:raise ValueError('Catalog too large')
        payload=json.loads(raw)
        rows=payload.get('data')
        if not isinstance(rows,list) or not rows:raise ValueError('Catalog unavailable')
        items=[]
        for row in rows:
            if not isinstance(row,dict) or not row.get('symbol'):continue
            items.append({k:str(row.get(k) or '') for k in ('symbol','name','exchange','mic_code','country','currency','type')})
        if not items:raise ValueError('Empty catalog')
        result={'status':'ok','category':category,'source':'Twelve Data','retrieved_at':int(time.time()),'instruments':items,'quotes_included':False}
        os.makedirs('state',exist_ok=True)
        fd,tmp=tempfile.mkstemp(dir='state')
        with os.fdopen(fd,'w',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False)
        os.replace(tmp,path)
        return result
    except Exception as exc:
        return dict(old,status='cached_error',error=type(exc).__name__) if old else {'status':'unavailable','error':type(exc).__name__,'instruments':[]}
if __name__=='__main__':
    import sys
    if len(sys.argv)!=2:raise SystemExit('Usage: python server/catalog.py CATEGORY')
    result=catalog(sys.argv[1])
    print(json.dumps({k:v for k,v in result.items() if k!='instruments'}|{'count':len(result['instruments'])}))
