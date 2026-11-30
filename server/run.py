import json,os,tempfile,datetime
from engine import quotes
from store import record,snapshot
from agents import review
from research import evaluate
def main():
    os.makedirs('state',exist_ok=True)
    path='state/paper.db'
    now=datetime.datetime.now(datetime.timezone.utc).isoformat()
    error=None
    try: record(path,quotes())
    except Exception as e: error=str(e)
    portfolios=snapshot(path)
    report={'mode':'simulation','updated_at':now,'market_error':error,'portfolios':portfolios,'research':review(portfolios),'improvement':evaluate(portfolios),'real_trading':False}
    fd,tmp=tempfile.mkstemp(dir='state')
    with os.fdopen(fd,'w') as f: json.dump(report,f,indent=2,allow_nan=False)
    os.replace(tmp,'state/report.json')
    print(json.dumps(report))
if __name__=='__main__': main()
