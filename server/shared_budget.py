"""Shared ledger contract. Requires one authoritative durable database."""
import sqlite3,datetime
def reserve(path,caller,request_id):
    if caller not in ('team','copilot') or not request_id or len(request_id)>128:return False
    day=datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    try:
        with sqlite3.connect(path,timeout=10,isolation_level=None) as db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('CREATE TABLE IF NOT EXISTS shared_attempts(request_id TEXT PRIMARY KEY, day TEXT, caller TEXT)')
            total=db.execute('SELECT COUNT(*) FROM shared_attempts').fetchone()[0]
            daily=db.execute('SELECT COUNT(*) FROM shared_attempts WHERE day=? AND caller=?',(day,caller)).fetchone()[0]
            # Conservative accounting provision, not a provider-enforced spending cap.
            if total>=100 or daily>=(4 if caller=='team' else 5):
                db.rollback();return False
            cur=db.execute('INSERT OR IGNORE INTO shared_attempts VALUES (?,?,?)',(request_id,day,caller))
            if cur.rowcount!=1:db.rollback();return False
            db.commit();return True
    except sqlite3.Error:return False
