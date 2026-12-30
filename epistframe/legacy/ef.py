"""EpistFrame developer preview. Compare two statements, offline."""
import json
import re
import sys
from pathlib import Path

def read_record(raw, role):
    if len(raw) > 128:
        raise ValueError
    match = re.fullmatch(rb'EF0 (claim|check) ([A-Za-z0-9_-]{1,48}) (done|open|unknown)(?:\r?\n)?', raw)
    if not match or match[1].decode() != role:
        raise ValueError
    return match[2].decode(), match[3].decode()

def compare(claim, check=None):
    item, said = read_record(claim, 'claim')
    seen = 'unknown'
    if check is not None:
        other, seen = read_record(check, 'check')
        if item != other:
            raise ValueError
    relation = 'unknown' if 'unknown' in (said, seen) else ('agree' if said == seen else 'disagree')
    return dict(item=item, claim=said, check=seen, relation=relation)

def load(name):
    if name == '-':
        return sys.stdin.buffer.read(129)
    with open(name, 'rb') as stream:
        return stream.read(129)

def main(args):
    if len(args) == 4 and args[0] == '--emit':
        try:
            raw = ('EF0 ' + ' '.join(args[1:]) + '\n').encode('ascii')
            item, state = read_record(raw, args[1])
            if [item, state] != args[2:]:
                raise ValueError
        except ValueError:
            print('Invalid input', file=sys.stderr)
            sys.exit(2)
        sys.stdout.buffer.write(raw)
        return
    if args == ['--test']:
        tests = json.loads(Path(__file__).with_name('cases.json').read_bytes())
        for i, (a,b,want) in enumerate(tests):
            try:
                got = compare(a.encode(), None if b is None else b.encode())
            except ValueError:
                got = None
            if got != want:
                sys.exit('Failed case '+str(i))
        print('PASS',len(tests))
        return
    if len(args) not in (1,2) or args.count('-') > 1:
        sys.exit('Usage: ef.py CLAIM [CHECK] | --test')
    try:
        result = compare(*(load(p) for p in args))
    except (OSError, ValueError):
        print('Invalid input',file=sys.stderr)
        sys.exit(2)
    sys.stdout.buffer.write((json.dumps(result,separators=(',',':'))+'\n').encode('ascii'))

if __name__ == '__main__':
    main(sys.argv[1:])
