from pathlib import Path
from difflib import SequenceMatcher
from functools import lru_cache
import subprocess, re, hashlib, json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs
from threading import Lock

ROOT = Path(__file__).resolve().parent
PORT = int(os.getenv('PORT', 8731))
lock = Lock()

@lru_cache(80)
def extract(path, stamp):
    data = path.read_bytes()
    if path.suffix.lower()=='.pdf':
        text = subprocess.run(['pdftotext','-enc','UTF-8','-layout','-','-'], input=data,
                              capture_output=True,check=True,timeout=30).stdout.decode()
    else:
        text = data.decode('utf-8-sig')
    lines=[]
    section='Front matter'
    for p,page in enumerate(text.split('\f'),1):
        for raw in page.splitlines():
            s=' '.join(raw.split())
            if not s or re.match(r'DocuSign Envelope ID:|Group IT . IT Development Policy$|Page \d+ of \d+.*©|Classification: Internal Company Use',s,re.I):
                continue
            if '...' not in s and (re.match(r'^\s*\d+(?:\.\d+)*\s{2,}[A-Z]',raw) or re.match(r'^#{1,5} |^Annex A ',s)):
                section=s.lstrip('# ')
            lines.append(dict(t=s,p=p,n=len(lines)+1,s=section))
    if not lines: raise ValueError('No selectable text. Run OCR before importing scanned PDFs.')
    version=re.search(r'(?i)\bVersion\s+(\d+(?:\.\d+)*)',text[:1200])
    return dict(id=hashlib.sha256(data).hexdigest(),file=path.name,lines=lines,
                name='v'+version[1] if version else path.stem)

def seed_example():
    """Copy the public sample once. Never write over an existing workspace."""
    from shutil import copytree
    source=ROOT/'examples'/'release-handbook'
    dest=ROOT/'projects'/'Release handbook'
    if source.is_dir() and not dest.exists() and not dest.is_symlink():
        copytree(source,dest)

def projects():
    return {**({'IT Development Policy':ROOT/'docs'} if (ROOT/'docs').is_dir() else {}),**{p.name:p for p in (ROOT/'projects').glob('*') if p.is_dir() and not p.is_symlink()}}

def documents(folder):
    if not folder.exists(): return []
    found={}
    for path in sorted(folder.iterdir()):
        if path.suffix.lower() in ('.pdf','.md','.txt') and path.is_file() and not path.is_symlink():
            d=extract(path,path.stat().st_mtime_ns)
            found[d['id']]=d
    return sorted(found.values(),key=lambda d:[int(x) if x.isdigit() else x.lower() for x in re.split(r'(\d+)',d['name'])])

def align(a,b):
    get=lambda lines:[l['t'] for l in lines]
    for op,i,j,k,m in SequenceMatcher(None,get(a),get(b),autojunk=False).get_opcodes():
        for n in range(max(j-i,m-k)):
            yield a[i+n] if i+n<j else None,b[k+n] if k+n<m else None

def compare(docs,base,target):
    a,b=docs[base]['lines'],docs[target]['lines']
    history={l['n']:[] for l in a}
    extras={}
    for idx,d in enumerate(docs):
        anchor=0
        for x,y in align(a,d['lines']):
            if x:
                anchor=x['n']
                history[anchor].append(y)
            else:
                extras.setdefault(anchor,{}).setdefault(idx,[]).append(y)
    rows=[]
    def emit(v):
        x,y=v[base],v[target]
        kind='same' if x and y and x['t']==y['t'] else 'edit' if x and y else 'add' if y else 'del' if x else 'other'
        line=y or x or next(filter(None,v))
        rows.append(dict(v=v,k=kind,s=line['s']))
    for i in range(len(a)+1):
        if i: emit(history[i])
        # Merge insertion sequences without reordering any revision's lines.
        slots=[]
        for idx,lines in extras.get(i,{}).items():
            texts=[next(filter(None,v))['t'] for v in slots]
            matcher=SequenceMatcher(None,texts,[l['t'] for l in lines],autojunk=False)
            merged=[]
            for op,start,end,k,m in matcher.get_opcodes():
                merged.extend(slots[start:end])
                if op=='equal':
                    for slot,line in zip(slots[start:end],lines[k:m]):
                        slot[idx]=line
                else:
                    for line in lines[k:m]:
                        slot=[None]*len(docs)
                        slot[idx]=line
                        merged.append(slot)
            slots=merged
        for slot in slots: emit(slot)
    return rows

def selection(docs,raw):
    ids=list(map(int,raw.split(','))) if raw else list(range(max(0,len(docs)-2),len(docs)))
    if len(set(ids))<2 or len(ids)!=len(set(ids)) or any(i<0 or i>=len(docs) for i in ids):
        raise ValueError('Select at least two distinct revisions.')
    return ids,[docs[i] for i in ids]

def upload(project,name,data):
    for value in [project,name]:
        if not re.fullmatch(r'[\w() .-]{1,150}',value) or value.startswith('.') or value.endswith(('.', ' ')):
            raise ValueError('Use letters, numbers, spaces, underscores, dots or hyphens.')
    if Path(name).suffix.lower() not in ('.pdf','.md','.txt'): raise ValueError('Unsupported file')
    folder=projects().get(project, ROOT/'projects'/project)
    if folder.is_symlink(): raise ValueError('Invalid folder')
    folder.mkdir(parents=True,exist_ok=True)
    path=folder/name
    with lock:
        with path.open('xb') as f: f.write(data)
        try: extract(path,path.stat().st_mtime_ns)
        except Exception:
            path.unlink()
            raise

class Handler(BaseHTTPRequestHandler):
    def reply(self,data,typ='application/json',status=200):
        if not isinstance(data,bytes): data=json.dumps(data).encode()
        self.send_response(status)
        self.send_header('Content-Type',typ)
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        try:
            host=self.headers.get('Host')
            if host not in (f'127.0.0.1:{PORT}',f'localhost:{PORT}'): raise ValueError('Invalid host')
            url=urlsplit(self.path)
            q={k:v[0] for k,v in parse_qs(url.query).items()}
            if self.command=='POST':
                if self.headers.get('Origin')!='http://'+host: raise ValueError('Invalid origin')
                size=int(self.headers['Content-Length'])
                if size>25000000: raise ValueError('Max 25 MB')
                body=self.rfile.read(size)
                if url.path=='/cases':
                    from evals import library
                    return self.reply(library.append(**json.loads(body)))
                if url.path=='/run':
                    from evals import bench
                    payload=json.loads(body)
                    return self.reply(bench.run(payload['models'],payload['pipelines'],True,payload.get('suite','synthetic')))
                if url.path=='/approve':
                    from evals import bench
                    bench.approve(**json.loads(body))
                    return self.reply(True)
                if url.path=='/upload':
                    upload(q['project'],q['name'],body)
                    return self.reply(True)
            elif url.path=='/dashboard':
                from evals import bench
                return self.reply(bench.dashboard(q.get('run'),int(q.get('page',1)),int(q.get('size',10)),
                                                  q.get('result','all'),int(q['item']) if 'item' in q else None))
            elif url.path=='/cases':
                from evals import library
                if 'suite' in q:return self.reply(library.read(q['suite']))
                return self.reply(library.suites())
            elif url.path in ('/reports','/training'):
                from evals import bench
                if url.path=='/training':
                    return self.reply(('\n'.join(bench.training())).encode(),'application/x-ndjson')
                return self.reply(dict(runs=bench.reports(),models=bench.agent.models(),cases=bench.cases(),private=bench.cases('private') if (bench.HERE/'private/cases.jsonl').exists() else [],pipelines=bench.PIPELINES))
            elif url.path=='/projects':
                with lock:
                    return self.reply([dict(name=name,docs=[dict(name=d['name'],file=d['file']) for d in documents(path)]) for name,path in projects().items()])
            elif url.path in ('/','/review','/home.js','/home.css','/evals/index.html','/evals/ui.js','/evals/cases.js','/evals/template.csv','/evals/dashboard.css','/app.js','/style.css','/icons.js'):
                file='node_modules/lucide/dist/umd/lucide.min.js' if url.path=='/icons.js' else 'index.html' if url.path=='/review' else url.path[1:] or 'home.html'
                return self.reply((ROOT/file).read_bytes(),{'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css','.csv':'text/csv; charset=utf-8'}[Path(file).suffix])
            import agent
            if url.path=='/models': return self.reply(agent.models())
            ps=projects()
            if not ps: raise ValueError('Create a project first')
            project=q.get('project',next(iter(ps)))
            with lock: docs=documents(ps[project])
            if url.path=='/source':
                file=ps[project]/docs[int(q['i'])]['file']
                return self.reply(file.read_bytes(),'application/pdf' if file.suffix.lower()=='.pdf' else 'text/plain; charset=utf-8')
            all_docs=[dict(name=d['name'],file=d['file']) for d in docs]
            ids,docs=selection(docs,q.get('ids'))
            a,b=0,len(docs)-1
            rows=compare(docs,a,b) if docs else []
            meta=[dict(name=d['name'],file=d['file']) for d in docs]
            if url.path=='/data': return self.reply(dict(project=project,projects=list(ps),catalog=all_docs,ids=ids,docs=meta,a=a,b=b,rows=rows))
            if url.path=='/ask' and self.command=='POST':
                options=json.loads(body)
                options['merged']=True
                return self.reply(agent.answer(rows,meta,a,b,**options))
            self.reply({},status=404)
        except Exception as e: self.reply(dict(error=str(e)),status=400)
    do_POST=do_GET

if __name__=='__main__':
    seed_example()
    ThreadingHTTPServer(('127.0.0.1',PORT),Handler).serve_forever()
