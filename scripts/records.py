"""Project records. Run without arguments for the latest request states."""
import argparse
from datetime import date
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
FILES = ('requests', 'sessions', 'versions')
STATES = {'planned', 'active', 'pending', 'done', 'superseded', 'cancelled'}


def path(name):
    return f'records/{name}.md'


def rows(name, content):
    lines = content.decode('utf-8').splitlines()
    start = next((i for i, line in enumerate(lines) if line.startswith('| ---')), None)
    if start is None or start == len(lines)-1 or not content.endswith(b'\n'):
        raise ValueError(f'{path(name)} must have a nonempty table ending in a newline')
    for line_number, line in enumerate(lines[start+1:], start+2):
        cells = [s.strip() for s in line[1:-1].split('|')]
        if not (line.startswith('|') and line.endswith('|') and len(cells)==6 and all(cells)):
            raise ValueError(f'{path(name)} line {line_number}: expected six nonempty cells')
        date.fromisoformat(cells[0])
        yield cells


def validate(snapshot):
    latest = {}
    for fields in rows('requests',snapshot['requests']):
        _, key, state, *_ = fields
        if not re.fullmatch(r'CR-\d{3,}',key) or state not in STATES:
            raise ValueError(f'Invalid request ID or state: {key} {state}')
        latest[key] = fields
    for name,index in [('sessions',3), ('versions',4)]:
        for fields in rows(name,snapshot[name]):
            for key in fields[index].split(','):
                if key.strip() not in latest:
                    raise ValueError(f'{path(name)} references unknown request {key}')
    return latest


def check_change(before, after, require_entry=True):
    for name, old in before.items():
        if not after.get(name,b'').startswith(old):
            raise ValueError(f'{path(name)} is append-only. Restore previous rows and append a correction.')
    validate(after)
    if require_entry and before.get('sessions') == after['sessions']:
        raise ValueError('Append a session event for this change in records/sessions.md.')


def snapshot(ref):
    """Use the Git index for staged checks and immutable trees for history."""
    def git(*args):
        return subprocess.check_output(['git',*args],cwd=ROOT)
    paths = [path(n) for n in FILES]
    if ref == '':
        found = git('ls-files','--',*paths)
    else:
        found = git('ls-tree','-r','--name-only',ref,'--',*paths)
    tracked = found.decode().splitlines()
    return {name:git('show',ref+':'+path(name)) for name in FILES if path(name) in tracked}


def staged():
    has_head = subprocess.run(['git','rev-parse','--verify','--quiet','HEAD'],
                              cwd=ROOT,stdout=subprocess.DEVNULL).returncode==0
    changed = subprocess.run(['git','diff','--cached','--quiet'],cwd=ROOT).returncode!=0
    check_change(snapshot('HEAD') if has_head else {},snapshot(''),changed)


def historical(commit,parents):
    # The initial introduction of these records is the enforcement boundary.
    prior = snapshot(parents[0]) if parents else {}
    current = snapshot(commit)
    if prior or current:
        check_change(prior,current,len(parents)<2)


def working():
    # Compare the working copy using the same LF representation as Git's index.
    return {n:(ROOT/path(n)).read_bytes().replace(b'\r\n',b'\n') for n in FILES}


def append(name,cells):
    if any(any(c in field for c in '|\n\r') for field in cells):
        raise ValueError('Use one line per event and no pipe characters.')
    entry = ('| '+' | '.join([date.today().isoformat(), *cells])+' |\n').encode()
    current = working()
    current[name] += entry
    validate(current)
    with (ROOT/path(name)).open('ab') as fp:
        fp.write(entry)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['status','open','check',*FILES],default='status',nargs='?')
    parser.add_argument('cells',nargs='*',help='Five quoted fields after the local date, in table order')
    args=parser.parse_args()
    try:
        if args.action in FILES:
            if len(args.cells)!=5:parser.error('Supply five fields in the order documented in records/README.md')
            append(args.action,args.cells)
        else:
            current=working()
            latest=validate(current)
            if args.action=='check':
                check_change(snapshot('HEAD'),current,False)
                print(f'Validated {len(latest)} requests and append-only working records.')
            else:
                for key,(_,_,state,version,scope,evidence) in latest.items():
                    if args.action=='status' or state in ('pending','planned','active'):
                        print(f'{key} [{state}] {version} - {scope} {evidence}')
    except ValueError as exc:
        parser.error(str(exc))
