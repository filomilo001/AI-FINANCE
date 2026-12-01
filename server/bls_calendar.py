import urllib.request,re,os
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
URL='https://www.bls.gov/schedule/news_release/bls.ics'
def parse(raw):
    lines=re.sub(r'\r?\n[ \t]','',raw.decode('utf-8-sig')).splitlines()
    events=[]
    for block in '\n'.join(lines).split('BEGIN:VEVENT')[1:]:
        fields={}
        for line in block.split('END:VEVENT')[0].splitlines():
            key,sep,value=line.partition(':')
            if sep:fields[key]=value
        try:
            key=next(k for k in fields if k.split(';')[0]=='DTSTART')
            value=fields[key]
            if value.endswith('Z'):stamp=datetime.strptime(value,'%Y%m%dT%H%M%SZ').replace(tzinfo=timezone.utc)
            elif key.split(';')[0]=='DTSTART' and any(x in key for x in ('TZID=America/New_York','TZID=US/Eastern','TZID=Eastern Standard Time')):stamp=datetime.strptime(value,'%Y%m%dT%H%M%S').replace(tzinfo=ZoneInfo('America/New_York'))
            elif key=='DTSTART' and re.fullmatch(r'\d{8}T\d{6}',value):continue
            else:continue
            if fields.get('STATUS')=='CANCELLED' or 'RRULE' in fields:continue
            title=fields['SUMMARY']
            events.append({'title':title,'source':'BLS','url':URL,'country':'US','scheduled_at':stamp.isoformat(),'verified':True})
        except (ValueError,KeyError,StopIteration):continue
    return events
def fetch():
    if os.getenv('BLS_REUSE_VERIFIED')!='1':return []
    try:
        req=urllib.request.Request(URL,headers={'User-Agent':'AI Finance research/1.0'})
        with urllib.request.urlopen(req,timeout=15) as response:raw=response.read(1000001)
        if len(raw)>1000000:return []
        return parse(raw)
    except Exception:return []
