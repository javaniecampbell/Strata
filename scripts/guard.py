"""Shared staged-tree, commit and pull-request policy. Never print file contents."""
import json
import os
from pathlib import Path

if __package__:
    from . import records
else:
    import records
import re
import subprocess
import sys


def git(*args):
    return subprocess.check_output(['git', *args])


def message(text):
    if re.search(r'(?im)^\s*co-authored-by\s*:',text):
        raise ValueError('Remove co-author trailers.')
    if not re.match(r'^(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)(\([\w./-]+\))?!?: \S',text):
        raise ValueError('Use a Conventional Commit, for example feat(ui): add project search')


def scan(path,data):
    if re.search(r'(?i)^(docs/|projects/|evals/(runs|private)/|\.private/)|\.local\.|\.(pdf|docx?|pem|key|pfx|p12)$|(^|/)\.env|^evals/deployments\.json$|(^|/)approved.*\.jsonl$',path):
        raise ValueError('Private path: '+path)
    if data.startswith(b'%PDF-') or len(data)>2_000_000:
        raise ValueError('Document or oversized file: '+path)
    if path.startswith('assets/public/') and path.endswith('.png') and data.startswith(b'\x89PNG\r\n\x1a\n'):
        return
    if b'\0' in data or re.search(rb'(?i)(?:api[_-]?key|token|password)\s*[:=]\s*["\x27]?[A-Za-z0-9_+/-]{20,}|-----BEGIN (?:RSA )?PRIVATE KEY-----|[a-z0-9-]+\.(?:services\.ai|openai)\.azure\.com',data):
        raise ValueError('Check for sensitive data: '+path)


def index():
    records.staged()
    blocked=git('ls-files','-ci','--exclude-standard','-z').decode().strip('\0')
    if blocked:raise ValueError('Ignored files in index: '+blocked.replace('\0',', '))
    for path in filter(None,git('ls-files','-z').decode().split('\0')):
        data=git('show',':'+path)
        scan(path,data)
        if path.endswith('.py'):compile(data,path,'exec')
        if path.endswith(('.js','.cjs')):subprocess.run(['node','--check'],input=data,check=True)
        if path.endswith('.json'):json.loads(data)
        if path.endswith('.jsonl'):
            for line in data.splitlines():
                if line.strip():json.loads(line)
    subprocess.run(['git','diff','--cached','--check'],check=True)


def pr_range():
    if os.getenv('GITHUB_EVENT_NAME')=='pull_request':
        pr=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text(encoding='utf8'))['pull_request']
        message(pr['title'])
        return pr['base']['sha'],pr['head']['sha']
    if os.getenv('BUILD_REASON')=='PullRequest':
        parents=git('show','-s','--format=%P','HEAD').decode().split()
        if len(parents)!=2:raise ValueError('PR validation requires a merge checkout with full history.')
        return parents
    return None


def review(base,head):
    for rev in (base,head):
        if not re.fullmatch('[0-9a-f]{40,64}',rev):raise ValueError('Expected a full commit ID')
    subprocess.run(['git','diff','--check',base+'...'+head],check=True)
    for sha in git('rev-list',base+'..'+head).decode().split():
        try:
            parents=git('show','-s','--format=%P',sha).decode().split()
            records.historical(sha,parents)
            message(git('show','-s','--format=%B',sha).decode())
            paths=git('diff-tree','--root','-m','--no-commit-id','--name-only','--diff-filter=ACMRT','-r','-z',sha)
            for path in set(filter(None,paths.decode().split('\0'))):
                scan(path,git('show',sha+':'+path))
        except ValueError as exc:
            raise ValueError(sha[:10]+': '+str(exc)) from exc


if __name__=='__main__':
    try:
        if len(sys.argv)==1:index()
        elif sys.argv[1]=='--pr':
            pair=sys.argv[2:] or pr_range()
            if pair:review(*pair)
        else:message(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
    except ValueError as exc:
        sys.exit(str(exc))
