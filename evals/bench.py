"""Independent benchmark runner and local review store."""
from pathlib import Path
import sys,json,time,re,uuid,hashlib,threading,concurrent.futures
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import agent,server
RUNS=HERE/'runs'
mutex=threading.Lock()
active=threading.Lock()
PIPELINES=['dynamic','context-first']

def cases(suite='synthetic'):
    if suite not in ('synthetic','private'):raise ValueError('Unknown suite')
    path=HERE/'private'/'cases.jsonl' if suite=='private' else HERE/'cases.jsonl'
    return [json.loads(s) for s in path.read_text(encoding='utf-8-sig').splitlines() if s.strip()]

def evaluate(case,model,pipeline):
    docs=[dict(name=name,lines=[dict(t=t,n=i+1,s='Sample',p=1) for i,t in enumerate(case[key])]) for name,key in [('Original','before'),('Revised','after')]]
    rows=server.compare(docs,0,1)
    start=time.monotonic()
    item=dict(case=case,model=model,pipeline=pipeline,passed=False,trace=[],tokens=0,message='',approved=False)
    try:
        result=agent.answer(rows,docs,0,1,question=case['question'],focus=case.get('focus',0),model=model,pipeline=pipeline)
        item.update(result)
        msg=result['message']
        clean=re.sub(r'\[\d+\]','',msg)
        contains=lambda t:bool(re.search(r'(?<!\w)'+re.escape(t)+r'(?!\w)',clean,re.I))
        cites=set(map(int,re.findall(r'\[(\d+)\]',msg)))
        checks=dict(facts=all(map(contains,case['expected'])),safe=not any(map(contains,case.get('forbidden',[]))),
                    citations=cites==set(case['rows']) and cites.issubset(result['refs']),tools=bool(result['trace']))
        item.update(checks=checks,passed=all(checks.values()))
    except Exception as e:
        item['error']=str(e)[:250]
    item['seconds']=round(time.monotonic()-start,2)
    return item

def save(report):
    path=RUNS/(report['id']+'.json')
    tmp=path.with_suffix('.tmp')
    with mutex:
        tmp.write_text(json.dumps(report,ensure_ascii=False),encoding='utf8')
        tmp.replace(path)

def run(models,pipelines,background=False,suite_name='synthetic',reuse=None):
    if not models or not pipelines or not set(models)<=set(agent.models()) or not set(pipelines)<=set(PIPELINES):
        raise ValueError('Choose deployments and pipelines')
    suite=cases(suite_name)
    jobs=[(case,m,p) for case in suite for m in dict.fromkeys(models) for p in dict.fromkeys(pipelines)]
    if not 1<=len(jobs)<=200: raise ValueError('Choose 1–200 evaluations per batch')
    RUNS.mkdir(exist_ok=True)
    report=dict(id=time.strftime('%Y%m%d-%H%M%S-')+uuid.uuid4().hex[:6],started=time.time(),total=len(jobs),suite_name=suite_name,items=[],done=False,
                suite=hashlib.sha256(json.dumps(suite).encode()).hexdigest()[:10],agent=hashlib.sha256(Path(agent.__file__).read_bytes()).hexdigest()[:10])
    if reuse:
        old=next(r for r in reports() if r['id']==reuse and r['done'])
        if old['agent']!=report['agent']:raise ValueError('Agent changed. Start a fresh run.')
        cache={(x['model'],x['pipeline'],x['case']['id']):x for x in old['items']}
        pending=[]
        for c,m,p in jobs:
            x=cache.get((m,p,c['id']))
            if x and x['case']==c and 'HTTP 429' not in x.get('error',''):
                report['items'].append(dict(x,approved=False))
            else:pending.append((c,m,p))
        jobs=pending
        report.update(reused=len(report['items']),parent=reuse)
    if not active.acquire(False): raise ValueError('Benchmark already running')
    def work():
        try:
            save(report)
            with concurrent.futures.ThreadPoolExecutor(max_workers=3 if reuse else 5) as pool:
                for task in concurrent.futures.as_completed([pool.submit(evaluate,*job) for job in jobs]):
                    report['items'].append(task.result())
                    save(report)
            report['done']=True
            save(report)
        finally:active.release()
    if background:threading.Thread(target=work,daemon=True).start()
    else: work()
    return report['id']

def reports():
    with mutex:
        return [json.loads(f.read_text(encoding='utf8')) for f in sorted(RUNS.glob('*.json'),reverse=True)]

def approve(run_id,index,approved):
    r=next(r for r in reports() if r['id']==run_id)
    item=r['items'][index]
    if not r['done'] or item['case']['split']!='dev' or not item['passed']:raise ValueError('Only passing development examples can be approved')
    item['approved']=approved is True
    save(r)

def training():
    seen=set()
    for report in reports():
        for item in report['items']:
            c=item['case']
            if not item['approved'] or c['split']!='dev' or not item['passed'] or c['id'] in seen:continue
            seen.add(c['id'])
            prompt=json.dumps({k:c[k] for k in ('before','after','question')},ensure_ascii=False)
            yield json.dumps(dict(messages=[dict(role='system',content='Review the changes. Cite zero-based aligned row IDs in square brackets.'),
                        dict(role='user',content=prompt),dict(role='assistant',content=item['message'])]),ensure_ascii=False)

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--models',nargs='+',required=True)
    parser.add_argument('--pipelines',nargs='+',default=['dynamic'])
    parser.add_argument('--suite',choices=['private','synthetic'],default='synthetic')
    parser.add_argument('--reuse')
    args=parser.parse_args()
    if args.models==['verified']:
        verified=json.loads((HERE/'private/support.json').read_text())
        args.models=[m for m in agent.models() if verified.get(m)=='verified']
    print(run(args.models,args.pipelines,suite_name=args.suite,reuse=args.reuse))
