import os,json,time,math,urllib.request,urllib.parse,datetime
# Optional provider; no fabricated quotes and no automatic paid subscription.
SYMBOLS={'nestle':'NESN.SWX','novartis':'NOVN.SWX','swiss_etf':'CHSPI.SWX'}
def equity_quotes():
    key=os.getenv('TWELVE_DATA_API_KEY')
    if not key:return {'status':'not_configured','quotes':{},'errors':{}}
    if os.getenv('TWELVE_DATA_DISPLAY_RIGHTS_VERIFIED')!='1':return {'status':'display_not_authorized','quotes':{},'errors':{}}
    from provider_quota import reserve
    quotes={}; errors={}
    for name,symbol in SYMBOLS.items():
        try:
            if not reserve('twelve_data',60):
                errors[name]='quota_or_ledger_unavailable';continue
            params=urllib.parse.urlencode({'symbol':symbol,'apikey':key})
            with urllib.request.urlopen('https://api.twelvedata.com/quote?'+params,timeout=20) as response:
                data=json.load(response)
            if data.get('status')=='error' or data.get('currency')!='CHF':raise ValueError('Unavailable or non-CHF quote')
            price=float(data['close']); stamp=int(data['timestamp'])
            if not math.isfinite(price) or price<=0 or stamp>time.time()+60:raise ValueError('Invalid quote')
            quotes[name]={'symbol':symbol,'chf':price,'last_updated_at':stamp,'age_seconds':max(0,int(time.time()-stamp)),'source':'Twelve Data','execution_enabled':False}
        except Exception as exc:errors[name]=type(exc).__name__
    return {'status':'partial' if errors else 'ok','quotes':quotes,'errors':errors}
