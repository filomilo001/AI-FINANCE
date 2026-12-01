import json
DEFAULTS={'economic_alerts':True,'research_focus':'balanced','watch_categories':['crypto'],'analysis_language':'fr'}
CATEGORIES={'crypto','actions','etf','forex','indices','matieres'}
def validate(key,value):
    if key=='economic_alerts' and type(value) is bool:return value
    if key=='research_focus' and isinstance(value,str) and value in ('balanced','risk','performance','experiments'):return value
    if key=='analysis_language' and isinstance(value,str) and value in ('fr','ar-MA','en'):return value
    if key=='watch_categories' and isinstance(value,list) and 1<=len(value)<=6 and all(isinstance(x,str) and x in CATEGORIES for x in value) and len(set(value))==len(value):return list(value)
    raise ValueError('Forbidden or invalid setting')
def propose(current,key,value,revision):
    if type(revision) is not int or revision<0:raise ValueError('Invalid revision')
    value=validate(key,value)
    return {'key':key,'previous':current.get(key,DEFAULTS[key]),'value':value,'revision':revision,'confirmation_required':True}
def apply(current,proposal,revision,confirmed=False):
    if confirmed is not True or proposal.get('revision')!=revision:raise ValueError('Confirmation or revision mismatch')
    key=proposal['key'];value=validate(key,proposal['value'])
    return {**current,key:value},revision+1
