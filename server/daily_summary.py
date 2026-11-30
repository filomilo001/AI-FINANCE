def summarize(report):
    portfolios=report.get('portfolios',[])
    initial=1000*len(portfolios)
    equity=sum(p['equity'] for p in portfolios)
    team=report.get('ai_team',{})
    return {'date_utc':report['updated_at'][:10],'as_of':report['updated_at'],'mode':'simulation','initial_chf':initial,'equity_chf':equity,'net_result_chf':equity-initial,'return_pct':100*(equity-initial)/initial if initial else None,'fees_chf':sum(p['fees'] for p in portfolios),'cash_chf':sum(p['cash'] for p in portfolios),'max_reported_drawdown':max((p['drawdown'] for p in portfolios),default=None),'agents_successful':sum(a.get('status')=='ok' for a in team.get('agents',[])),'agents_historical':team.get('historical',True),'alerts':report.get('coordination',{}).get('alerts',[]),'market_error':report.get('market_error'),'real_trading':False}
