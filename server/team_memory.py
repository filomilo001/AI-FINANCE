def remember(previous,team):
    records=[x for x in previous if isinstance(x,dict) and isinstance(x.get('analysis_at'),str)][-7:] if isinstance(previous,list) else []
    stamp=team.get('analysis_at')
    if not stamp or team.get('historical') or any(x['analysis_at']==stamp for x in records):return records
    agents=[]
    for a in team.get('agents',[])[:4]:
        agents.append({'role':a.get('role'),'status':a.get('status'),'analysis':str(a.get('analysis',''))[:1200],'error':a.get('error'),'verified':False})
    return (records+[{'analysis_at':stamp,'agents':agents,'status':team.get('status'),'automatic_learning':False}])[-7:]
