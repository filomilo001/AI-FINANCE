"""Private gateway; deployment and shared team budget migration required."""
import os,json,hmac,sqlite3,datetime
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from copilot import respond
def reserve():
    # Disabled until all paid callers use the same authoritative ledger.
    if os.getenv('SHARED_LEDGER_READY')!='1':return False
    path=os.getenv('COPILOT_LEDGER_PATH')
    if not path:return False
    try:
        with sqlite3.connect(path,timeout=10,isolation_level=None) as db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('CREATE TABLE IF NOT EXISTS paid_attempts(id INTEGER PRIMARY KEY, day TEXT, caller TEXT)')
            day=datetime.datetime.now(datetime.timezone.utc).date().isoformat()
            total=db.execute('SELECT COUNT(*) FROM paid_attempts').fetchone()[0]
            daily=db.execute("SELECT COUNT(*) FROM paid_attempts WHERE day=? AND caller='copilot'",(day,)).fetchone()[0]
            if total>=100 or daily>=5:db.rollback();return False
            db.execute("INSERT INTO paid_attempts(day,caller) VALUES (?,'copilot')",(day,))
            db.commit();return True
    except sqlite3.Error:return False
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def reply(self,status,payload):
        body=json.dumps(payload,ensure_ascii=False).encode()
        self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
    def do_GET(self):
        if self.path=='/health':return self.reply(200,{'status':'ok','copilot_enabled':False if os.getenv('SHARED_LEDGER_READY')!='1' else os.getenv('ENABLE_COPILOT')=='1'})
        return self.reply(404,{'status':'not_found'})
    def do_POST(self):
        if self.path!='/copilot':return self.reply(404,{'status':'not_found'})
        token=os.getenv('COPILOT_ACCESS_TOKEN','')
        supplied=self.headers.get('Authorization','')
        if len(token)<32 or not hmac.compare_digest(supplied.encode(),('Bearer '+token).encode()):return self.reply(401,{'status':'unauthorized'})
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=8192:return self.reply(413,{'status':'input_limit'})
            self.connection.settimeout(10)
            payload=json.loads(self.rfile.read(length))
            with open(os.getenv('COPILOT_REPORT_PATH','state/report.json'),encoding='utf-8') as f:report=json.load(f)
            result=respond(payload.get('question'),report,reserve)
            return self.reply(200,result)
        except (ValueError,OSError,AttributeError):return self.reply(400,{'status':'invalid_or_unavailable'})
if __name__=='__main__':
    # Bind locally; expose only through an authenticated HTTPS reverse proxy.
    ThreadingHTTPServer((os.getenv('BIND_HOST','127.0.0.1'),int(os.getenv('PORT','8080'))),Handler).serve_forever()
