import math

def ema(values, period):
    if period < 1: raise ValueError("Invalid period")
    out=[None]*len(values)
    if len(values)<period:return out
    out[period-1]=sum(values[:period])/period
    alpha=2/(period+1)
    for i in range(period,len(values)):
        out[i]=alpha*values[i]+(1-alpha)*out[i-1]
    return out

def indicators(candles):
    closes=[]
    previous=None
    for c in candles:
        t=c['stamp']
        o,h,l,v=(float(c[k]) for k in ('open','high','low','close'))
        if not isinstance(t,int) or (previous is not None and t<=previous) or not all(math.isfinite(x) and x>0 for x in (o,h,l,v)) or l>min(o,v) or h<max(o,v):
            raise ValueError("Invalid OHLC history")
        previous=t
        closes.append(v)
    rsi=[None]*len(closes)
    if len(closes)>14:
        changes=[b-a for a,b in zip(closes,closes[1:])]
        gain=sum(max(x,0) for x in changes[:14])/14
        loss=sum(max(-x,0) for x in changes[:14])/14
        for i in range(14,len(closes)):
            if i>14:
                d=changes[i-1]
                gain=(gain*13+max(d,0))/14
                loss=(loss*13+max(-d,0))/14
            rsi[i]=50 if gain==loss==0 else 100 if loss==0 else 100-100/(1+gain/loss)
    fast,slow=ema(closes,12),ema(closes,26)
    macd=[a-b if a is not None and b is not None else None for a,b in zip(fast,slow)]
    signal=[None]*min(25,len(closes))+ema([x for x in macd if x is not None],9)
    ema20,ema50=ema(closes,20),ema(closes,50)
    return [dict(ema20=ema20[i],ema50=ema50[i],stamp=c['stamp'],rsi=rsi[i],macd=macd[i],signal=signal[i],histogram=macd[i]-signal[i] if signal[i] is not None else None) for i,c in enumerate(candles)]
