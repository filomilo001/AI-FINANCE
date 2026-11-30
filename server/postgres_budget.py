"""Authoritative shared budget. Requires psycopg and a migrated database."""
import os,datetime
def reserve_in_transaction(cur,caller,request_id,day):
    cur.execute('SELECT pg_advisory_xact_lock(7100526)')
    cur.execute('SELECT ready FROM ai_budget_config WHERE id=1')
    row=cur.fetchone()
    if not row or not row[0]:return False
    cur.execute('SELECT count(*) FROM ai_budget_attempts')
    if cur.fetchone()[0]>=100:return False
    cur.execute('SELECT count(*) FROM ai_budget_attempts WHERE day=%s AND caller=%s',(day,caller))
    if cur.fetchone()[0]>=(4 if caller=='team' else 5):return False
    cur.execute('INSERT INTO ai_budget_attempts(request_id,day,caller) VALUES (%s,%s,%s) ON CONFLICT DO NOTHING RETURNING request_id',(request_id,day,caller))
    return cur.fetchone() is not None
def reserve(caller,request_id):
    if caller not in ('team','copilot') or not request_id or len(request_id)>128:return False
    if os.getenv('SHARED_LEDGER_READY')!='1' or not os.getenv('DATABASE_URL'):return False
    try:
        import psycopg
        day=datetime.datetime.now(datetime.timezone.utc).date()
        with psycopg.connect(os.environ['DATABASE_URL'],connect_timeout=5) as conn:
            with conn.cursor() as cur:
                return reserve_in_transaction(cur,caller,request_id,day)
    except Exception:return False
