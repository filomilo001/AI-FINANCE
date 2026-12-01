import sqlite3,unittest
from agent_missions import enqueue,pending,finish
class MissionTests(unittest.TestCase):
    def test_queue(self):
        with sqlite3.connect(':memory:') as db:
            with self.assertRaises(ValueError):enqueue(db,'analyst','Study inflation')
            mid=enqueue(db,'analyst','Study inflation',True)
            self.assertIsNone(pending(db,'critic'))
            self.assertEqual(pending(db,'analyst')['id'],mid)
            self.assertFalse(finish(db,mid,'partial'))
            self.assertTrue(finish(db,mid,'complete',True))
            self.assertIsNone(pending(db,'analyst'))
    def test_invalid_role(self):
        with sqlite3.connect(':memory:') as db:
            with self.assertRaises(ValueError):enqueue(db,'trader','Buy',True)
