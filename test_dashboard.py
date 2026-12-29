import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from evals import bench, library
from scripts import guard


class CaseLibrary(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.csv = (library.ROOT/'template.csv').read_text(encoding='utf8')
        (self.root/'cases.jsonl').write_text('')
        override = patch.object(library,'ROOT',self.root)
        override.start()
        self.addCleanup(override.stop)

    def test_append_and_atomic_failure(self):
        preview = library.append('ops','csv',self.csv)
        self.assertEqual(preview['total'],2)
        self.assertFalse(library.path_for('ops').exists())
        library.append('ops','csv',self.csv,True)
        batch = 'unique\tA\tB\tNew?\tB\t0\nhandbook-review\tX\tY\tNew?\tY\t0'
        with self.assertRaisesRegex(ValueError,'Row 2'):
            library.append('ops','tsv',batch,True)
        self.assertEqual(len(library.read('ops')),2)
        row = dict(preview['cases'][0],id='new-case')
        library.append('ops','jsonl',json.dumps(row),True)
        self.assertEqual(bench.cases('ops')[-1],row)
        with self.assertRaisesRegex(ValueError,'Duplicate'):
            library.append('other','form',row,True)

    def test_invalid_input(self):
        for name in ('../docs','synthetic','private',''):
            with self.assertRaises(ValueError):library.append(name,'csv',self.csv,True)
        for changes in [dict(rows=[2]),dict(focus=-1),dict(split='train'),dict(expected=[]),dict(id='')]:
            with self.assertRaises(ValueError):
                library.append('sample','form',dict(library.parse('csv',self.csv)[0],**changes),True)
        with self.assertRaisesRegex(ValueError,'Line 1'):library.append('ops','jsonl','{')

    def test_page_index_is_stable(self):
        items=[dict(case=dict(id=str(i),split='test'),passed=i%2==0,trace=[],model='demo',
                    pipeline='dynamic',seconds=1,tokens=3,approved=False) for i in range(24)]
        with patch.object(bench,'RUNS',self.root/'runs'):
            bench.RUNS.mkdir()
            bench.save(dict(id='run',items=items,done=True))
            page=bench.dashboard('run',2,5,'fail')
            self.assertEqual(page['count'],12)
            self.assertEqual(page['ranking'][0]['n'],24)
            self.assertEqual(page['items'][0]['index'],11)
            self.assertNotIn('trace',page['items'][0])
            self.assertEqual(bench.dashboard('run',detail=11)['case']['id'],'11')
            self.assertEqual(bench.dashboard('run',99,5)['page'],5)
            with self.assertRaises(ValueError):bench.dashboard('run',size=1000)


class Guardrails(unittest.TestCase):
    def test_conventional(self):
        guard.message('feat(cases): add an example')
        for text in ('misc changes','fix: test\n\nCo-Authored-By: Example'):
            with self.assertRaises(ValueError):guard.message(text)

    def test_sensitive_paths(self):
        for path in ('projects/example.md','evals/private/example.jsonl','example.pdf','.env.local'):
            with self.assertRaises(ValueError):guard.scan(path,b'sample')
        with self.assertRaises(ValueError):guard.scan('other.md',b'%PDF-1.4')
