"""Provider routing for internal research; display rights must be verified separately."""
import os
PROVIDERS={
 'coingecko':{'categories':('crypto',),'daily_limit':24,'key_required':False},
 'twelve_data':{'categories':('actions','etf','forex','indices','matieres'),'daily_limit':60,'key_required':True},
 'finnhub':{'categories':('actions',),'daily_limit':30,'key_required':True},
}
def candidates(category,purpose='research'):
    if purpose not in ('research','display'):raise ValueError('Unknown purpose')
    result=[]
    for name,policy in PROVIDERS.items():
        if category not in policy['categories']:continue
        if purpose=='display' and os.getenv(name.upper()+'_DISPLAY_RIGHTS_VERIFIED')!='1':continue
        if policy['key_required'] and not os.getenv(name.upper()+'_API_KEY'):continue
        result.append(name)
    return result
def route(category,fetch,reserve,purpose='research'):
    """Adapters and durable atomic quota reservation are supplied by caller."""
    errors={}
    for name in candidates(category,purpose):
        if name not in fetch:continue
        if not reserve(name,PROVIDERS[name]['daily_limit']):continue
        try:
            value=fetch[name]()
            if value is None:raise ValueError('Empty response')
            return {'status':'ok','provider':name,'data':value}
        except Exception as exc:errors[name]=type(exc).__name__
    return {'status':'unavailable','errors':errors}
