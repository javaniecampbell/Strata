import json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import server, agent
from evals import bench

class Workbench(unittest.TestCase):
    def test_pair_order(self):
        docs=server.documents(server.ROOT/'docs')
        if len(docs)!=4: self.skipTest('Optional PDF fixture absent')
        for a in range(len(docs)):
            for b in range(len(docs)):
                rows=server.compare(docs,a,b)
                for j in (a,b):
                    self.assertEqual([r['v'][j] for r in rows if r['v'][j]],docs[j]['lines'])
                for j,d in enumerate(docs):
                    self.assertEqual(sorted(r['v'][j]['n'] for r in rows if r['v'][j]),list(range(1,len(d['lines'])+1)))

    def test_multiple_revisions(self):
        docs=[dict(lines=[dict(t=t,n=i+1,s='Heading',p=1) for i,t in enumerate(text)]) for text in ['ab','axyxb','azxyb','ayxb']]
        for raw in ('0,1,2,3','0,2,3','3,0','1,2'):
            ids,selected=server.selection(docs,raw)
            rows=server.compare(selected,0,len(ids)-1)
            for j,d in enumerate(selected):
                self.assertEqual([r['v'][j] for r in rows if r['v'][j]],d['lines'])
        for raw in ('1','0,0','0,4','-1,1'):
            with self.assertRaises(ValueError):server.selection(docs,raw)

    def test_import(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(server,'ROOT',Path(tmp)):
            server.upload('A','v1.txt',b'hello')
            server.upload('A','v2.md',b'hello world')
            server.upload('B','v1.txt',b'private')
            self.assertEqual(len(server.documents(server.projects()['A'])),2)
            with self.assertRaises(FileExistsError):server.upload('A','v1.txt',b'overwrite')
            with self.assertRaises(ValueError):server.upload('A','../escape.txt',b'x')

    def test_citation_retry(self):
        out=[({'role':'assistant','content':text},12) for text in ['90 days [999]','30 to 90 days [0]']]
        with patch.object(agent,'complete',side_effect=out):
            result=bench.evaluate(bench.cases()[0],agent.models()[0],'context-first')
            self.assertTrue(result['passed'])
            self.assertEqual(result['tokens'],24)

    def test_export(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(bench,'RUNS',Path(tmp)):
            items=[dict(case=c,passed=True,message='Example',approved=False) for c in bench.cases()]
            bench.save(dict(id='example',items=items,done=True))
            self.assertFalse(list(bench.training()))
            with self.assertRaises(ValueError):bench.approve('example',3,True)
            bench.approve('example',0,True)
            self.assertEqual(len(list(bench.training())),1)
            self.assertEqual(json.loads(next(bench.training()))['messages'][-1]['content'],'Example')
            bench.approve('example',0,False)
            self.assertFalse(list(bench.training()))

