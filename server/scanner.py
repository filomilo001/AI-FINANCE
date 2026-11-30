import math,time
def scan(report):
    results=[]
    for h in report.get('history',[]):
        if h.get('strategy')!='benchmark':continue
        asset=h['asset']
        p=next((p for p in report.get('portfolios',[]) if p['asset']==asset and p['strategy']=='benchmark'),None)
        if p is None:continue
        stamp=p.get('stamp')
        fresh=isinstance(stamp,(int,float)) and 0<=time.time()-stamp<=900 and not report.get('market_error')
        results.append({'asset':asset,'price_chf':p.get('price'),'stamp':stamp,'observations':len(h.get('points',[])),'status':'observation_only' if fresh else 'stale_or_unverified','liquidity_verified':False})
    for name,q in report.get('equity_market',{}).get('quotes',{}).items():
        results.append({'asset':name,'symbol':q.get('symbol'),'price_chf':q.get('chf'),'stamp':q.get('last_updated_at'),'status':'observation_only','liquidity_verified':False})
    watch=[]
    for a in results:
        h=(report.get('ohlc') or {}).get(a['asset']) or {}
        candles=h.get('candles') or []
        indicators=h.get('indicators') or []
        if a['status']!='observation_only' or h.get('status')!='ok' or not candles or not indicators:continue
        last=indicators[-1]
        if not 0<=time.time()-h.get('retrieved_at',0)<=21600:continue
        if last.get('stamp')!=candles[-1].get('stamp'):continue
        rsi=last.get('rsi')
        if not isinstance(rsi,(int,float)) or not math.isfinite(rsi) or not 0<=rsi<=100:continue
        if rsi<=30 or rsi>=70:
            watch.append({'asset':a['asset'],'reason':'RSI extreme','rsi':rsi,'stamp':last['stamp'],'classification':'review_only','trade_authorized':False})
    return {'watch_alerts':watch,'coverage':'configured_assets_only','assets':results,'market_error':report.get('market_error'),'execution_allowed':False,'radar':{'minimum_observations':48,'eligible_for_review':[a['asset'] for a in results if a.get('observations',0)>=48 and a['status']=='observation_only'],'trade_candidates':[],'reason':'Liquidity and market price history must be verified before ranking opportunities'}}
