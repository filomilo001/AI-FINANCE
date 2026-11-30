"""Normalize verified economic event metadata without inventing release dates."""
from datetime import datetime, timezone, timedelta
from urllib.parse import urlparse
def calendar(events, now=None):
    now=now or datetime.now(timezone.utc)
    result=[]
    seen=set()
    for e in events[:500]:
        if not isinstance(e,dict):continue
        try:
            if e.get('verified') is not True:continue
            title=e['title']; source=e['source']; url=e['url']; country=e['country']
            if not all(isinstance(x,str) and x.strip() for x in (title,source,url,country)):continue
            parsed=urlparse(url)
            if parsed.scheme!='https' or not parsed.hostname or parsed.username or parsed.password:continue
            stamp=datetime.fromisoformat(e['scheduled_at'].replace('Z','+00:00'))
            if stamp.tzinfo is None or not now-timedelta(days=1)<=stamp<=now+timedelta(days=30):continue
            key=(source,title,stamp)
            if key in seen:continue
            seen.add(key)
            result.append(dict(title=title[:200],source=source[:100],url=url,country=country[:50],scheduled_at=stamp.astimezone(timezone.utc).isoformat(),status='scheduled' if stamp>now else 'time_elapsed',importance='unverified',trade_authorized=False))
        except (KeyError,ValueError,TypeError,AttributeError):continue
    return {'status':'ok' if result else 'no_verified_events','events':sorted(result,key=lambda e:e['scheduled_at']),'execution_allowed':False}
