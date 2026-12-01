import json,os,tempfile,datetime,time
from ohlc import fetch_ohlc
from daily_summary import summarize
from economic_calendar import calendar
from event_alerts import upcoming
from bls_calendar import fetch as fetch_bls_calendar
from news_sources import fetch_news
from engine import quotes
from store import record,snapshot,history
from agents import review
from coordinator import coordinate
from scanner import scan
from research import evaluate
from experiments import experiment
from ai_team import run_team
from team_memory import remember
from team_metrics import metrics
from audit import audit
from market_sources import equity_quotes
from macro_sources import collect as collect_macro
def main():
    os.makedirs('state',exist_ok=True)
    path='state/paper.db'
    now=datetime.datetime.now(datetime.timezone.utc).isoformat()
    error=None
    try: record(path,quotes())
    except Exception as e: error=type(e).__name__
    portfolios=snapshot(path)
    report={'mode':'simulation','updated_at':now,'market_error':error,'portfolios':portfolios,'research':review(portfolios),'improvement':evaluate(portfolios),'real_trading':False}
    report['execution']={'trigger':os.getenv('GITHUB_EVENT_NAME','local'),'run_id':os.getenv('GITHUB_RUN_ID'),'run_attempt':os.getenv('GITHUB_RUN_ATTEMPT')}
    report['experiments']=experiment(path)
    report['history']=history(path)
    report['equity_market']=equity_quotes()
    previous={}
    old_report={}
    try:
        with open('state/report.json',encoding='utf-8') as f:
            old_report=json.load(f)
            previous=old_report.get('ai_team',{})
        if not isinstance(previous,dict):previous={}
    except (OSError,ValueError,AttributeError):pass
    old_macro=old_report.get('macro',{})
    if not isinstance(old_macro,dict):old_macro={}
    last_macro=old_macro.get('retrieved_at',0)
    if old_macro.get('schema_version')==2 and isinstance(last_macro,(int,float)) and 0<=time.time()-last_macro<(3600 if any(s.get('status') in ('partial','unavailable') for s in old_macro.get('sources',{}).values()) else 86400):
        report['macro']=old_macro
    else:
        report['macro']=dict(collect_macro(),retrieved_at=int(time.time()),schema_version=2)
    report['ohlc']={}
    for asset in ('bitcoin','ethereum'):
        old=(old_report.get('ohlc') or {}).get(asset) or {}
        now_epoch=int(time.time())
        if old.get('candles') and 0<=now_epoch-old.get('retrieved_at',0)<21600:
            report['ohlc'][asset]=old
        elif 0<=now_epoch-old.get('last_attempt_at',0)<3600:
            report['ohlc'][asset]=old
        else:
            try:
                report['ohlc'][asset]=dict(fetch_ohlc(asset),status='ok',last_attempt_at=now_epoch)
            except Exception as exc:
                report['ohlc'][asset]=dict(old,status='stale' if old.get('candles') else 'unavailable',last_attempt_at=now_epoch,error=type(exc).__name__)
    events=[]
    try:
        with open('state/verified_events.json',encoding='utf-8') as source:
            events=json.load(source)
        if not isinstance(events,list):events=[]
    except (OSError,ValueError):pass
    cached=old_report.get('bls_calendar_cache',{})
    if not 0<=time.time()-cached.get('retrieved_at',0)<3600:
        cached={'retrieved_at':int(time.time()),'events':fetch_bls_calendar()}
    report['bls_calendar_cache']=cached
    report['economic_calendar']=calendar(events+cached.get('events',[]))
    report['news']=fetch_news()
    report['event_alerts']=upcoming(report['economic_calendar'])
    eligible=os.getenv('ENABLE_AI_RESEARCH')=='1' and not error and (datetime.datetime.now(datetime.timezone.utc).hour>=18 or os.getenv('MANUAL_AI_TEST')=='true')
    report['team_memory']=old_report.get('team_memory',[])
    if eligible:
        current=run_team(report)
        if current.get('agents'):
            current['analysis_at']=now
            report['ai_team']=current
        else:
            report['ai_team']=dict(previous or current,latest_attempt_status=current.get('status'),latest_attempt_at=now)
    else:
        report['ai_team']=dict(previous or {'status':'disabled_or_market_unavailable','agents':[]})
    report['ai_team']['eligible_this_run']=eligible
    report['ai_team']['historical']=report['ai_team'].get('analysis_at')!=now
    report['team_memory']=remember(report['team_memory'],report['ai_team'])
    report['team_metrics']=metrics(report['team_memory'])
    report['scanner']=scan(report)
    report['coordination']=coordinate(report)
    report['audit']=audit(old_report.get('audit',[]),report)
    executions=old_report.get('execution_history',[])
    report['execution_history']=(executions+[dict(report['execution'],updated_at=now,market_error=error)])[-200:]
    daily=old_report.get('daily_summaries',[])
    today=summarize(report)
    report['daily_summaries']=([x for x in daily if x.get('date_utc')!=today['date_utc']]+[today])[-30:]
    fd,tmp=tempfile.mkstemp(dir='state')
    with os.fdopen(fd,'w') as f: json.dump(report,f,indent=2,allow_nan=False)
    os.replace(tmp,'state/report.json')
    print(json.dumps(report))
if __name__=='__main__': main()
