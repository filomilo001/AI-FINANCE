import sqlite3,json
from engine import step
STRATEGIES=('momentum','contrarian','benchmark')
def initialize(db):
    db.execute('CREATE TABLE IF NOT EXISTS portfolios (asset TEXT, strategy TEXT, state TEXT NOT NULL, PRIMARY KEY(asset,strategy))')
    db.execute('CREATE TABLE IF NOT EXISTS observations (asset TEXT, strategy TEXT, stamp INTEGER, state TEXT NOT NULL, PRIMARY KEY(asset,strategy,stamp))')
def record(path,quotes):
    with sqlite3.connect(path,timeout=30,isolation_level=None) as db:
        initialize(db)
        db.execute('BEGIN IMMEDIATE')
        try:
            for asset in ('bitcoin','ethereum'):
                p=quotes[asset]
                for strategy in STRATEGIES:
                    row=db.execute('SELECT state FROM portfolios WHERE asset=? AND strategy=?',(asset,strategy)).fetchone()
                    old=json.loads(row[0]) if row else {}
                    new=step(old,p['chf'],p['last_updated_at'],strategy)
                    if new==old: continue
                    state=json.dumps(new,allow_nan=False)
                    db.execute('INSERT INTO observations VALUES (?,?,?,?)',(asset,strategy,new['stamp'],state))
                    db.execute('INSERT INTO portfolios VALUES (?,?,?) ON CONFLICT(asset,strategy) DO UPDATE SET state=excluded.state',(asset,strategy,state))
            db.commit()
        except Exception:
            db.rollback()
            raise
def snapshot(path):
    with sqlite3.connect(path) as db:
        initialize(db)
        return [dict(asset=a,strategy=s,**json.loads(v)) for a,s,v in db.execute('SELECT asset,strategy,state FROM portfolios ORDER BY asset,strategy')]
