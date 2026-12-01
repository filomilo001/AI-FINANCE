"""Private gateway; deployment and shared team budget migration required."""
import os,json,hmac,uuid,datetime,urllib.request,threading
SLOTS=threading.BoundedSemaphore(8)
from postgres_budget import reserve as reserve_shared
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from copilot import respond
def reserve():
    # Disabled until all paid callers use the same authoritative ledger.
    if os.getenv('SHARED_LEDGER_READY')!='1':return False
    return reserve_shared('copilot',uuid.uuid4().hex)
class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(15)
    def log_message(self,*args):pass
    def reply(self,status,payload):
        body=json.dumps(payload,ensure_ascii=False).encode()
        self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Connection','close');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
    def do_GET(self):
        if self.path=='/health':return self.reply(200,{'status':'ok','copilot_enabled':False if os.getenv('SHARED_LEDGER_READY')!='1' else os.getenv('ENABLE_COPILOT')=='1'})
        return self.reply(404,{'status':'not_found'})
    def do_POST(self):
        if not SLOTS.acquire(blocking=False):return self.reply(503,{'status':'busy'})
        try:self.handle_private_post()
        finally:SLOTS.release()
    def handle_private_post(self):
        if self.path != '/budget/private-check' and self.path not in ('/memory/list','/memory/save','/memory/delete') and self.path not in ('/settings/team','/settings/get','/settings/propose','/settings/apply','/settings/history','/settings/restore') and self.path not in ('/missions/create','/missions/list','/missions/pending','/missions/finish','/catalog/status','/catalog/search','/copilot','/auth-check','/budget/reserve','/budget/check','/budget/migrate','/budget/validate','/budget/limits','/budget/activate'):return self.reply(404,{'status':'not_found'})
        token=os.getenv('TEAM_BUDGET_TOKEN' if self.path=='/settings/team' or self.path.startswith('/budget/') or self.path in ('/missions/pending','/missions/finish') else 'COPILOT_ACCESS_TOKEN','')
        supplied=self.headers.get('Authorization','')
        if len(token)<32 or not hmac.compare_digest(supplied.encode(),('Bearer '+token).encode()):return self.reply(401,{'status':'unauthorized'})
        if self.path=='/budget/check':
            try:
                import psycopg
                with psycopg.connect(os.environ['DATABASE_URL'],connect_timeout=5) as conn:
                    with conn.cursor() as cur:
                        cur.execute('SELECT 1')
                        return self.reply(200,{'status':'authenticated','database_connected':cur.fetchone()[0]==1,'paid_call':False})
            except Exception:return self.reply(503,{'status':'database_unavailable','paid_call':False})
        if self.path=='/catalog/status':
            return self.reply(200,{'status':'ok','provider':'Twelve Data','key_configured':bool(os.getenv('TWELVE_DATA_API_KEY')),'display_authorized':os.getenv('TWELVE_DATA_DISPLAY_RIGHTS_VERIFIED')=='1','network_test_performed':False})
        if self.path=='/auth-check':return self.reply(200,{'status':'authenticated','paid_call':False})
        try:
            if self.headers.get('Transfer-Encoding') or len(self.headers.get_all('Content-Length',[]))!=1:return self.reply(400,{'status':'invalid_framing'})
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=8192:return self.reply(413,{'status':'input_limit'})
            self.connection.settimeout(10)
            payload=json.loads(self.rfile.read(length))
            if not isinstance(payload,dict):return self.reply(400,{'status':'invalid_payload'})
            if self.path in ('/missions/create','/missions/list','/missions/pending','/missions/finish'):
                from private_missions import handle
                try:return self.reply(200,handle(self.path.rsplit('/',1)[1],payload))
                except (ValueError,TypeError,AttributeError):return self.reply(400,{'status':'invalid_mission'})
                except Exception:return self.reply(503,{'status':'mission_storage_unavailable'})
            if self.path in ('/settings/team','/settings/get','/settings/propose','/settings/apply','/settings/history','/settings/restore'):
                from private_settings import handle
                try:return self.reply(200,handle('get' if self.path=='/settings/team' else self.path.rsplit('/',1)[1],payload))
                except (ValueError,TypeError,KeyError,AttributeError):return self.reply(400,{'status':'invalid_setting_or_revision'})
                except Exception:return self.reply(503,{'status':'settings_storage_unavailable'})
            if self.path in ('/memory/list','/memory/save','/memory/delete'):
                from private_memory import handle
                try:return self.reply(200,handle(self.path.rsplit('/',1)[1],payload))
                except (ValueError,TypeError,AttributeError):return self.reply(400,{'status':'invalid_memory'})
                except Exception:return self.reply(503,{'status':'memory_unavailable'})
            if self.path=='/budget/private-check':
                try:
                    import psycopg
                    with psycopg.connect(os.environ['DATABASE_URL'],connect_timeout=5) as conn:
                        with conn.cursor() as cur:
                            cur.execute('CREATE TEMP TABLE private_probe (id integer PRIMARY KEY, value text) ON COMMIT DROP')
                            cur.execute("INSERT INTO private_probe VALUES (1,'probe')")
                            cur.execute("UPDATE private_probe SET value='updated' WHERE id=1")
                            cur.execute('SELECT value FROM private_probe WHERE id=1')
                            updated=cur.fetchone()[0]=='updated'
                            cur.execute('DELETE FROM private_probe WHERE id=1')
                            deleted=cur.rowcount==1
                        conn.rollback()
                    return self.reply(200,{'status':'ok' if updated and deleted else 'failed','paid_call':False,'services':{k:os.getenv('ENABLE_PRIVATE_'+k.upper())=='1' for k in ('memory','missions','settings')}})
                except Exception:return self.reply(503,{'status':'database_unavailable'})
            if self.path=='/catalog/search':
                if os.getenv('TWELVE_DATA_DISPLAY_RIGHTS_VERIFIED')!='1':return self.reply(200,{'status':'display_not_authorized','items':[],'total':0})
                from catalog_search import search
                return self.reply(200,search(payload.get('query',''),payload.get('category','actions'),payload.get('country',''),payload.get('offset',0),payload.get('limit',30)))
            if self.path=='/budget/activate':
                if os.getenv('ALLOW_LEDGER_ACTIVATION')!='1':return self.reply(403,{'status':'activation_disabled'})
                import psycopg
                with psycopg.connect(os.environ['DATABASE_URL'],connect_timeout=10) as conn:
                    with conn.cursor() as cur:
                        cur.execute('SELECT pg_advisory_xact_lock(7100526)')
                        cur.execute('SELECT count(*) FROM ai_budget_attempts')
                        total=cur.fetchone()[0]
                        if total>=100:return self.reply(409,{'status':'budget_exhausted'})
                        cur.execute('UPDATE ai_budget_config SET ready=true WHERE id=1')
                        if cur.rowcount!=1:raise ValueError('Missing config')
                return self.reply(200,{'status':'ready','reservations':total,'paid_call':False})
            if self.path=='/budget/limits':
                import psycopg
                from postgres_budget import reserve_in_transaction
                with psycopg.connect(os.environ['DATABASE_URL'],connect_timeout=10) as conn:
                    with conn.cursor() as cur:
                        cur.execute('SELECT pg_advisory_xact_lock(7100526)')
                        cur.execute('CREATE TEMP TABLE ai_budget_config (LIKE public.ai_budget_config INCLUDING ALL) ON COMMIT DROP')
                        cur.execute('CREATE TEMP TABLE ai_budget_attempts (LIKE public.ai_budget_attempts INCLUDING ALL) ON COMMIT DROP')
                        cur.execute('INSERT INTO ai_budget_config VALUES (1,false)')
                        day=datetime.datetime.now(datetime.timezone.utc).date()
                        disabled=not reserve_in_transaction(cur,'team','disabled',day)
                        cur.execute('UPDATE ai_budget_config SET ready=true')
                        team=all(reserve_in_transaction(cur,'team','t'+str(i),day) for i in range(4)) and not reserve_in_transaction(cur,'team','extra',day)
                        copilot=all(reserve_in_transaction(cur,'copilot','c'+str(i),day) for i in range(5)) and not reserve_in_transaction(cur,'copilot','extra',day)
                        cur.execute("INSERT INTO ai_budget_attempts SELECT 'old'||i, %s::date-1,'team' FROM generate_series(1,90) i",(day,))
                        global_ok=reserve_in_transaction(cur,'team','last',day+datetime.timedelta(days=1)) and not reserve_in_transaction(cur,'copilot','overflow',day+datetime.timedelta(days=1))
                    conn.rollback()
                return self.reply(200,{'status':'validated' if all((disabled,team,copilot,global_ok)) else 'failed','disabled':disabled,'team':team,'copilot':copilot,'global':global_ok,'paid_call':False})
            if self.path=='/budget/validate':
                import psycopg
                with psycopg.connect(os.environ['DATABASE_URL'],connect_timeout=10) as conn:
                    with conn.cursor() as cur:
                        cur.execute('SELECT pg_advisory_xact_lock(7100526)')
                        cur.execute('SELECT ready FROM ai_budget_config WHERE id=1')
                        row=cur.fetchone()
                        if not row or row[0]:return self.reply(409,{'status':'not_disabled'})
                        cur.execute('SELECT count(*) FROM ai_budget_attempts')
                        total=cur.fetchone()[0]
                        cur.execute('CREATE TEMP TABLE budget_probe (LIKE ai_budget_attempts INCLUDING ALL) ON COMMIT DROP')
                        cur.execute('INSERT INTO budget_probe SELECT * FROM ai_budget_attempts')
                        key='probe:'+uuid.uuid4().hex
                        cur.execute("INSERT INTO budget_probe VALUES (%s,CURRENT_DATE,'team')",(key,))
                        cur.execute("INSERT INTO budget_probe VALUES (%s,CURRENT_DATE,'team') ON CONFLICT DO NOTHING",(key,))
                        duplicate_blocked=cur.rowcount==0
                        cur.execute('SELECT count(*) FROM budget_probe')
                        count_ok=cur.fetchone()[0]==total+1
                    conn.rollback()
                return self.reply(200,{'status':'validated' if duplicate_blocked and count_ok else 'failed','reservations':total,'duplicate_blocked':duplicate_blocked,'count_ok':count_ok,'paid_call':False,'ready':False})
            if self.path=='/budget/migrate':
                if os.getenv('SHARED_LEDGER_READY')=='1':return self.reply(409,{'status':'migration_locked'})
                rows=payload.get('rows')
                if not isinstance(rows,list) or len(rows)>100:return self.reply(400,{'status':'invalid_rows'})
                validated=[]
                for row in rows:
                    day=datetime.date.fromisoformat(row['day'])
                    role=row['role']
                    if role not in ('analyst','critic','risk_research','experimenter'):return self.reply(400,{'status':'invalid_role'})
                    validated.append(('team:'+day.isoformat()+':'+role,day))
                import psycopg,pathlib
                with psycopg.connect(os.environ['DATABASE_URL'],connect_timeout=10) as conn:
                    with conn.cursor() as cur:
                        cur.execute('SELECT pg_advisory_xact_lock(7100526)')
                        cur.execute(pathlib.Path('server/budget_schema.sql').read_text().replace('BEGIN;','').replace('COMMIT;',''))
                        cur.execute('SELECT ready FROM ai_budget_config WHERE id=1')
                        if cur.fetchone()[0]:return self.reply(409,{'status':'migration_locked'})
                        for key,day in validated:
                            cur.execute("INSERT INTO ai_budget_attempts(request_id,day,caller) VALUES (%s,%s,'team') ON CONFLICT DO NOTHING",(key,day))
                        cur.execute('SELECT count(*) FROM ai_budget_attempts')
                        total=cur.fetchone()[0]
                return self.reply(200,{'status':'migrated_disabled','total':total,'paid_call':False})
            if self.path=='/budget/reserve':
                role=payload.get('role')
                if role not in ('analyst','critic','risk_research','experimenter'):return self.reply(400,{'status':'invalid_role'})
                day=datetime.datetime.now(datetime.timezone.utc).date().isoformat()
                allowed=reserve_shared('team','team:'+day+':'+role)
                return self.reply(200,{'reserved':allowed})
            if self.path!='/copilot':return self.reply(404,{'status':'not_found'})
            # Fetch current published simulation evidence rather than the deployment snapshot.
            with urllib.request.urlopen('https://raw.githubusercontent.com/filomilo001/AI-FINANCE/main/state/report.json',timeout=15) as source:
                raw=source.read(512000+1)
            if len(raw)>512000:return self.reply(503,{'status':'report_too_large'})
            report=json.loads(raw)
            if report.get('mode')!='simulation' or report.get('real_trading') is not False:
                return self.reply(503,{'status':'invalid_report'})
            memory=[]
            if os.getenv('ENABLE_PRIVATE_MEMORY')=='1':
                from private_memory import handle
                try:memory=handle('list',{}).get('items',[])
                except Exception:return self.reply(503,{'status':'memory_unavailable'})
            result=respond(payload.get('question'),report,reserve,payload.get('history'),memory)
            return self.reply(200,result)
        except (ValueError,OSError,AttributeError):return self.reply(400,{'status':'invalid_or_unavailable'})
if __name__=='__main__':
    # Bind locally; expose only through an authenticated HTTPS reverse proxy.
    ThreadingHTTPServer((os.getenv('BIND_HOST','127.0.0.1'),int(os.getenv('PORT','8080'))),Handler).serve_forever()
