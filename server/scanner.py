import math
def scan(report):
    results=[]
    for h in report.get('history',[]):
        if h.get('strategy')!='benchmark':continue
        asset=h['asset']
        p=next((p for p in report.get('portfolios',[]) if p['asset']==asset and p['strategy']=='benchmark'),None)
        if p is None:continue
        results.append({'asset':asset,'price_chf':p['price'],'stamp':p['stamp'],'observations':len(h.get('points',[])),'status':'observation_only','liquidity_verified':False})
    for name,q in report.get('equity_market',{}).get('quotes',{}).items():
        results.append({'asset':name,'symbol':q['symbol'],'price_chf':q['chf'],'stamp':q['last_updated_at'],'status':'observation_only','liquidity_verified':False})
    return {'coverage':'configured_assets_only','assets':results,'market_error':report.get('market_error'),'execution_allowed':False}
