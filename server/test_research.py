import unittest,tempfile,os
from store import record,snapshot
from experiments import experiment
from coordinator import coordinate
from agents import review
class ResearchTests(unittest.TestCase):
    def test_experiment(self):
        with tempfile.TemporaryDirectory() as d:
            path=os.path.join(d,'paper.db')
            for i in range(60):
                record(path,{a:{'chf':100+(i%7)*2,'last_updated_at':i+1} for a in ('bitcoin','ethereum')})
            results=experiment(path)
            self.assertEqual(len(results),2)
            for r in results:
                self.assertEqual(r['status'],'exploratory')
                self.assertFalse(r['promotion_allowed'])
                self.assertGreaterEqual(r['test']['equity'],750)
            p=snapshot(path)
            self.assertTrue(all(x['risk']['reserve_ok'] for x in review(p)))
    def test_coordinator(self):
        r=coordinate({'market_error':'unavailable'})
        self.assertTrue(r['review_required'])
        self.assertFalse(r['real_execution_allowed'])
        self.assertFalse(r['automatic_strategy_promotion'])
if __name__=='__main__': unittest.main()
