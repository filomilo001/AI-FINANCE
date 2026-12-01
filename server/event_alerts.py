from datetime import datetime,timezone,timedelta
def upcoming(calendar,now=None):
    now=now or datetime.now(timezone.utc)
    alerts=[]
    for event in calendar.get('events',[]):
        try:
            if event.get('status')!='scheduled':continue
            stamp=datetime.fromisoformat(event['scheduled_at'])
            delta=stamp-now
            if not timedelta(0)<delta<=timedelta(hours=24):continue
            alerts.append({'title':event['title'],'source':event['source'],'scheduled_at':stamp.isoformat(),'minutes_remaining':int(delta.total_seconds()/60),'level':'imminent' if delta<=timedelta(hours=1) else 'upcoming','importance':'unverified','trade_authorized':False})
        except (KeyError,ValueError,TypeError):continue
    return sorted(alerts,key=lambda a:a['minutes_remaining'])
