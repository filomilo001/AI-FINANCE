import os,uuid
def handle(action,payload):
    if os.getenv('ENABLE_PRIVATE_MEMORY')!='1':return {'status':'disabled'}
    import psycopg
    with psycopg.connect(os.environ['DATABASE_URL'],connect_timeout=5) as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT pg_advisory_xact_lock(7100529)')
            cur.execute('CREATE TABLE IF NOT EXISTS private_memory (id uuid PRIMARY KEY, instruction text NOT NULL, updated_at timestamptz NOT NULL DEFAULT now())')
            if action=='list':
                cur.execute('SELECT id,instruction FROM private_memory ORDER BY updated_at DESC LIMIT 20')
                return {'status':'ok','items':[{'id':str(a),'instruction':b} for a,b in cur.fetchall()]}
            if payload.get('confirmed') is not True:raise ValueError('Confirmation required')
            mid=str(uuid.UUID(payload.get('id')))
            if action=='delete':
                cur.execute('DELETE FROM private_memory WHERE id=%s',(mid,))
                return {'status':'deleted' if cur.rowcount else 'not_found'}
            if action!='save':raise ValueError('Invalid action')
            instruction=payload.get('instruction')
            if not isinstance(instruction,str) or not 1<=len(instruction.strip())<=300:raise ValueError('Invalid instruction')
            cur.execute('SELECT count(*) FROM private_memory WHERE id<>%s',(mid,))
            if cur.fetchone()[0]>=20:return {'status':'limit'}
            cur.execute('INSERT INTO private_memory(id,instruction) VALUES (%s,%s) ON CONFLICT(id) DO UPDATE SET instruction=excluded.instruction,updated_at=now()',(mid,instruction.strip()))
            return {'status':'saved','id':mid}
