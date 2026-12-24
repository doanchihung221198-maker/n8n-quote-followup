"""Local stand-ins only. Synthetic data. Single-threaded for ordered state transitions."""
import json,sqlite3,sys
from http.server import BaseHTTPRequestHandler,HTTPServer
db=sqlite3.connect(sys.argv[1] if len(sys.argv)>1 else 'demo.sqlite')
db.executescript("""
CREATE TABLE IF NOT EXISTS records(kind TEXT,id TEXT,payload TEXT,PRIMARY KEY(kind,id));
CREATE TABLE IF NOT EXISTS quotes(id TEXT PRIMARY KEY,due INTEGER,stopped TEXT,drafted INTEGER);
""")
def record(kind,i,obj):
    value=json.dumps(obj,ensure_ascii=False)
    row=db.execute('SELECT payload FROM records WHERE kind=? AND id=?',(kind,i)).fetchone()
    if row: return 'SAME' if value==row[0] else 'CONFLICT'
    db.execute('INSERT INTO records VALUES(?,?,?)',(kind,i,value))
    return 'NEW'
def run(path,b):
    i=b.get('id')
    if b.get('action')=='REJECT':return b
    if path!='/quote':raise ValueError()
    now,event=b['now'],b['event']
    row=db.execute('SELECT due,stopped,drafted FROM quotes WHERE id=?',(i,)).fetchone()
    if event in ['reply','accepted','declined','unsubscribe','booked']:
        db.execute('INSERT INTO quotes VALUES(?,NULL,?,0) ON CONFLICT(id) DO UPDATE SET stopped=excluded.stopped',(i,event))
        db.execute("DELETE FROM records WHERE kind='draft' AND id=?",(i,))
        return dict(b,action='STOP',reason=event)
    if row and row[1]:return dict(b,action='BLOCKED',reason=row[1])
    if event=='open':
        if row:return dict(b,action='DUPLICATE')
        db.execute('INSERT INTO quotes VALUES(?,?,NULL,0)',(i,now+1440))
        return dict(b,action='SCHEDULE',due=now+1440)
    if not row:return dict(b,action='REVIEW')
    if row[2]:return dict(b,action='DUPLICATE')
    if now<row[0]:return dict(b,action='WAIT',due=row[0])
    draft=f'Hi, do you have any questions about quote {i}? I can clarify the scope or timing.'
    record('draft',i,draft)
    db.execute('UPDATE quotes SET drafted=1 WHERE id=?',(i,))
    return dict(b,action='DRAFT',draft=draft)
class Api(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            n=int(self.headers['Content-Length'])
            if not 0<n<8192:raise ValueError()
            with db: result=run(self.path,json.loads(self.rfile.read(n)))
            data=json.dumps(result).encode()
        except Exception:
            self.send_error(400);return
        self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(data)
HTTPServer(('127.0.0.1',18819),Api).serve_forever()
