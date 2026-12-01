import unittest
from bls_calendar import parse
class CalendarTests(unittest.TestCase):
    def test_eastern(self):
        for zone in ('America/New_York','US/Eastern','Eastern Standard Time'):
            raw=('BEGIN:VEVENT\nDTSTART;TZID='+zone+':20261204T083000\nSUMMARY:Employment\nEND:VEVENT').encode()
            self.assertEqual(parse(raw)[0]['scheduled_at'],'2026-12-04T08:30:00-05:00')
    def test_cancelled(self):
        self.assertEqual(parse(b'BEGIN:VEVENT\nDTSTART:20261204T133000Z\nSUMMARY:Employment\nSTATUS:CANCELLED\nEND:VEVENT'),[])
