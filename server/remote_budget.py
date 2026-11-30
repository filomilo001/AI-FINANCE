import os,json,urllib.request
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def reserve(role):
    token=os.getenv('TEAM_BUDGET_TOKEN','')
    if len(token)<32:return False
    try:
        req=urllib.request.Request('https://ai-finance-copilot-4ewz.onrender.com/budget/reserve',data=json.dumps({'role':role}).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json'})
        with urllib.request.build_opener(NoRedirect()).open(req,timeout=90) as response:
            return json.loads(response.read(8192)).get('reserved') is True
    except Exception:return False
