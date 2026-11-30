import unittest,tempfile,os,concurrent.futures
from shared_budget import reserve
class BudgetTests(unittest.TestCase):
    def test_limits(self):
        with tempfile.TemporaryDirectory() as d:
            p=os.path.join(d,'budget.db')
            self.assertTrue(reserve(p,'team','first'))
            self.assertFalse(reserve(p,'team','first'))
            for i in range(3):self.assertTrue(reserve(p,'team','team'+str(i)))
            self.assertFalse(reserve(p,'team','extra'))
            for i in range(5):self.assertTrue(reserve(p,'copilot','copilot'+str(i)))
            self.assertFalse(reserve(p,'copilot','extra2'))
    def test_concurrent(self):
        with tempfile.TemporaryDirectory() as d:
            p=os.path.join(d,'budget.db')
            with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
                results=list(pool.map(lambda i:reserve(p,'copilot',str(i)),range(20)))
            self.assertEqual(sum(results),5)
    def test_invalid(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertFalse(reserve(os.path.join(d,'budget.db'),'unknown','1'))
if __name__=='__main__':unittest.main()
