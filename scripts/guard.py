"""Validate the Git index, including content added with git add --force."""
import re
import subprocess
import sys
from pathlib import Path

def git(*args):
    return subprocess.check_output(['git', *args])

if len(sys.argv)>1:
    msg=Path(sys.argv[1]).read_text(encoding='utf-8-sig')
    if re.search(r'(?im)^\s*co-authored-by\s*:',msg):
        sys.exit('Remove co-author trailers.')
    if not re.match(r'^(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)(\([\w./-]+\))?!?: \S',msg):
        sys.exit('Use a Conventional Commit, for example feat(ui): add project search')
    sys.exit()

paths=git('ls-files','-z').decode().strip('\0').split('\0')
blocked=git('ls-files','-ci','--exclude-standard','-z').decode().strip('\0')
if blocked:
    sys.exit('Ignored files in index: '+blocked.replace('\0',', '))
for path in filter(None,paths):
    if re.search(r'(?i)^(docs/|projects/|evals/(runs|private)/|\.private/)|\.local\.|\.pdf$|\.docx?$|^\.env|^evals/deployments\.json$',path):
        sys.exit('Private path: '+path)
    data=git('show',':'+path)
    if data.startswith(b'%PDF-') or len(data)>2_000_000:
        sys.exit('Document or oversized file: '+path)
    if path.startswith('assets/public/') and path.endswith('.png'):
        continue
    if b'\0' in data or re.search(rb'(?i)(?:api[_-]?key|token|password)\s*[:=]\s*["\x27]?[A-Za-z0-9_+/-]{20,}|-----BEGIN (?:RSA )?PRIVATE KEY-----|[a-z0-9-]+\.(?:services\.ai|openai)\.azure\.com',data):
        sys.exit('Check for sensitive data: '+path)
    if path.endswith('.py'):
        compile(data,path,'exec')
    if path.endswith(('.js','.cjs')):
        subprocess.run(['node','--check'],input=data,check=True)
