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
    roles=('analyst','critic','risk_research','experimenter')
    available={a.get('role'):a for a in team.get('agents',[]) if isinstance(a,dict) and a.get('status')=='ok' and a.get('analysis')}
    missing=[role for role in roles if role not in available]
    actions=[]
    if alerts:actions.append('Examiner les alertes de risque avant toute modification.')
    if missing:actions.append('Compléter les analyses manquantes dans les limites du quota.')
    if team.get('historical'):actions.append('Vérifier la fraîcheur des analyses avant de les exploiter.')
    actions.append('Comparer les stratégies nettes de frais sur une période indépendante.')
    collaboration={'mode':'shared_review','round_status':'incomplete' if missing else 'historical' if team.get('historical') else 'ready_for_review','briefs':[{'role':r,'analysis':str(available[r]['analysis'])[:4000]} for r in roles if r in available],'review_questions':['Les conclusions reposent-elles sur les mêmes observations datées ?','Les frais et les risques sont-ils pris en compte ?','Les résultats hors échantillon confirment-ils les hypothèses ?'],'consensus':'not_assessed','peer_review_completed':False,'approval_required':True,'extra_ai_calls':0}
    reviewed_edges=[{'reviewer':r,'received_from':p} for r in roles if r in available for p in available[r].get('peer_roles_reviewed_input',[]) if p in available and p!=r]
    collaboration['review_inputs']=reviewed_edges
    collaboration['arbitration']={'status':'risk_hold' if alerts else 'insufficient_evidence' if missing or team.get('historical') else 'human_review_required','risk_veto':bool(alerts),'consensus_verified':False,'disagreements_verified':False,'automatic_changes_allowed':False,'reason':'Agent text and receipt of peer inputs do not establish agreement or validated performance.'}
    director={'type':'rule_based','available_roles':[r for r in roles if r in available],'missing_roles':missing,'analysis_at':team.get('analysis_at'),'historical':bool(team.get('historical')),'priorities':actions,'approval_required':True,'extra_ai_calls':0}
    return {'collaboration':collaboration,'director':director,'mode':'simulation','portfolio_count':len(portfolios),'alerts':alerts,
            'ai_status':team.get('status','unknown'),'automatic_strategy_promotion':False,
            'real_execution_allowed':False,'review_required':bool(alerts)}
