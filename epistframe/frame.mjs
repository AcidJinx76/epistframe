// EF1 offline client. Only built-in Node modules.
import {openSync, readSync, closeSync} from 'node:fs';
class Reject extends Error {}
const requireValid = (ok,code='E_INPUT') => { if (!ok) throw new Reject(code); };
const id = v => typeof v==='string' && /^[A-Za-z0-9_-]{1,64}$/.test(v);
function validate(row) {
  requireValid(Array.isArray(row) && row.length===10 && row[0]==='EF1');
  const [,mid,thread,item,kind,parent,state,ref,permission,text]=row;
  requireValid([mid,thread,item].every(id));
  if(kind==='claim') requireValid(parent===null);
  else requireValid(kind==='check' && id(parent) && parent!==mid);
  requireValid(['done','open','unknown'].includes(state));
  requireValid(ref===null || id(ref));
  requireValid(['allowed','denied','unknown'].includes(permission));
  requireValid(typeof text==='string' && text.length>0 && Buffer.byteLength(text)<=2048);
  requireValid(!/[\x00-\x1f\x7f-\x9f\uD800-\uDFFF]/u.test(text));
  return row;
}
function load(path) {
  const fd=path==='-'?0:openSync(path,'r');
  const data=Buffer.alloc(16385);
  let n=0;
  try {
    while(n<data.length) {
      const k=readSync(fd,data,n,data.length-n);
      if(k===0) break;
      n+=k;
    }
  } finally { if(path!=='-') closeSync(fd); }
  requireValid(n<data.length);
  const line=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true})
    .decode(data.subarray(0,n)).replace(/\r?\n$/, '');
  requireValid(!/[\r\n]/.test(line));
  return validate(JSON.parse(line));
}
function relation(a,b) {
  if(a==='unknown'||b==='unknown') return 'unknown';
  return a===b?'agree':'disagree';
}
function review(files) {
  requireValid(files.length>0 && files.length<=64 && files.filter(x=>x==='-').length<=1);
  const claim=load(files[0]);
  requireValid(claim[4]==='claim');
  const messages=new Map([[claim[1],JSON.stringify(claim)]]);
  const checks=[];
  let duplicates=0;
  for(const path of files.slice(1)) {
    const message=load(path), key=message[1], value=JSON.stringify(message);
    if(messages.has(key)) {
      requireValid(messages.get(key)===value,'E_ID_CONFLICT');
      duplicates++;
      continue;
    }
    requireValid(message[4]==='check' && message[5]===claim[1] &&
      message[2]===claim[2] && message[3]===claim[3],'E_LINK');
    messages.set(key,value);
    checks.push({message,work:relation(claim[6],message[6]),permission:relation(claim[8],message[8])});
  }
  return {claim,checks,duplicates,verifiedWork:'unknown',verifiedAuthority:'unknown',canAct:false,execute:false};
}
function run([cmd,...args]) {
  if(cmd==='read') return review(args);
  let mid,thread,item,state,ref,permission,text,parent=null;
  if(cmd==='claim') {
    requireValid(args.length===7);
    [mid,thread,item,state,ref,permission,text]=args;
  } else {
    requireValid(cmd==='check' && args.length===6);
    const original=load(args[0]);
    requireValid(original[4]==='claim');
    [,mid,state,ref,permission,text]=args;
    [,parent,thread,item]=original;
  }
  return validate(['EF1',mid,thread,item,cmd,parent,state,ref==='~'?null:ref,permission,text]);
}
try { process.stdout.write(JSON.stringify(run(process.argv.slice(2)))+'\n'); }
catch (e) { console.error(e instanceof Reject ? e.message : 'E_INPUT'); process.exitCode=2; }
