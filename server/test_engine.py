import unittest,tempfile,os
from engine import step
from store import record,snapshot
class EngineTests(unittest.TestCase):
    def test_delayed_execution(self):
        a=step({},100,1,'benchmark')
        self.assertEqual(a['qty'],0)
        b=step(a,110,2,'benchmark')
        self.assertEqual(b['action'],'BUY')
        self.assertAlmostEqual(b['qty'],99.5/110)
    def test_reserve(self):
        a=step({},100,1,'benchmark')
        b=step(a,100,2,'benchmark')
        c=step(b,.00001,3,'benchmark')
        self.assertGreaterEqual(c['equity'],750)
    def test_duplicate(self):
        a=step({},100,1,'benchmark')
        self.assertEqual(a,step(a,200,1,'benchmark'))
    def test_store(self):
        with tempfile.TemporaryDirectory() as d:
            p=os.path.join(d,'paper.db')
            q={a:{'chf':100,'last_updated_at':1} for a in ('bitcoin','ethereum')}
            record(p,q); before=snapshot(p); record(p,q)
            self.assertEqual(len(before),6)
            self.assertEqual(before,snapshot(p))
if __name__=='__main__': unittest.main()
