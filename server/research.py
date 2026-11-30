from collections import defaultdict
def evaluate(portfolios):
    groups=defaultdict(list)
    for p in portfolios: groups[p['asset']].append(p)
    results=[]
    for asset, rows in groups.items():
        benchmark=next((p for p in rows if p['strategy']=='benchmark'),None)
        for p in rows:
            pnl=p['equity']-1000
            excess=p['equity']-benchmark['equity'] if benchmark else None
            warnings=[]
            if p['cash']<750: warnings.append('Reserve breach')
            if p['drawdown']>=.15: warnings.append('Drawdown warning')
            if p['fees']>max(0,pnl): warnings.append('Fee drag exceeds net profit')
            results.append(dict(asset=asset,strategy=p['strategy'],net_pnl=pnl,excess_vs_benchmark=excess,warnings=warnings,proposal='Test lower turnover on separate historical and forward samples' if warnings else 'Continue collecting observations',promotion_allowed=False))
    return results
