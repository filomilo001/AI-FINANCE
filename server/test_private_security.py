import unittest
from unittest.mock import patch
from private_memory import handle as memory
from private_settings import handle as settings
from private_missions import handle as missions
from copilot_settings import propose,apply
class PrivateSecurityTests(unittest.TestCase):
    def test_disabled_services(self):
        with patch.dict('os.environ',{},clear=True):
            for handler,action in ((memory,'save'),(settings,'apply'),(missions,'create')):
                self.assertEqual(handler(action,{'confirmed':True})['status'],'disabled')
    def test_protected_settings(self):
        for key in ('real_trading','leverage','ai_budget','reserve','max_loss'):
            with self.assertRaises(ValueError):propose({},key,True,0)
    def test_stale_confirmation(self):
        p=propose({},'research_focus','risk',0)
        with self.assertRaises(ValueError):apply({},p,1,True)
    def test_explicit_confirmation(self):
        p=propose({},'economic_alerts',False,0)
        for confirmation in (False,1,'true',None):
            with self.assertRaises(ValueError):apply({},p,0,confirmation)
