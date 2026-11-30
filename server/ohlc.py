import json,urllib.request,time,math
from indicators import indicators

def fetch_ohlc(asset):
    if asset not in ('bitcoin','ethereum'):raise ValueError('Unsupported asset')
    url='https://api.coingecko.com/api/v3/coins/'+asset+'/ohlc?vs_currency=chf&days=30'
    req=urllib.request.Request(url,headers={'Accept':'application/json'})
    with urllib.request.urlopen(req,timeout=20) as response:
        raw=response.read(512001)
    if len(raw)>512000:raise ValueError('Response too large')
    rows=json.loads(raw)
    if not isinstance(rows,list) or not rows:raise ValueError('Missing OHLC')
    candles=[]
    for row in rows:
        if not isinstance(row,list) or len(row)!=5:raise ValueError('Invalid OHLC row')
        t,o,h,l,c=row
        if not isinstance(t,int) or t<=0 or t>int(time.time()*1000)+60000:raise ValueError('Invalid timestamp')
        candles.append(dict(stamp=t//1000,open=o,high=h,low=l,close=c))
    return dict(asset=asset,currency='CHF',source='CoinGecko',retrieved_at=int(time.time()),candles=candles,indicators=indicators(candles),interval='provider_defined',live=False)
