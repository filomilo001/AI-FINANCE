import os,json
from copilot_settings import DEFAULTS,propose,apply
def handle(action,payload):
    if os.getenv('ENABLE_PRIVATE_SETTINGS')!='1':return {'status':'disabled'}
    import psycopg
    with psycopg.connect(os.environ['DATABASE_URL'],connect_timeout=5) as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT pg_advisory_xact_lock(7100528)')
            cur.execute('CREATE TABLE IF NOT EXISTS private_settings (id integer PRIMARY KEY CHECK(id=1), revision integer NOT NULL, settings jsonb NOT NULL)')
            cur.execute('CREATE TABLE IF NOT EXISTS private_settings_history (revision integer PRIMARY KEY, changed_at timestamptz NOT NULL DEFAULT now(), setting text NOT NULL, previous jsonb NOT NULL, value jsonb NOT NULL)')
            cur.execute("INSERT INTO private_settings VALUES (1,0,%s::jsonb) ON CONFLICT DO NOTHING",(json.dumps(DEFAULTS),))
            cur.execute('SELECT revision,settings FROM private_settings WHERE id=1 FOR UPDATE')
            revision,current=cur.fetchone()
            if action=='get':return {'status':'ok','revision':revision,'settings':current}
            if action=='history':
                cur.execute('SELECT revision,changed_at,setting,previous,value FROM private_settings_history ORDER BY revision DESC LIMIT 50')
                return {'status':'ok','history':[dict(revision=a,changed_at=b.isoformat(),key=c,previous=d,value=e) for a,b,c,d,e in cur.fetchall()]}
            if action=='restore':
                target=payload.get('target_revision')
                if type(target) is not int:raise ValueError('Invalid revision')
                cur.execute('SELECT setting,previous FROM private_settings_history WHERE revision=%s',(target,))
                row=cur.fetchone()
                if not row:raise ValueError('Unknown revision')
                key,value=row
            elif action in ('propose','apply'):key,value=payload.get('key'),payload.get('value')
            else:raise ValueError('Unknown action')
            proposal=propose(current,key,value,revision)
            if action=='propose':return {'status':'confirmation_required','proposal':proposal}
            if type(payload.get('revision')) is not int or payload['revision']!=revision:raise ValueError('Revision mismatch')
            updated,next_revision=apply(current,proposal,revision,payload.get('confirmed'))
            cur.execute('UPDATE private_settings SET revision=%s,settings=%s::jsonb WHERE id=1',(next_revision,json.dumps(updated)))
            cur.execute('INSERT INTO private_settings_history(revision,setting,previous,value) VALUES (%s,%s,%s::jsonb,%s::jsonb)',(next_revision,key,json.dumps(proposal['previous']),json.dumps(proposal['value'])))
            return {'status':'saved','revision':next_revision,'settings':updated}
