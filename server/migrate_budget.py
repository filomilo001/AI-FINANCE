import os,sqlite3, pathlib
def migrate():
    import psycopg
    with sqlite3.connect('file:state/paper.db?mode=ro',uri=True) as old:
        exists=old.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='ai_attempts'").fetchone()
        rows=old.execute('SELECT day,role FROM ai_attempts').fetchall() if exists else []
    with psycopg.connect(os.environ['DATABASE_URL'],connect_timeout=10) as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT pg_advisory_xact_lock(7100526)')
            cur.execute(pathlib.Path('server/budget_schema.sql').read_text().replace('BEGIN;','').replace('COMMIT;',''))
            cur.execute('UPDATE ai_budget_config SET ready=false WHERE id=1')
            for day,role in rows:
                cur.execute("INSERT INTO ai_budget_attempts(request_id,day,caller) VALUES (%s,%s,'team') ON CONFLICT DO NOTHING",('team:'+day+':'+role,day))
            cur.execute('SELECT count(*) FROM ai_budget_attempts')
            print('Imported ledger total:',cur.fetchone()[0])
    print('Ledger remains disabled pending verification')
if __name__=='__main__':migrate()
