"""Check local assets, public README links and output size without publishing."""
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
import hashlib
import json
from pathlib import Path
import re
from urllib.request import Request,urlopen
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images=[]
        self.external=[]
        self.missing_alt=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        for key in ('src','srcset'):
            if key in a:self.images.append(a[key])
        if tag=='img' and not a.get('alt'):self.missing_alt.append(a.get('src'))
        if tag=='a' and a.get('href','').startswith('https://'):self.external.append(a['href'])

def urlcheck(url):
    try:
        with urlopen(Request(url,headers={'User-Agent':'PurpleGold-Local-Audit'}),timeout=20) as r:
            return {'url':url,'status':r.status}
    except Exception as e:return {'url':url,'error':str(e)}

def main():
    source=(ROOT/'README.md').read_text(encoding='utf-8')
    parser=Links()
    parser.feed(source)
    parser.external.extend(re.findall(r'\]\((https://[^)]+)\)',source))
    local=parser.images+re.findall(r'\]\((docs/[^)]+)\)',source)
    missing=[p for p in local if not (ROOT/p.split('#')[0]).exists()]
    with ThreadPoolExecutor(max_workers=4) as pool:
        remote=list(pool.map(urlcheck,sorted(set(parser.external))))
    problems=[]
    svgs=list((ROOT/'assets').rglob('*.svg'))
    for path in svgs:
        s=path.read_text(encoding='utf-8')
        tree=ET.fromstring(s)
        ids=[n.attrib['id'] for n in tree.iter() if 'id' in n.attrib]
        if len(ids)!=len(set(ids)):
            problems.append(str(path.relative_to(ROOT))+': duplicate SVG id')
        if set(re.findall(r'url\(#([^)]+)\)',s))-set(ids):
            problems.append(str(path.relative_to(ROOT))+': unresolved SVG reference')
        for node in tree.iter():
            if node.tag.split('}')[-1] in ('script','foreignObject','image'):
                problems.append(str(path.relative_to(ROOT))+': forbidden node')
        if re.search(r'https?://',s.replace('http://www.w3.org/2000/svg','')):
            problems.append(str(path.relative_to(ROOT))+': external reference')
        if tree.find('{http://www.w3.org/2000/svg}title') is None:
            problems.append(str(path.relative_to(ROOT))+': missing title')
    allfiles=[]
    for prefix in ['assets','scripts','tests','docs','design','.github','tools']:
        allfiles.extend(p for p in (ROOT/prefix).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    allfiles.extend(ROOT/p for p in ['README.md','profile.json','.gitignore','THIRD_PARTY_NOTICES.md','requirements-design.txt'])
    leaks=[]
    for path in allfiles:
        if path.suffix not in ('.ttf',):
            if re.search(r'gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY-----',path.read_text(encoding='utf-8')):
                leaks.append(str(path.relative_to(ROOT)))
    report={'readme_local_references':len(local),'missing_files':missing,'missing_alt':parser.missing_alt,
            'public_links':remote,'svg_count':len(svgs),'svg_bytes':sum(p.stat().st_size for p in svgs),
            'largest_svg_bytes':max(p.stat().st_size for p in svgs),'svg_problems':problems,'credential_pattern_matches':leaks}
    (ROOT/'review/integrity-checks.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False))
    return int(bool(missing or parser.missing_alt or problems or leaks or any(x.get('status')!=200 for x in remote)))

if __name__=='__main__':raise SystemExit(main())
