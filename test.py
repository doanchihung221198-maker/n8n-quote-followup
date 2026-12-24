import json,sqlite3,sys,subprocess,tempfile,time,os
from pathlib import Path
from urllib.request import urlopen,Request
os.chdir(Path(__file__).parent)
if not __debug__: raise RuntimeError('Use normal Python mode')
cases=json.loads(Path('cases.json').read_text())
def service():
 p=subprocess.Popen([sys.executable,'mock.py',db]);time.sleep(.35)
 assert p.poll() is None
 return p
with tempfile.TemporaryDirectory() as tmp:
 db=tmp+'/fixture.db';p=service();results=[]
 try:
  for index,(k,label,body,want) in enumerate(cases):
   if index in (3,12,26):p.terminate();p.wait();p=service()
   req=Request('http://127.0.0.1:18019/webhook/lab19-'+str(k),data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
   with urlopen(req,timeout=25) as r:res=json.load(r)
   print(index,label,res,flush=True)
   assert res['action']==want,(want,res)
   results.append(dict(flow=k,case=label,input=body,expected=want,actual=res))
  records=sqlite3.connect(db).execute('SELECT kind,id,payload FROM records ORDER BY kind,id').fetchall()
  saved={(t,i):json.loads(v) for t,i,v in records}
  assert list(saved)==[('draft','Q8')] and 'Q8' in saved['draft','Q8']
  Path('proof').mkdir(exist_ok=True)
  Path('proof/results.json').write_text(json.dumps(results,indent=2))
  Path('proof/records.json').write_text(json.dumps([dict(kind=t,id=i,value=json.loads(v)) for t,i,v in records],indent=2))
  print(len(results),'PASS')
 finally:p.terminate();p.wait()
