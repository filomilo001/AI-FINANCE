def coordinate(report):
    portfolios=report.get('portfolios',[])
    research=report.get('research',[])
    alerts=[]
    if report.get('market_error'): alerts.append('Market data unavailable: no new execution')
    for p in research:
        risk=p['risk']
        if not risk['reserve_ok'] or risk['breach']:
            alerts.append(p['asset']+'/'+p['strategy']+': reserve breach')
        elif risk['drawdown']>=.15:
            alerts.append(p['asset']+'/'+p['strategy']+': drawdown warning')
    team=report.get('ai_team',{})
    return {'mode':'simulation','portfolio_count':len(portfolios),'alerts':alerts,
            'ai_status':team.get('status','unknown'),'automatic_strategy_promotion':False,
            'real_execution_allowed':False,'review_required':bool(alerts)}
