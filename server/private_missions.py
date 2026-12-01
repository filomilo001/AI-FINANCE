import os,uuid
ROLES={'analyst','critic','risk_research','experimenter'}
def handle(action,payload):
    if os.getenv('ENABLE_PRIVATE_MISSIONS')!='1':return {'status':'disabled','paid_call':False}
    import psycopg
    if action=='create':
        role=payload.get('role');instruction=payload.get('instruction');mid=payload.get('request_id')
        if payload.get('confirmed') is not True or not isinstance(role,str) or role not in ROLES or not isinstance(instruction,str) or not 1<=len(instruction.strip())<=500:raise ValueError('Invalid mission')
        mid=str(uuid.UUID(mid))
    with psycopg.connect(os.environ['DATABASE_URL'],connect_timeout=5) as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT pg_advisory_xact_lock(7100527)')
            cur.execute("CREATE TABLE IF NOT EXISTS private_missions (id uuid PRIMARY KEY, role text NOT NULL, instruction text NOT NULL, created_at timestamptz NOT NULL DEFAULT now(), status text NOT NULL DEFAULT 'queued', result text)")
            if action=='create':
                cur.execute('SELECT role,instruction FROM private_missions WHERE id=%s',(mid,))
                old=cur.fetchone()
                if old:
                    if old!=(role,instruction.strip()):raise ValueError('Conflicting request')
                else:
                    cur.execute("SELECT count(*) FROM private_missions WHERE status='queued'")
                    if cur.fetchone()[0]>=20:return {'status':'queue_full','paid_call':False}
                    cur.execute('INSERT INTO private_missions(id,role,instruction) VALUES (%s,%s,%s)',(mid,role,instruction.strip()))
                return {'status':'queued','id':mid,'paid_call':False}
            if action=='pending':
                role=payload.get('role')
                if role not in ROLES:raise ValueError('Invalid role')
                cur.execute("SELECT id,instruction FROM private_missions WHERE role=%s AND status='queued' ORDER BY created_at,id LIMIT 1",(role,))
                row=cur.fetchone()
                return {'status':'ok','mission':{'id':str(row[0]),'instruction':row[1]} if row else None}
            if action=='finish':
                role=payload.get('role');mid=str(uuid.UUID(payload.get('id')));result=payload.get('result')
                if role not in ROLES or not isinstance(result,str) or not 1<=len(result.strip())<=4000 or payload.get('completed') is not True:raise ValueError('Invalid result')
                cur.execute("UPDATE private_missions SET status='completed',result=%s WHERE id=%s AND role=%s AND status='queued'",(result,mid,role))
                return {'status':'completed' if cur.rowcount==1 else 'not_updated'}
            if action=='list':
                cur.execute('SELECT id,role,instruction,created_at,status,result FROM private_missions ORDER BY created_at DESC LIMIT 50')
                return {'status':'ok','missions':[dict(id=str(a),role=b,instruction=c,created_at=d.isoformat(),status=e,result=f) for a,b,c,d,e,f in cur.fetchall()],'paid_call':False}
            raise ValueError('Unknown action')
