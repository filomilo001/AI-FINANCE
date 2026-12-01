import os,json,math,datetime,urllib.request,urllib.parse
BASE='https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/'
SERIES={'inflation':('prc_hicp_manr',{'coicop':'CP00','unit':'RCH_A'}),'unemployment':('une_rt_m',{'sex':'T','age':'Y15-74','unit':'PC_ACT','s_adj':'SA'})}
def fetch_eurostat():
    if os.getenv('EUROSTAT_REUSE_VERIFIED')!='1':return {'status':'reuse_not_verified','execution_allowed':False}
    results={};errors={}
    for name,(dataset,filters) in SERIES.items():
        try:
            url=BASE+dataset+'?'+urllib.parse.urlencode(dict(filters,geo='EA21',lang='EN',lastTimePeriod=24))
            with urllib.request.urlopen(url,timeout=15) as response:raw=response.read(1000001)
            if len(raw)>1000000:raise ValueError('Size limit')
            d=json.loads(raw)
            if d['id'][-1]!='time' or any(s!=1 for s in d['size'][:-1]):raise ValueError('Unexpected dimensions')
            times=d['dimension']['time']['category']['index']
            values=d['value']
            rows=[]
            for period,i in times.items():
                v=values.get(str(i)) if isinstance(values,dict) else values[i]
                if isinstance(v,(int,float)) and math.isfinite(v):rows.append({'period':period,'value':v})
            if not rows:raise ValueError('Empty series')
            rows=sorted(rows,key=lambda x:x['period'],reverse=True)
            latest=datetime.date.fromisoformat(rows[0]['period']+'-01')
            if not 0<=(datetime.datetime.now(datetime.timezone.utc).date()-latest).days<=100:raise ValueError('Stale monthly statistics')
            results[name]=rows
        except Exception as exc:errors[name]=type(exc).__name__
    return {'status':'ok' if not errors else 'partial' if results else 'unavailable','source':'Eurostat','access_date':datetime.datetime.now(datetime.timezone.utc).date().isoformat(),'dataset_links':{name:'https://ec.europa.eu/eurostat/databrowser/view/'+spec[0]+'/default/table' for name,spec in SERIES.items()},'notice':'Subset extracted and reformatted by AI Finance; Eurostat is not responsible for these adaptations.','geography':'EA21','observations':results,'errors':errors,'execution_allowed':False}
