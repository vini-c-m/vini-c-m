"""One-time import of pinned, MIT-licensed Devicon geometry; not an Actions dependency."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib
import json
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
REV = '32fe1d3b3f36ad11f90ab94f7db59738139c2bf6'
ICONS = {
    'Java':'java/java-plain.svg', 'Spring Boot':'spring/spring-original.svg',
    'Python':'python/python-plain.svg', 'FastAPI':'fastapi/fastapi-plain.svg',
    'TypeScript':'typescript/typescript-plain.svg', 'React':'react/react-original.svg',
    'PostgreSQL':'postgresql/postgresql-plain.svg', 'Docker':'docker/docker-plain.svg',
    'JavaScript':'javascript/javascript-plain.svg', 'HTML':'html5/html5-plain.svg',
    'CSS':'css3/css3-plain.svg', 'SQLite':'sqlite/sqlite-plain.svg',
    'Electron':'electron/electron-original.svg', 'Git':'git/git-plain.svg',
    'GitHub':'github/github-original.svg',
}

def download(item):
    name, path = item
    url = f'https://raw.githubusercontent.com/devicons/devicon/{REV}/icons/{path}'
    with urlopen(Request(url, headers={'User-Agent':'Profile-Local-Design'}), timeout=30) as r:
        data = r.read()
    svg = ET.fromstring(data)
    for e in svg.iter():
        assert e.tag.split('}')[-1] not in ('script','foreignObject','image')
        assert not any(k.startswith('on') or 'href' in k for k in e.attrib)
    return name, path, url, data

def main():
    dest = ROOT/'design/vendors/devicon'
    dest.mkdir(parents=True, exist_ok=True)
    entries = {}
    with ThreadPoolExecutor(max_workers=6) as pool:
        for name, path, url, data in pool.map(download, ICONS.items()):
            filename = name.lower().replace(' ','-')+'.svg'
            (dest/filename).write_bytes(data)
            entries[name] = {'file':filename, 'source':url, 'sha256':hashlib.sha256(data).hexdigest()}
    with urlopen(f'https://raw.githubusercontent.com/devicons/devicon/{REV}/LICENSE', timeout=30) as r:
        (dest/'LICENSE').write_bytes(r.read())
    (dest/'sources.json').write_text(json.dumps({'repository':'https://github.com/devicons/devicon','revision':REV,'license':'MIT','icons':entries},indent=2)+'\n',encoding='utf-8')
    print(f'Imported {len(entries)} Devicon logos at {REV}.')

if __name__ == '__main__': main()
