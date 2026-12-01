from ecb_fx import fetch_rates
from snb_sources import fetch_monetary_aggregates
from us_macro import fetch_bls
from eu_macro import fetch_eurostat

def collect(sources=None):
    if sources is None:
        sources={'ecb':fetch_rates,'snb':fetch_monetary_aggregates,'bls':fetch_bls,'eurostat':fetch_eurostat}
    result={}
    for name,fetch in sources.items():
        try:
            data=fetch()
            if not isinstance(data,dict):raise ValueError('Invalid adapter')
            if data.get('status')=='raw_unvalidated':
                data={'status':'validation_required'}
            result[name]={**data,'execution_allowed':False}
        except Exception as exc:
            result[name]={'status':'unavailable','error':type(exc).__name__,'execution_allowed':False}
    return {'sources':result,'execution_allowed':False,'purpose':'research_only'}
