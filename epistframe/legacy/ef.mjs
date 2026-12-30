// EpistFrame developer preview. No network or external modules.
import { openSync, readSync, closeSync, readFileSync } from 'node:fs';
import { deepStrictEqual } from 'node:assert/strict';

function load(path) {
  const fd = path === '-' ? 0 : openSync(path, 'r');
  const bytes = Buffer.alloc(129);
  let used = 0;
  try {
    while (used < bytes.length) {
      const n = readSync(fd, bytes, used, bytes.length - used);
      if (!n) break;
      used += n;
    }
    return bytes.subarray(0,used);
  } finally {
    if (fd !== 0) closeSync(fd);
  }
}

function read(bytes, role) {
  if (bytes.length > 128) throw Error();
  const line = bytes.toString('latin1').replace(/\r?\n$/, '');
  const parts = line.split(' ');
  if (parts.length !== 4 || parts[0] !== 'EF0' || parts[1] !== role ||
      !/^[A-Za-z0-9_-]{1,48}$/.test(parts[2]) ||
      !['done','open','unknown'].includes(parts[3])) throw Error();
  return parts;
}

function compare(left, right) {
  const [, , item, claim] = read(left, 'claim');
  let check = 'unknown';
  if (right !== null) {
    const other = read(right, 'check');
    if (other[2] !== item) throw Error();
    check = other[3];
  }
  const relation = [claim,check].includes('unknown') ? 'unknown' :
    claim === check ? 'agree' : 'disagree';
  return {item,claim,check,relation};
}

const args = process.argv.slice(2);
if (args.length === 4 && args[0] === '--emit') {
  try {
    const raw = Buffer.from('EF0 '+args.slice(1).join(' ')+'\n');
    const fields = read(raw,args[1]);
    if (!['claim','check'].includes(args[1]) || fields[2] !== args[2] || fields[3] !== args[3]) throw Error();
    process.stdout.write(raw);
  } catch {
    console.error('Invalid input');
    process.exitCode=2;
  }
} else if (args.length === 1 && args[0] === '--test') {
  const tests = JSON.parse(readFileSync(new URL('cases.json',import.meta.url),'utf8'));
  for (const [a,b,want] of tests) {
    let got;
    try { got = compare(Buffer.from(a), b === null ? null : Buffer.from(b)); }
    catch { got = null; }
    deepStrictEqual(got,want);
  }
  console.log('PASS',tests.length);
} else if (![1,2].includes(args.length) || args.every(v=>v==='-') && args.length===2) {
  console.error('Usage: ef.mjs CLAIM [CHECK] | --test');
  process.exitCode=1;
} else {
  try {
    const result = compare(load(args[0]), args.length===2 ? load(args[1]) : null);
    console.log(JSON.stringify(result));
  } catch {
    console.error('Invalid input');
    process.exitCode=2;
  }
}
