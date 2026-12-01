import unittest
from copilot_settings import propose,apply
class SettingsTests(unittest.TestCase):
    def test_protected(self):
        for key in ('real_trading','leverage','reserve','ai_budget','max_loss'):
            with self.assertRaises(ValueError):propose({},key,True,0)
    def test_confirmation(self):
        p=propose({},'economic_alerts',False,0)
        with self.assertRaises(ValueError):apply({},p,0)
        with self.assertRaises(ValueError):apply({},p,1,True)
        self.assertEqual(apply({},p,0,True),({'economic_alerts':False},1))
    def test_invalid(self):
        with self.assertRaises(ValueError):propose({},'watch_categories',['unknown'],0)
