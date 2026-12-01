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

    def test_disabled(self):
        from unittest.mock import patch
        with patch.dict('os.environ',{},clear=True), patch('urllib.request.urlopen') as network:
            result=collect()
            self.assertTrue(all(x['status']=='reuse_not_verified' for x in result['sources'].values()))
            network.assert_not_called()
    def test_fx_conversion(self):
        from ecb_fx import parse_rates
        from datetime import datetime,timezone
        day=datetime.now(timezone.utc).date().isoformat()
        raw=('<root><Cube time="'+day+'"><Cube currency="CHF" rate="0.9"/><Cube currency="USD" rate="1.2"/></Cube></root>').encode()
        result=parse_rates(raw)
        self.assertAlmostEqual(result['chf_per_unit']['USD'],0.75)
        self.assertFalse(result['execution_allowed'])
    def test_stale(self):
        from ecb_fx import parse_rates
        with self.assertRaises(ValueError):
            parse_rates(b'<root><Cube time="2000-01-01"><Cube currency="CHF" rate="1"/></Cube></root>')
