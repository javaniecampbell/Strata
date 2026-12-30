"""Build the Strata handbook from an explicit list of public sources."""
from html import escape, unescape

import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit, unquote
import markdown

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import records

OUT = ROOT/'_site'
REPO = 'https://github.com/javaniecampbell/Strata'
GROUPS = {
    'Start here': [('index','Welcome','site/welcome.md'),('overview','Project overview','README.md')],
    'Handbook': [('handbook','All procedures','handbook/README.md'),
        ('setup','01 · Setup','handbook/01-setup.md'), ('review','02 · Review documents','handbook/02-review.md'),
        ('cases','03 · Author cases','handbook/03-cases.md'),('evaluations','04 · Run evaluations','handbook/04-evaluations.md'),
        ('integration','05 · Integrations','handbook/05-integration.md'),('operations','06 · Operations','handbook/06-operations.md'),
        ('development','07 · Development','handbook/07-development.md'),('ci','08 · CI and releases','handbook/08-ci-release.md')],
    'Project records': [('activity','Current status',None),('requests','Request ledger','records/requests.md'),
        ('sessions','Session history','records/sessions.md'),('versions','Release register','records/versions.md'),
        ('revisions','Revision map','records/revisions.md'),('changelog','Release notes','CHANGELOG.md')],
    'Contribute': [('contributing','Contributing','CONTRIBUTING.md'),('protocol','Recording rules','records/README.md'),('publishing','Publish the site','site/README.md'),
        ('agents','Agent instructions','AGENTS.md')]
}
PAGES = [p for group in GROUPS.values() for p in group]
LINKS = {source:name+'.html' for name,_,source in PAGES if source}
IMAGES = set('panels bulk columns converged create duplicate evaluations evidence inspect new-run pagination paste projects review settings single-case versions walkthrough'.split())


LINKS['records/activity.md']='activity.html'

def status_page():
    snapshot=records.working()
    current=records.validate(snapshot)
    sessions=list(records.rows('sessions',snapshot['sessions']))
    versions=list(records.rows('versions',snapshot['versions']))
    lines=['# Current status','', 'The latest entry for each request sets its status. Session and version links show where the work was recorded.','']
    for label,states in [('Open work',{'planned','active','pending'}),('Completed and closed',{'done','cancelled','superseded'})]:
        lines += ['## '+label,'']
        selected=[row for row in current.values() if row[2] in states]
        if not selected:
            lines+=['No requests in this group.','']
            continue
        lines+=['| Request | State | Scope and evidence | Last session | Milestone |','| --- | --- | --- | --- | --- |']
        for _,key,state,version,scope,evidence in selected:
            last=next((r for r in reversed(sessions) if key in re.split(r',\s*',r[3])),None)
            milestone=next((r for r in reversed(versions) if key in re.split(r',\s*',r[4])),None)
            session=f'[{last[1]}](sessions.md#{last[1]})' if last else '—'
            release=f'[{milestone[1]}](versions.md#{milestone[3]})' if milestone else version
            lines.append(f'| [{key}](requests.md#{key}) | {state} | {scope} {evidence} | {session} | {release} |')
        lines.append('')
    return '\n'.join(lines)


def rewrite(match,source):
    attr,raw=match.groups()
    url=urlsplit(unescape(raw))
    if url.scheme or url.netloc or not url.path:return match[0]
    path=(ROOT/source).parent.joinpath(unquote(url.path)).resolve().relative_to(ROOT).as_posix()
    if attr=='src':
        if path not in {f'assets/public/{name}.png' for name in IMAGES}:raise ValueError(path)
        target='images/'+Path(path).name
    elif path in LINKS:target=LINKS[path]
    elif path=='evals/template.csv':target='template.csv'
    else:target=REPO+('/tree/main/' if (ROOT/path).is_dir() else '/blob/main/')+path
    return attr+'="'+escape(target+('#'+url.fragment.replace('--','-') if url.fragment else ''))+'"'


def anchors(body,slug):
    idx={'requests':1,'sessions':1,'versions':3}.get(slug)
    if idx is None:return body
    seen=set()
    def mark(match):
        text=match[0]
        fields=re.findall(r'<td>(.*?)</td>',text,re.S)
        if fields and fields[idx] not in seen:
            seen.add(fields[idx])
            return text.replace('<tr>','<tr id="'+escape(fields[idx])+'">',1)
        return text
    # Resolve repeated record IDs to the newest event in the ledger.
    pattern=r'<tr>.*?</tr>'
    rows=list(re.finditer(pattern,body,flags=re.S))
    for match in reversed(rows):
        body=body[:match.start()]+mark(match)+body[match.end():]
    return body


def build():
    expected={name+'.html' for name,_,_ in PAGES} | {'images','style.css','search.js','template.csv','index.js'}
    expected.update('images/'+name+'.png' for name in IMAGES)
    if OUT.is_symlink() or any(p.is_symlink() or p.relative_to(OUT).as_posix() not in expected for p in OUT.rglob('*')):
        raise SystemExit('Use an empty _site directory so no unrelated files can enter the deployment.')
    (OUT/'images').mkdir(parents=True,exist_ok=True)
    for name in IMAGES:
        src=ROOT/'assets/public'/(name+'.png')
        (OUT/'images'/src.name).write_bytes(src.read_bytes())
    for source in ('site/style.css','site/search.js','evals/template.csv'):
        (OUT/Path(source).name).write_bytes((ROOT/source).read_bytes())
    search=[]
    for i,(slug,title,path) in enumerate(PAGES):
        source=(ROOT/path).read_text(encoding='utf8') if path else status_page()
        md=markdown.Markdown(extensions=['tables','fenced_code','toc','sane_lists'],extension_configs={'toc':{'toc_depth':'2-3'}})
        body=anchors(md.convert(source),slug)
        body=re.sub(r'(href|src)="([^"]+)"',lambda m:rewrite(m,path or 'records/activity.md'),body)
        body=body.replace('<table>','<div class="grid"><table>').replace('</table>','</table></div>')
        nav=''
        for group,pages in GROUPS.items():
            nav+='<h4>'+group+'</h4>'
            for name,label,_ in pages:
                active=' aria-current="page"' if name==slug else ''
                nav+=f'<a href="{name}.html"{active}>{label}</a>'
        search.append([slug,title,' '.join(unescape(re.sub('<[^>]+>',' ',body)).split())])
        nextlink=''
        if i+1<len(PAGES):
            dest,label,_=PAGES[i+1]
            nextlink=f'<a href="{dest}.html">Next · {label} →</a>'
        edit=REPO+'/blob/main/'+(path or 'scripts/build_site.py')
        page=f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} · Strata Docs</title>
<link rel="stylesheet" href="style.css"><script defer src="index.js"></script><script defer src="search.js"></script></head>
<body><a class="skip" href="#content">Skip to content</a><header><button aria-label="Menu" aria-expanded="false">☰</button>
<a href="index.html" class="brand"><b>◈</b> Strata <span>Docs</span></a>
<input type="search" aria-label="Search the documentation" placeholder="Search the docs…   /">
<a href="{REPO}">GitHub ↗</a></header>
<div class="layout"><nav>{nav}</nav><main id="content"><section hidden aria-live="polite"></section>
<article>{body}</article><footer><a href="{edit}">View source ↗</a>{nextlink}</footer></main>
<aside><h4>On this page</h4>{md.toc}</aside></div></body></html>'''
        (OUT/(slug+'.html')).write_text(page,encoding='utf8')
    (OUT/'index.js').write_text('const pages='+json.dumps(search)+';',encoding='utf8')
    for page in OUT.glob('*.html'):
        html=page.read_text(encoding='utf8')
        for raw in re.findall(r'(?:href|src)="([^"]+)"',html):
            url=urlsplit(raw)
            if url.scheme or url.netloc:continue
            target=OUT/url.path if url.path else page
            if not target.is_file():raise ValueError(f'{page.name}: missing {target}')
            if url.fragment and f'id="{url.fragment}"' not in target.read_text(encoding='utf8'):
                raise ValueError(f'{page.name}: invalid anchor {raw}')
    print(f'Validated {len(PAGES)} pages and {len(IMAGES)} screenshots.')


if __name__=='__main__':build()
