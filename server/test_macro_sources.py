import unittest
from macro_sources import collect
class MacroTests(unittest.TestCase):
    def test_isolation(self):
        def broken():raise RuntimeError()
        r=collect({'a':broken,'b':lambda:{'status':'ok','execution_allowed':True}})
        self.assertEqual(r['sources']['a']['status'],'unavailable')
        self.assertFalse(r['sources']['b']['execution_allowed'])
    def test_raw(self):
        r=collect({'snb':lambda:{'status':'raw_unvalidated','data':{'x':1}}})
        self.assertNotIn('data',r['sources']['snb'])
        self.assertEqual(r['sources']['snb']['status'],'validation_required')
