"""One-time public-source research; never reads local private projects."""
import base64, concurrent.futures, json, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'review' / 'sources'
OUT.mkdir(parents=True, exist_ok=True)

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'PurpleGold-Profile-Research'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def repo(name):
    data = json.loads(get('https://api.github.com/repos/' + name))
    result = {k: data[k] for k in ['full_name','html_url','default_branch','archived','license','pushed_at']}
    try:
        readme = json.loads(get('https://api.github.com/repos/' + name + '/readme'))
        body = base64.b64decode(readme['content'])
        (OUT / (name.replace('/', '__') + '.md')).write_bytes(body)
        result['readme_url'] = readme['html_url']
    except Exception as e:
        result['readme_error'] = str(e)
    return result

if __name__ == '__main__':
    refs = ['abhisheknaiidu/awesome-github-profile-readme','beydemirfurkan/awesome-github-profile','Ashfaq-Riyaldeen/199-best-github-profile-readme-templates','kyechan99/capsule-render','DenverCoder1/readme-typing-svg','tandpfun/skill-icons','badges/shields','simple-icons/simple-icons','anuraghazra/github-readme-stats','lowlighter/metrics','Ashutosh00710/github-readme-activity-graph','yoshi389111/github-profile-3d-contrib','googlefonts/Libre-Bodoni','vini-c-m/calculadora-fullstack','vini-c-m/ExtratorDiarias','vini-c-m/projeto_IC_SD']
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(repo, refs))
    (OUT / 'references.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
    for n in ['calculadora-fullstack','ExtratorDiarias','projeto_IC_SD']:
        langs = json.loads(get(f'https://api.github.com/repos/vini-c-m/{n}/languages'))
        (OUT / (n + '-languages.json')).write_text(json.dumps(langs, indent=2))
        print(n, langs)
    font = 'https://raw.githubusercontent.com/google/fonts/main/ofl/librebodoni/'
    dest = ROOT / 'design' / 'fonts'
    dest.mkdir(parents=True, exist_ok=True)
    for f in ['LibreBodoni-Italic[wght].ttf','OFL.txt']:
        (dest / f).write_bytes(get(font + urllib.request.quote(f)))
    print([(r['full_name'], (r['license'] or {}).get('spdx_id'), r['archived']) for r in results])
