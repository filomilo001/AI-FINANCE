import os
from datetime import datetime, timezone

def reserve(provider, limit):
    if provider not in ('coingecko','twelve_data','finnhub') or type(limit) is not int or not 1<=limit<=1000:
        return False
    try:
        import psycopg
        with psycopg.connect(os.environ['DATABASE_URL'],connect_timeout=5) as conn:
            with conn.cursor() as cur:
                cur.execute('CREATE TABLE IF NOT EXISTS market_provider_quota (provider text NOT NULL, day date NOT NULL, attempts integer NOT NULL CHECK (attempts>=0), PRIMARY KEY(provider,day))')
                cur.execute('INSERT INTO market_provider_quota(provider,day,attempts) VALUES (%s,%s,1) ON CONFLICT(provider,day) DO UPDATE SET attempts=market_provider_quota.attempts+1 WHERE market_provider_quota.attempts<%s RETURNING attempts',(provider,datetime.now(timezone.utc).date(),limit))
                allowed=cur.fetchone() is not None
        return allowed
    except Exception:
        return False
