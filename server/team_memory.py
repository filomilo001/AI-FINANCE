def remember(previous,team):
    records=[x for x in previous if isinstance(x,dict) and isinstance(x.get('analysis_at'),str)][-7:] if isinstance(previous,list) else []
    stamp=team.get('analysis_at')
    # Reconcile legacy records only against the matching source session.
    for record in records:
        if record['analysis_at']==stamp:
            source={a.get('role'):a for a in team.get('agents',[])}
            for a in record.get('agents',[]):
                original=source.get(a.get('role'),{})
                if original.get('response_status')=='incomplete':a['status']='incomplete'
    if not stamp or team.get('historical') or any(x['analysis_at']==stamp for x in records):return records
    agents=[]
    for a in team.get('agents',[])[:4]:
        agents.append({'role':a.get('role'),'status':'incomplete' if a.get('response_status')=='incomplete' else a.get('status'),'response_status':a.get('response_status'),'analysis':str(a.get('analysis',''))[:1200],'error':a.get('error'),'verified':False})
    return (records+[{'analysis_at':stamp,'agents':agents,'status':team.get('status'),'automatic_learning':False}])[-7:]
