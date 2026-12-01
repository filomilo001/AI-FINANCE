import os,json,urllib.request
from remote_budget import NoRedirect
def call(action,payload):
    token=os.getenv('TEAM_BUDGET_TOKEN','')
    if len(token)<32:raise RuntimeError('Mission authentication unavailable')
    req=urllib.request.Request('https://ai-finance-copilot-4ewz.onrender.com/missions/'+action,data=json.dumps(payload).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json'})
    with urllib.request.build_opener(NoRedirect()).open(req,timeout=30) as response:
        raw=response.read(16385)
    if len(raw)>16384:raise ValueError('Mission response too large')
    return json.loads(raw)
def pending(role):
    data=call('pending',{'role':role})
    if data.get('status')!='ok':raise RuntimeError('Mission service unavailable')
    return data.get('mission')
def finish(role,mission,answer):
    return call('finish',{'role':role,'id':mission['id'],'result':answer,'completed':True}).get('status')=='completed'
