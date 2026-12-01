import os,json,urllib.request,math
URL='https://api.bls.gov/publicAPI/v2/timeseries/data/'
SERIES={'CUUR0000SA0':'consumer_price_index','LNS14000000':'unemployment_rate'}
def fetch_bls():
    if os.getenv('BLS_REUSE_VERIFIED')!='1':
        return {'status':'reuse_not_verified','execution_allowed':False}
    try:
        req=urllib.request.Request(URL,data=json.dumps({'seriesid':list(SERIES)}).encode(),headers={'Content-Type':'application/json'})
        with urllib.request.urlopen(req,timeout=15) as response:
            raw=response.read(500001)
        if len(raw)>500000:raise ValueError('Size limit')
        data=json.loads(raw)
        if data.get('status')!='REQUEST_SUCCEEDED':raise ValueError('Provider error')
        observations={}
        for series in data.get('Results',{}).get('series',[]):
            name=SERIES.get(series.get('seriesID'))
            if not name:continue
            rows=[]
            for row in series.get('data',[]):
                period=row.get('period','')
                if period not in ['M%02d'%m for m in range(1,13)]:continue
                year=int(row['year']);value=float(row['value'])
                if not math.isfinite(value) or value<0 or not 1900<=year<=2100:continue
                rows.append({'month':str(year)+'-'+period[1:],'value':value})
            observations[name]=sorted(rows,key=lambda x:x['month'],reverse=True)[:24]
        return {'status':'ok' if all(observations.get(n) for n in SERIES.values()) else 'partial','source':'BLS','source_url':URL,'observations':observations,'execution_allowed':False}
    except Exception as exc:
        return {'status':'unavailable','error':type(exc).__name__,'execution_allowed':False}
