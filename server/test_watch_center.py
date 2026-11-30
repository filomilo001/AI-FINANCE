import unittest
from datetime import datetime,timezone
from news_classifier import classify
from economic_calendar import calendar
from scanner import scan
class WatchTests(unittest.TestCase):
    def test_news(self):
        now=datetime(2026,11,30,12,tzinfo=timezone.utc)
        item=dict(title='Bitcoin update',url='https://example.org/news',source='Test',published_at=now.isoformat())
        result=classify([item,item,dict(item,url='http://example.org')],now)
        self.assertEqual(len(result),1)
        self.assertEqual(result[0]['topics'],['crypto'])
        self.assertFalse(result[0]['trade_authorized'])
    def test_calendar(self):
        now=datetime(2026,11,30,12,tzinfo=timezone.utc)
        event=dict(title='Test',source='Test',country='CH',url='https://example.org/event',scheduled_at='2026-12-01T12:00:00+01:00',verified=True)
        result=calendar([event,event,dict(event,verified=False)],now)
        self.assertEqual(len(result['events']),1)
        self.assertEqual(result['events'][0]['scheduled_at'],'2026-12-01T11:00:00+00:00')
        self.assertFalse(result['execution_allowed'])
    def test_empty_radar(self):
        result=scan({})
        self.assertEqual(result['watch_alerts'],[])
        self.assertFalse(result['execution_allowed'])
