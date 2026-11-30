from engine import RESERVE,INITIAL
def risk_report(p):
    cash=p['cash']; equity=p['equity']; exposure=p['qty']*p['price']
    scenarios={str(drop):cash+exposure*(1-drop) for drop in (.1,.25,.5,1)}
    return {'reserve_ok':cash>=RESERVE,'loss_chf':max(0,INITIAL-equity),'stress_equity':scenarios,'drawdown':p['drawdown'],'breach':equity<RESERVE}
def review(portfolios):
    result=[]
    for p in portfolios:
        risk=risk_report(p)
        result.append({'asset':p['asset'],'strategy':p['strategy'],'net_pnl':p['equity']-INITIAL,'fees':p['fees'],'risk':risk,'research_note':'Review fee drag and compare with benchmark; no automatic parameter promotion.'})
    return result
