"""EF1 offline client, Python standard library."""
import json
import re
import sys
from pathlib import Path

class Reject(ValueError):
    pass

def need(ok,code="E_INPUT"):
    if not ok:
        raise Reject(code)

def identifier(value):
    return isinstance(value,str) and re.fullmatch(r'[A-Za-z0-9_-]{1,64}',value)

def dump(value):
    return json.dumps(value,separators=(',',':'),ensure_ascii=False).encode('utf-8')+b'\n'

def validate(row):
    need(type(row) is list and len(row)==10)
    v,mid,thread,item,kind,parent,state,ref,perm,text=row
    need(v=='EF1' and all(map(identifier,[mid,thread,item])))
    need((kind=='claim' and parent is None) or
         (kind=='check' and identifier(parent) and mid!=parent))
    need(state in ('done','open','unknown') and (ref is None or identifier(ref)))
    need(perm in ('allowed','denied','unknown'))
    need(isinstance(text,str) and 1<=len(text.encode('utf8'))<=2048)
    need(not re.search(r'[\x00-\x1f\x7f-\x9f]',text))
    return row

def load(path):
    if path=='-':
        raw=sys.stdin.buffer.read(16385)
    else:
        with open(path,'rb') as f:
            raw=f.read(16385)
    need(len(raw)<=16384)
    raw=raw.removesuffix(b'\r\n') if raw.endswith(b'\r\n') else raw.removesuffix(b'\n')
    need(b'\r' not in raw and b'\n' not in raw)
    return validate(json.loads(raw.decode('utf8')))

def compare(x,y):
    if 'unknown' in (x,y):
        return 'unknown'
    return 'agree' if x==y else 'disagree'

def inspect(paths):
    base=load(paths[0])
    need(base[4]=='claim')
    seen={base[1]:base}
    checks=[]
    for path in paths[1:]:
        row=load(path)
        mid=row[1]
        if mid in seen:
            need(seen[mid]==row,'E_ID_CONFLICT')
            continue
        need(row[4]=='check' and row[2:4]==base[2:4] and row[5]==base[1],'E_LINK')
        checks.append(dict(message=row,work=compare(base[6],row[6]),
                           permission=compare(base[8],row[8])))
        seen[mid]=row
    return dict(claim=base,checks=checks,duplicates=len(paths)-len(seen),
                verifiedWork='unknown',verifiedAuthority='unknown',canAct=False,execute=False)

def main(args):
    cmd,*rest=args
    if cmd=='read':
        need(1<=len(rest)<=64 and rest.count('-')<=1)
        return inspect(rest)
    if cmd=='claim':
        mid,thread,item,state,ref,perm,text=rest
        parent=None
    elif cmd=='check':
        path,mid,state,ref,perm,text=rest
        base=load(path)
        need(base[4]=='claim')
        parent,thread,item=base[1:4]
    else:
        raise Reject("E_INPUT")
    return validate(['EF1',mid,thread,item,cmd,parent,state,None if ref=='~' else ref,perm,text])

if __name__=='__main__':
    try:
        sys.stdout.buffer.write(dump(main(sys.argv[1:])))
    except (ValueError,OSError,RecursionError) as e:
        print(str(e) if isinstance(e,Reject) else 'E_INPUT',file=sys.stderr)
        sys.exit(2)
