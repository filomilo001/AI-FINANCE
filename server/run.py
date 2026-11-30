import json,os,tempfile,datetime
from engine import quotes
from store import record,snapshot,history
from agents import review
from coordinator import coordinate
from scanner import scan
from research import evaluate
from experiments import experiment
from ai_team import run_team
from market_sources import equity_quotes
def main():
    os.makedirs('state',exist_ok=True)
    path='state/paper.db'
    now=datetime.datetime.now(datetime.timezone.utc).isoformat()
    error=None
    try: record(path,quotes())
    except Exception as e: error=type(e).__name__
    portfolios=snapshot(path)
    report={'mode':'simulation','updated_at':now,'market_error':error,'portfolios':portfolios,'research':review(portfolios),'improvement':evaluate(portfolios),'real_trading':False}
    report['experiments']=experiment(path)
    report['history']=history(path)
    report['equity_market']=equity_quotes()
    report['ai_team']=run_team(report) if os.getenv('ENABLE_AI_RESEARCH')=='1' and not error and datetime.datetime.now(datetime.timezone.utc).hour==18 else {'status':'disabled_or_market_unavailable','agents':[]}
    report['scanner']=scan(report)
    report['coordination']=coordinate(report)
    fd,tmp=tempfile.mkstemp(dir='state')
    with os.fdopen(fd,'w') as f: json.dump(report,f,indent=2,allow_nan=False)
    os.replace(tmp,'state/report.json')
    print(json.dumps(report))
if __name__=='__main__': main()
