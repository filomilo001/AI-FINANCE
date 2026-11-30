import unittest,os
from unittest.mock import patch,Mock
from provider_policy import route
class ProviderTests(unittest.TestCase):
    def test_denied(self):
        fetch=Mock()
        with patch.dict(os.environ,{},clear=True):
            self.assertEqual(route('crypto',{'coingecko':fetch},lambda n,l:False)['status'],'unavailable')
            fetch.assert_not_called()
    def test_display_denied(self):
        fetch=Mock()
        with patch.dict(os.environ,{},clear=True):
            self.assertEqual(route('crypto',{'coingecko':fetch},lambda n,l:True,'display')['status'],'unavailable')
            fetch.assert_not_called()
    def test_fallback(self):
        with patch.dict(os.environ,{'TWELVE_DATA_API_KEY':'fake','FINNHUB_API_KEY':'fake'},clear=True):
            first=Mock(side_effect=ValueError())
            result=route('actions',{'twelve_data':first,'finnhub':lambda: {'test':True}},lambda n,l:True)
            self.assertEqual(result['provider'],'finnhub')
