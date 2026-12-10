"""Hash-chained audit log in PostgreSQL, shared by many servers."""
import hashlib, json, threading, psycopg2
from core import Audit

class PgAudit(Audit):
    def __init__(self, url):
        self.db = psycopg2.connect(url); self.db.autocommit = True; self.lock = threading.Lock()
        with self.db.cursor() as c: c.execute("create table if not exists audit(id bigserial primary key, entry text not null)")
        self.reload()
    def reload(self):
        with self.db.cursor() as c: c.execute("select entry from audit order by id"); self.log = [json.loads(r[0]) for r in c.fetchall()]
    def add(self, **e):
        with self.lock, self.db.cursor() as c:
            c.execute("select pg_advisory_lock(7)")  # one chain writer at a time, across servers
            try:
                c.execute("select entry from audit order by id desc limit 1"); row = c.fetchone()
                e["prev_hash"] = json.loads(row[0])["entry_hash"] if row else "0" * 64
                e["entry_hash"] = hashlib.sha256(json.dumps(e, sort_keys=True).encode()).hexdigest()
                c.execute("insert into audit(entry) values (%s)", (json.dumps(e),)); self.log.append(e)
            finally: c.execute("select pg_advisory_unlock(7)")
    def verify(self):
        self.reload(); return super().verify()
