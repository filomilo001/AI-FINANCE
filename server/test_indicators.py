import unittest
from indicators import indicators
def candles(values):
    return [dict(stamp=i+1,open=v,high=v,low=v,close=v) for i,v in enumerate(values)]
class IndicatorTests(unittest.TestCase):
    def test_flat(self):
        a=indicators(candles([100]*60))
        self.assertEqual(a[-1]['rsi'],50)
        self.assertAlmostEqual(a[-1]['macd'],0)
        self.assertAlmostEqual(a[-1]['histogram'],0)
    def test_rising(self):
        a=indicators(candles(list(range(100,160))))
        self.assertEqual(a[-1]['rsi'],100)
        self.assertAlmostEqual(a[-1]['macd'],7)
    def test_falling(self):
        a=indicators(candles(list(range(160,100,-1))))
        self.assertEqual(a[-1]['rsi'],0)
        self.assertAlmostEqual(a[-1]['macd'],-7)
    def test_short(self):
        a=indicators(candles([100]*10))
        self.assertIsNone(a[-1]['rsi'])
        self.assertIsNone(a[-1]['macd'])
    def test_invalid(self):
        a=candles([100,101])
        a[1]['high']=99
        with self.assertRaises(ValueError):indicators(a)
    def test_duplicate(self):
        a=candles([100,101])
        a[1]['stamp']=a[0]['stamp']
        with self.assertRaises(ValueError):indicators(a)
    def test_ema_warmup(self):
        a=indicators(candles([100]*60))
        self.assertIsNone(a[18]['ema20'])
        self.assertEqual(a[19]['ema20'],100)
        self.assertIsNone(a[48]['ema50'])
        self.assertEqual(a[49]['ema50'],100)
    def test_ema_linear(self):
        a=indicators(candles(list(range(100,160))))
        self.assertAlmostEqual(a[-1]['ema20'],149.5)
        self.assertAlmostEqual(a[-1]['ema50'],134.5)
