"""Run the UI in a temporary directory with synthetic fixtures and no Azure access."""
from pathlib import Path
import os
import shutil
import sys
import tempfile
import threading
import json

root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    work=Path(tmp)
    for pattern in ('*.html','*.css','*.js','server.py','agent.py','evals/*.py',
                    'evals/*.html','evals/*.css','evals/*.js','evals/cases.jsonl','evals/template.csv','examples/release-handbook/*.md',
                    'node_modules/lucide/dist/umd/lucide.min.js'):
        for path in root.glob(pattern):
            dest=work/path.relative_to(root)
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(path,dest)

    sys.path.insert(0,str(work))
    for key in list(os.environ):
        if key.startswith('AZURE_'):del os.environ[key]
    import server
    server.seed_example()
    from evals import bench
    bench.RUNS.mkdir()
    items=[]
    for m,method,total,seconds in [('gpt-4o','context-first',5,1.5),('gpt-4.1','context-first',4,1.4),
                                   ('gpt-4o','dynamic',4,3.3),('gpt-4.1','dynamic',3,4.2)]:
        for i,c in enumerate(bench.cases()):
            items.append(dict(case=c,model=m,pipeline=method,seconds=seconds,passed=i<total,
                              tokens=int(seconds*230),trace=[dict(name='read_context')],approved=False,
                              checks=dict(facts=i<total,safe=True,citations=True,tools=True),
                              message='Illustrative answer: retention changed from 30 to 90 days [0].' if i==0 else 'Illustrative response for interface testing.'))
    bench.save(dict(id='example',started=1780300800,total=len(items),items=items,done=True,
                    suite='example',agent='example',suite_name='Illustrative'))
    server.Handler.log_message=lambda *args:None
    http=server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler)
    server.PORT=http.server_port
    threading.Thread(target=http.serve_forever,daemon=True).start()
    print(server.PORT,flush=True)
    sys.stdin.readline()
    http.shutdown()
    http.server_close()

