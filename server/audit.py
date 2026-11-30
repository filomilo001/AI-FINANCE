def audit(previous,report):
    records=[x for x in previous if isinstance(x,dict)][-200:] if isinstance(previous,list) else []
    stamp=report.get('updated_at')
    execution=report.get('execution',{})
    team=report.get('ai_team',{})
    coordination=report.get('coordination',{})
    event={'at':stamp,'run_id':execution.get('run_id'),'trigger':execution.get('trigger'),'market_available':not bool(report.get('market_error')),'agent_status':team.get('status'),'agent_historical':bool(team.get('historical')),'risk_alert_count':len(coordination.get('alerts',[])),'real_trading':False}
    if not records or records[-1]!=event:records.append(event)
    return records[-200:]
