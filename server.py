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

def projects():
    return {'IT Development Policy':ROOT/'docs',**{p.name:p for p in (ROOT/'projects').glob('*') if p.is_dir() and not p.is_symlink()}}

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
                key=(anchor,y['t'])
                slots=extras.setdefault(key,[])
                if not slots or slots[-1][idx]: slots.append([None]*len(docs))
                slots[-1][idx]=y
    rows=[]
    def emit(v):
        x,y=v[base],v[target]
        kind='same' if x and y and x['t']==y['t'] else 'edit' if x and y else 'add' if y else 'del' if x else 'other'
        line=y or x or next(filter(None,v))
        rows.append(dict(v=v,k=kind,s=line['s']))
    bypos={}
    for (anchor,_),slots in extras.items():
        bypos.setdefault(anchor,[]).extend(slots)
    for i in range(len(a)+1):
        if i: emit(history[i])
        for v in sorted(bypos.get(i,[]),key=lambda v:v[target]['n'] if v[target] else 10**9): emit(v)
    return rows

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
                if url.path=='/run':
                    from evals import bench
                    payload=json.loads(body)
                    return self.reply(bench.run(payload['models'],payload['pipelines'],True))
                if url.path=='/approve':
                    from evals import bench
                    bench.approve(**json.loads(body))
                    return self.reply(True)
                if url.path=='/upload':
                    upload(q['project'],q['name'],body)
                    return self.reply(True)
            elif url.path in ('/reports','/training'):
                from evals import bench
                if url.path=='/training':
                    return self.reply(('\n'.join(bench.training())).encode(),'application/x-ndjson')
                return self.reply(dict(runs=bench.reports(),models=bench.agent.models(),cases=bench.cases(),pipelines=bench.PIPELINES))
            elif url.path in ('/','/evals/index.html','/evals/ui.js','/evals/dashboard.css','/app.js','/style.css','/icons.js'):
                file='node_modules/lucide/dist/umd/lucide.min.js' if url.path=='/icons.js' else url.path[1:] or 'index.html'
                return self.reply((ROOT/file).read_bytes(),{'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css'}[Path(file).suffix])
            import agent
            if url.path=='/models': return self.reply(agent.models())
            ps=projects()
            project=q.get('project',next(iter(ps)))
            with lock: docs=documents(ps[project])
            if url.path=='/source':
                file=ps[project]/docs[int(q['i'])]['file']
                return self.reply(file.read_bytes(),'application/pdf' if file.suffix.lower()=='.pdf' else 'text/plain; charset=utf-8')
            a,b=int(q.get('a',max(0,len(docs)-2))),int(q.get('b',max(0,len(docs)-1)))
            rows=compare(docs,a,b) if docs else []
            meta=[dict(name=d['name'],file=d['file']) for d in docs]
            if url.path=='/data': return self.reply(dict(project=project,projects=list(ps),docs=meta,a=a,b=b,rows=rows))
            if url.path=='/ask' and self.command=='POST':
                return self.reply(agent.answer(rows,meta,a,b,**json.loads(body)))
            self.reply({},status=404)
        except Exception as e: self.reply(dict(error=str(e)),status=400)
    do_POST=do_GET

if __name__=='__main__':
    ThreadingHTTPServer(('127.0.0.1',PORT),Handler).serve_forever()

