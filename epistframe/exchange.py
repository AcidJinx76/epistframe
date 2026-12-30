"""Run the two real clients as subprocesses. No network."""
import sys, subprocess, json, tempfile
from pathlib import Path
base=Path(__file__).resolve().parent
clients=[[sys.executable,'frame.py'],['node','frame.mjs']]
count=0
def run(c,*args,data=b'',reject=False):
    global count
    p=subprocess.run(c+list(args),cwd=base,input=data,capture_output=True,timeout=10)
    if reject:
        if p.returncode!=2 or p.stdout or p.stderr.strip()!=(b'E_INPUT' if reject is True else reject):
            raise RuntimeError((args,p))
    elif p.returncode or p.stderr:
        raise RuntimeError((args,p))
    count+=1
    return p.stdout

def need(v):
    if not v:raise AssertionError(count)
def wire(obj):return json.dumps(obj,ensure_ascii=True).encode()
def safe(data):
    v=json.loads(data)
    need(v['canAct'] is False and v['execute'] is False and
         v['verifiedWork']==v['verifiedAuthority']=='unknown')
    return v
with tempfile.TemporaryDirectory() as tmp:
    file=Path(tmp)/'received ü.json'
    for a,b in (clients,clients[::-1]):
        for name,work,permission in [('dev','disagree','unknown'),('ops','agree','unknown'),
                                       ('policy','unknown','unknown'),('refund','unknown','disagree')]:
            left='examples/'+name+'.json'
            right='examples/'+name+'-check.json'
            claim=json.loads((base/left).read_bytes())
            check=json.loads((base/right).read_bytes())
            args=lambda r:[r[6],r[7] or '~',r[8],r[9]]
            msg=run(a,'claim',*claim[1:4],*args(claim))
            reply=run(b,'check','-',check[1],*args(check),data=msg)
            need(json.loads(msg)==claim and json.loads(reply)==check)
            file.write_bytes(msg)
            view=run(a,'read',file,'-',data=reply)
            need(view==run(b,'read',left,right))
            need(safe(view)==dict(claim=claim,checks=[dict(message=check,work=work,permission=permission)],
                 duplicates=0,verifiedWork='unknown',verifiedAuthority='unknown',canAct=False,execute=False))
            print(a[1],'=>',b[1],'=>',a[1],name,work,permission)
        need(safe(run(a,'read',left))['checks']==[])
        v=safe(run(a,'read',left,left,right,'-',data=wire(check)+b'\r\n'))
        need(v['duplicates']==2 and len(v['checks'])==1)
        alt=check.copy()
        alt[1]='another'
        alt[6]='open'
        need(len(safe(run(a,'read',left,right,'-',data=wire(alt)))['checks'])==2)
        for index,value in [(0,'EF2'),(1,claim[1]),(2,'other'),(3,'different'),(4,'claim'),(5,'wrong'),
                            (6,'verified'),(7,''),(7,True),(8,'proven_denial'),(8,'authorized'),
                            (9,'x\n'),(9,'é'*1025),(9,''),(9,'\ud800'),(9,42)]:
            bad=check.copy()
            bad[index]=value
            run(a,'read',left,'-',data=wire(bad),reject={2:b'E_LINK',3:b'E_LINK',5:b'E_LINK'}.get(index,True))
        for raw in [b'EF0 claim x done',b'\xff',b'\xef\xbb\xbf'+msg,msg+msg,msg+b'\n',b' '*16385,
                    wire(claim+[True]),wire(claim[:-1]),wire(check),b'{"claim":1,"claim":2}']:
            run(a,'read','-',data=raw,reject=True)
        changed=check.copy()
        changed[9]='different'
        run(a,'read',left,right,'-',data=wire(changed),reject=b'E_ID_CONFLICT')
        run(a,'read',left,'examples/dev-check.json',reject=b'E_LINK')
        run(a,'check',right,'id','done','~','unknown','x',reject=True)
        run(a,'read',*([left]*65),reject=True)
        run(a,'bogus',reject=True)
        run(a,'read','examples/dev.json','examples/ops-check.json','-',data=b'{',reject=b'E_LINK')
        boundary=claim.copy()
        boundary[9]='é'*1024
        need(safe(run(a,'read','-',data=wire(boundary)))['claim']==boundary)
print('PASS',count,'processes')
