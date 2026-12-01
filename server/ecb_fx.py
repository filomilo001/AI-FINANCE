import os, math, datetime, urllib.request, xml.etree.ElementTree as ET
URL='https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml'
def parse_rates(raw):
    if len(raw)>200000 or b'<!DOCTYPE' in raw.upper() or b'<!ENTITY' in raw.upper():raise ValueError('Invalid XML')
    root=ET.fromstring(raw)
    for node in root.iter():
        if 'time' not in node.attrib:continue
        day=datetime.date.fromisoformat(node.attrib['time'])
        age=(datetime.datetime.now(datetime.timezone.utc).date()-day).days
        if not 0<=age<=7:raise ValueError('Stale reference rates')
        rates={'EUR':1.0}
        for child in node:
            currency=child.get('currency')
            if not currency:continue
            rate=float(child.attrib['rate'])
            if not math.isfinite(rate) or rate<=0:raise ValueError('Invalid rate')
            rates[currency]=rate
        if 'CHF' not in rates:raise ValueError('Missing CHF')
        return {'status':'ok','date':day.isoformat(),'source':'ECB statistics','source_url':URL,'eur_reference_rates':rates,'conversion_notice':'CHF cross rates calculated by AI Finance from ECB reference rates; informational only; not for transactions','chf_per_unit':{k:rates['CHF']/v for k,v in rates.items()},'execution_allowed':False,'type':'daily_reference'}
    raise ValueError('Missing rates')
def fetch_rates():
    if os.getenv('ECB_REUSE_VERIFIED')!='1':return {'status':'reuse_not_verified','execution_allowed':False}
    try:
        with urllib.request.urlopen(URL,timeout=15) as response:return parse_rates(response.read(200001))
    except Exception as exc:return {'status':'unavailable','error':type(exc).__name__,'execution_allowed':False}
