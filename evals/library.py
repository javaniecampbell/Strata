"""Append-only local suites. Parsing and validation are shared by preview and save."""
import csv
import io
import json
import os
import re
import tempfile
import threading
from pathlib import Path

import server

ROOT = Path(__file__).resolve().parent
LOCK = threading.Lock()
FIELDS = ('id','before','after','question','expected','rows','focus','split','forbidden')
NAME = re.compile(r'[a-z0-9][a-z0-9_-]{0,63}')
IDENTIFIER = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,79}')


def path_for(name):
    if name == 'synthetic':
        return ROOT/'cases.jsonl'
    if name == 'private':
        return ROOT/'private'/'cases.jsonl'
    if not isinstance(name,str) or not NAME.fullmatch(name) or re.fullmatch(r'con|prn|aux|nul|com[1-9]|lpt[1-9]',name):
        raise ValueError('Use a lowercase suite name with letters, numbers, hyphens or underscores.')
    return ROOT/'private'/'suites'/(name+'.jsonl')


def suites():
    names = ['synthetic']
    if path_for('private').is_file():
        names.append('private')
    names.extend(sorted(p.stem for p in (ROOT/'private'/'suites').glob('*.jsonl')
                        if NAME.fullmatch(p.stem) and p.stem not in ('synthetic','private')))
    return names


def read(name='synthetic'):
    return [json.loads(line) for line in path_for(name).read_text(encoding='utf-8-sig').splitlines() if line.strip()]


def align(case):
    docs=[dict(name=name,lines=[dict(t=t,n=i+1,s='Sample',p=1) for i,t in enumerate(case[key])])
          for name,key in [('Original','before'),('Revised','after')]]
    return docs,server.compare(docs,0,1)


def parse(format, content):
    if format == 'form':
        return [content]
    if not isinstance(content,str) or len(content)>2000000:
        raise ValueError('Provide a UTF-8 file or pasted text up to 2 million characters.')
    content=content.lstrip('\ufeff')
    if format=='jsonl':
        out=[]
        for n,line in enumerate(content.splitlines(),1):
            if line.strip():
                try: out.append(json.loads(line))
                except json.JSONDecodeError as exc: raise ValueError(f'Line {n}: {exc.msg}') from exc
        return out
    if format not in ('csv','tsv'): raise ValueError('Choose CSV, TSV or JSONL.')
    rows=list(csv.reader(io.StringIO(content,newline=''),delimiter=',' if format=='csv' else '\t',strict=True))
    if not rows: raise ValueError('No rows supplied.')
    fields=[v.strip().lower() for v in rows[0]]
    if 'id' in fields and 'question' in fields:
        if set(fields)-set(FIELDS) or len(fields)!=len(set(fields)):
            raise ValueError('Unexpected or duplicate header. Use the template columns.')
        rows=rows[1:]
    else: fields=FIELDS
    out=[]
    for n,row in enumerate(rows,1):
        if not any(row):continue
        if len(row)>len(fields):raise ValueError(f'Row {n}: too many columns. Quote CSV cells containing commas.')
        out.append(dict(zip(fields,row)))
    return out


def normalize(raw):
    if not isinstance(raw,dict) or set(raw)-set(FIELDS):
        raise ValueError('Use only the template fields.')
    def text(key,default=''):
        val=raw.get(key,default)
        if not isinstance(val,str):raise ValueError(f'{key} must be text.')
        return val.strip()
    def strings(key):
        values=raw.get(key,[])
        if isinstance(values,str): values=values.split('|')
        if not isinstance(values,list) or not all(isinstance(v,str) for v in values):
            raise ValueError(f'Invalid {key} list.')
        return [v.strip() for v in values if v.strip()]
    case={k:strings(k) for k in ('before','after','expected','forbidden')}
    case.update(id=text('id'),question=text('question'),split=text('split') or 'test')
    if not IDENTIFIER.fullmatch(case['id']): raise ValueError('Invalid ID. Use 1–80 letters, digits, dots, hyphens or underscores, starting with a letter or digit.')
    if case['split'] not in ('dev','test'):raise ValueError('Split must be dev or test.')
    if not case['question'] or len(case['question'])>1800 or not case['expected']:
        raise ValueError('Enter a question (up to 1,800 characters) and expected terms.')
    if case['before']==case['after']:raise ValueError('Before and after must differ.')
    if max(len(case['before']),len(case['after']))>200 or any(len(v)>500 for v in case['before']+case['after']):
        raise ValueError('Limit each side to 200 lines and each line to 500 characters.')
    rows=raw.get('rows',[])
    if isinstance(rows,str):rows=re.split(r'[,| ]+',rows.strip())
    focus=raw.get('focus',0)
    if focus=='':focus=0
    if not isinstance(rows,list) or not rows or not all(re.fullmatch(r'\d+',str(x)) for x in rows+[focus]):
        raise ValueError('Provide zero-based numeric evidence rows and focus.')
    case.update(rows=sorted(set(map(int,rows))),focus=int(focus))
    _,aligned=align(case)
    if max(case['rows']+[case['focus']])>=len(aligned):
        raise ValueError(f'Row or focus outside the aligned range 0–{len(aligned)-1}.')
    return case


def append(name,format,content,save=False):
    if name in ('synthetic','private'):raise ValueError('Built-in suites are read-only. Choose another name.')
    dest=path_for(name)
    incoming=parse(format,content)
    if not 1<=len(incoming)<=200:raise ValueError('Provide 1–200 cases.')
    with LOCK:
        existing=read(name) if dest.exists() else []
        if len(existing)+len(incoming)>200:raise ValueError('Suite capacity is 200. Choose another suite.')
        ids={c['id'].casefold() for suite in suites() for c in read(suite)}
        valid=[]
        for i,raw in enumerate(incoming,1):
            try:
                case=normalize(raw)
                key=case['id'].casefold()
                if key in ids:raise ValueError('Duplicate case ID: '+case['id'])
                ids.add(key)
                valid.append(case)
            except ValueError as exc:raise ValueError(f'Row {i}: {exc}') from exc
        if save is True:
            dest.parent.mkdir(parents=True,exist_ok=True)
            with tempfile.NamedTemporaryFile(mode='w',encoding='utf8',dir=dest.parent,delete=False) as tmp:
                for case in existing+valid:
                    tmp.write(json.dumps(case,ensure_ascii=False)+'\n')
            try:os.replace(tmp.name,dest)
            finally:Path(tmp.name).unlink(missing_ok=True)
        return dict(cases=valid,total=len(existing)+len(valid))
