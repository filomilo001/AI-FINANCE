import sqlite3,json
from engine import step
def experiment(path):
    results=[]
    with sqlite3.connect(path) as db:
        for asset in ('bitcoin','ethereum'):
            rows=db.execute("SELECT stamp,state FROM observations WHERE asset=? AND strategy='benchmark' ORDER BY stamp",(asset,)).fetchall()
            points=[(t,json.loads(s)['price']) for t,s in rows]
            if len(points)<48:
                results.append(dict(asset=asset,status='insufficient_data',observations=len(points),required=48))
                continue
            split=len(points)*2//3
            def replay(series,strategy,threshold):
                state={}
                for stamp,price in series:
                    prev=state.get('price',price)
                    old=state
                    state=step(old,price,stamp,strategy)
                    if strategy!='benchmark':
                        change=price/prev-1
                        if strategy=='contrarian':change=-change
                        state['pending']='BUY' if change>threshold else 'SELL' if change< -threshold else 'WAIT'
                        if state['equity']<=800:state['pending']='SELL' if state['qty'] else 'WAIT'
                return dict(equity=state['equity'],fees=state['fees'],drawdown=state['drawdown'],cash=state['cash'])
            candidates=[]
            for strategy in ('momentum','contrarian'):
                for threshold in (.01,.02,.03):
                    train=replay(points[:split],strategy,threshold)
                    candidates.append((train['equity'],strategy,threshold,train))
            eligible=[x for x in candidates if x[3]['drawdown']<=.25 and x[3]['cash']>=750]
            if not eligible:
                results.append(dict(asset=asset,status='no_eligible_candidate',observations=len(points),promotion_allowed=False))
                continue
            _,strategy,threshold,train=max(eligible,key=lambda x:x[0])
            test=replay(points[split:],strategy,threshold)
            baseline=replay(points[split:],'benchmark',.01)
            results.append(dict(asset=asset,status='exploratory',strategy=strategy,threshold=threshold,train=train,test=test,benchmark=baseline,training_count=split,evaluation_count=len(points)-split,promotion_allowed=False,candidate_count=len(candidates),eligible_count=len(eligible),evaluation_passed=test['equity']>baseline['equity'] and test['drawdown']<=.25 and test['cash']>=750,net_advantage_chf=test['equity']-baseline['equity']))
    return results
