import os,json,urllib.request,xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from news_classifier import classify
SOURCES={'fed':('Federal Reserve','https://www.federalreserve.gov/feeds/press_all.xml'),'ecb':('BCE','https://mid.ecb.europa.eu/rss/mid.xml')}
def fetch_news():
    items=[];errors={};enabled=[];diagnostics={}
    for key,(name,url) in SOURCES.items():
        if os.getenv('NEWS_'+key.upper()+'_RIGHTS_VERIFIED')!='1':continue
        enabled.append(key)
        try:
            req=urllib.request.Request(url,headers={'User-Agent':'AI Finance research/1.0'})
            with urllib.request.urlopen(req,timeout=15) as response:raw=response.read(1000001)
            if len(raw)>1000000 or b'<!DOCTYPE' in raw.upper() or b'<!ENTITY' in raw.upper():raise ValueError('Invalid feed')
            root=ET.fromstring(raw)
            entries=root.findall('./channel/item')
            diagnostics[key]={'received':len(entries),'parsed':0}
            for entry in entries[:100]:
                try:
                    items.append({'title':entry.findtext('title'),'url':entry.findtext('link'),'source':name,'published_at':parsedate_to_datetime(entry.findtext('pubDate')).isoformat()})
                    diagnostics[key]['parsed']+=1
                except (ValueError,TypeError,AttributeError):continue
        except Exception as exc:errors[key]=type(exc).__name__
    recent=classify(items)
    for key in diagnostics:
        diagnostics[key]['recent']=sum(x.get('source')==SOURCES[key][0] for x in recent)
    return {'status':'not_authorized' if not enabled else 'partial' if errors else 'ok','items':recent,'diagnostics':diagnostics,'errors':errors,'enabled_sources':enabled}
