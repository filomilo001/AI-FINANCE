import unittest
from team_memory import remember
from team_metrics import metrics
from coordinator import coordinate
class CollaborationTests(unittest.TestCase):
    def test_memory(self):
        records=[]
        for i in range(10):
            team={'analysis_at':str(i),'agents':[{'role':'analyst','status':'ok','analysis':'test'}]}
            records=remember(records,team)
        self.assertEqual(len(records),7)
        self.assertEqual(remember(records,team),records)
        self.assertFalse(records[-1]['agents'][0]['verified'])
    def test_metrics(self):
        result=metrics([{'agents':[{'role':'analyst','status':'ok'},{'role':'analyst','status':'error'}]}])
        self.assertEqual(result['agents'][0]['response_rate'],0.5)
        self.assertIsNone(result['agents'][0]['research_quality'])
    def test_veto(self):
        result=coordinate({'market_error':'test'})
        self.assertTrue(result['collaboration']['arbitration']['risk_veto'])
        self.assertFalse(result['real_execution_allowed'])
        self.assertFalse(result['collaboration']['arbitration']['automatic_changes_allowed'])
