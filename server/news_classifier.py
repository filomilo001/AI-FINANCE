"""Classify authorized news metadata; no scraping or trading signals."""
from datetime import datetime, timezone
from urllib.parse import urlparse
import re
TOPICS={'crypto':('bitcoin','ethereum','crypto','btc','eth'),'actions':('equity','stocks','earnings','actions','bourse'),'macro':('inflation','central bank','interest rate','fed','bce','bns','taux'),'forex':('forex','currency','devises'),'matieres':('oil','gold','pétrole','or','commodities')}
def classify(items,now=None):
    now=now or datetime.now(timezone.utc)
    result=[];seen=set()
    for item in items[:200]:
        if not isinstance(item,dict):continue
        title=item.get('title');url=item.get('url');source=item.get('source')
        if not all(isinstance(x,str) and x.strip() for x in (title,url,source)):continue
        try:
            parsed=urlparse(url)
            if parsed.scheme!='https' or not parsed.hostname or parsed.username or parsed.password:continue
            published=datetime.fromisoformat(item['published_at'].replace('Z','+00:00'))
            if published.tzinfo is None:continue
            age=(now-published).total_seconds()
            if not 0<=age<=172800:continue
        except (ValueError,TypeError,KeyError,AttributeError):continue
        if url in seen:continue
        seen.add(url)
        words=title.casefold()
        topics=[k for k,terms in TOPICS.items() if any(re.search(r'(?<!\w)'+re.escape(t)+r'(?!\w)',words) for t in terms)]
        result.append({'title':title[:300],'url':url,'source':source[:100],'published_at':published.isoformat(),'topics':topics or ['general'],'relevance':'keyword_match' if topics else 'unclassified','importance':'unverified','trade_authorized':False})
    return sorted(result,key=lambda x:datetime.fromisoformat(x['published_at']),reverse=True)
