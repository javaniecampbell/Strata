"""Check public Markdown targets offline and verify the screenshot allowlist."""
from pathlib import Path
import re
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
PAGES = [ROOT/name for name in ('README.md','CONTRIBUTING.md','CHANGELOG.md','handbook/README.md')]
PAGES += [p for p in (ROOT/'handbook').glob('*.md') if p.name!='README.md']
PAGES.extend([ROOT/'AGENTS.md',ROOT/'site/README.md'])
PAGES.extend(sorted((ROOT/'records').glob('*.md')))
errors=[]
images=set()
for page in PAGES:
    if not page.is_file():
        errors.append(f'Missing guide {page.name}')
        continue
    source=page.read_text(encoding='utf-8')
    for kind,url in re.findall(r'(!?)\[[^\]]*\]\(([^)]+)\)',source):
        if url.startswith(('https://','http://','#')):continue
        dest=(page.parent/unquote(url.split('#')[0])).resolve()
        if not dest.is_relative_to(ROOT) or not dest.exists():
            errors.append(f'{page.name}: broken link {url}')
        if kind:
            if dest.parent!=ROOT/'assets/public' or dest.suffix!='.png':
                errors.append(f'{page.name}: expected a public PNG')
            images.add(dest)
for image in (ROOT/'assets/public').glob('*.png'):
    if image not in images:errors.append(f'Unreferenced screenshot {image.name}')
if errors:raise SystemExit('\n'.join(errors))
print(f'Checked {len(PAGES)} guides and {len(images)} local screenshots.')
