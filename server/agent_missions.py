import sqlite3,uuid
from datetime import datetime,timezone
ROLES={'analyst','critic','risk_research','experimenter'}
def init(db):
    db.execute("CREATE TABLE IF NOT EXISTS agent_missions(id TEXT PRIMARY KEY, role TEXT NOT NULL, instruction TEXT NOT NULL, created_at TEXT NOT NULL, status TEXT NOT NULL, result TEXT)")
def enqueue(db,role,instruction,confirmed=False):
    if confirmed is not True or role not in ROLES or not isinstance(instruction,str) or not 1<=len(instruction.strip())<=500:
        raise ValueError('Invalid or unconfirmed research mission')
    init(db)
    if db.execute("SELECT COUNT(*) FROM agent_missions WHERE status='queued'").fetchone()[0]>=20:
        raise ValueError('Queue full')
    mid=uuid.uuid4().hex
    db.execute("INSERT INTO agent_missions VALUES (?,?,?,?,?,NULL)",(mid,role,instruction.strip(),datetime.now(timezone.utc).isoformat(),'queued'))
    return mid
def pending(db,role):
    init(db)
    row=db.execute("SELECT id,instruction FROM agent_missions WHERE role=? AND status='queued' ORDER BY created_at,id LIMIT 1",(role,)).fetchone()
    return {'id':row[0],'instruction':row[1]} if row else None
def finish(db,mid,result,completed=False):
    init(db)
    if completed is not True or not isinstance(result,str) or not result.strip():return False
    return db.execute("UPDATE agent_missions SET status='completed',result=? WHERE id=? AND status='queued'",(result[:4000],mid)).rowcount==1
