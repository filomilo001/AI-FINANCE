import json, math, time, urllib.request
INITIAL=1000
RESERVE=750
FEE=.005
def quotes():
    url='https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum&vs_currencies=chf&include_last_updated_at=true'
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'AI-Finance-Paper/1.0'}),timeout=20) as r:
        data=json.load(r)
    for asset in ('bitcoin','ethereum'):
        p=data[asset]
        if not math.isfinite(p['chf']) or p['chf']<=0 or not -60<=time.time()-p['last_updated_at']<=900:
            raise ValueError('Invalid or stale quote')
    return data
def step(old,price,stamp,strategy):
    if not math.isfinite(price) or price<=0: raise ValueError('Invalid price')
    if stamp<=old.get('stamp',0): return old
    cash=old.get('cash',INITIAL); qty=old.get('qty',0); fees=old.get('fees',0)
    action='WAIT'; pending=old.get('pending','WAIT')
    if cash<RESERVE or qty<0 or not all(math.isfinite(v) for v in (cash,qty,fees)): raise ValueError('Invalid portfolio state')
    if pending=='BUY' and not qty and cash>max(RESERVE+1,800):
        spend=min(100,cash-RESERVE); fee=spend*FEE
        cash-=spend; qty=(spend-fee)/price; fees+=fee; action='BUY'
    elif pending=='SELL' and qty:
        gross=qty*price; fee=gross*FEE; cash+=gross-fee; fees+=fee; qty=0; action='SELL'
    if cash<RESERVE or qty<0: raise ValueError('Risk invariant violated')
    equity=cash+qty*price; peak=max(equity,old.get('peak',INITIAL))
    prev=old.get('price',price); change=price/prev-1
    signal='WAIT'
    if strategy=='momentum': signal='BUY' if change>.01 else 'SELL' if change<-.01 else 'WAIT'
    if strategy=='contrarian': signal='BUY' if change<-.01 else 'SELL' if change>.01 else 'WAIT'
    if strategy=='benchmark' and not old: signal='BUY'
    if equity<=800: signal='SELL' if qty else 'WAIT'
    return dict(cash=cash,qty=qty,fees=fees,equity=equity,peak=peak,drawdown=1-equity/peak,price=price,stamp=stamp,action=action,pending=signal)
