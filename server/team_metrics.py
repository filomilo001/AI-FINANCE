def metrics(memory):
    result=[]
    for role in ('analyst','critic','risk_research','experimenter'):
        entries=[a for s in memory for a in s.get('agents',[]) if a.get('role')==role]
        n=len(entries)
        ok=sum(a.get('status')=='ok' for a in entries)
        result.append(dict(role=role,attempts=n,responses=ok,incomplete=sum(a.get('status')=='incomplete' for a in entries),errors=sum(a.get('status')=='error' for a in entries),empty=sum(a.get('status')=='empty' for a in entries),response_rate=ok/n if n else None,research_quality=None,profit_attribution=None,ranking_allowed=False))
    return {'agents':result,'scope':'retained_sessions_only','quality_status':'not_evaluated'}
