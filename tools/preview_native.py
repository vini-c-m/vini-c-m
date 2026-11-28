"""Local component check with GitHub-rendered HTML and GitHub's public stylesheets."""
from pathlib import Path
from html.parser import HTMLParser
import json
import re
import subprocess
from urllib.request import Request,urlopen
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'review/native-preview'
OUT.mkdir(parents=True,exist_ok=True)

def get(url,data=None):
    with urlopen(Request(url,data=data,headers={'User-Agent':'Native-Profile-Local-Review','Content-Type':'application/json'}),timeout=30) as response:return response.read()

class CSS(HTMLParser):
    def __init__(self):super().__init__();self.urls=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='link' and a.get('rel')=='stylesheet' and a.get('href','').startswith('https://github.githubassets.com/'):
            self.urls.append(a['href'])

def main():
    source=(ROOT/'README.md').read_text(encoding='utf-8')
    rendered=get('https://api.github.com/markdown',json.dumps({'text':source,'mode':'gfm'}).encode()).decode()
    (OUT/'github-rendered.html').write_text(rendered,encoding='utf-8')
    p=CSS();p.feed(get('https://github.com/vini-c-m').decode())
    assert p.urls,'No real GitHub stylesheets discovered'
    stylelinks=''.join(f'<link rel="stylesheet" href="{u}">' for u in p.urls)
    rendered=rendered.replace('src="assets/','src="../../assets/').replace('srcset="assets/','srcset="../../assets/')
    results=[]
    comparison=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for theme in ('light','dark'):
            bg='#FFFFFF' if theme=='light' else '#0D1117'
            html=f'<!doctype html><html lang="pt-BR" data-color-mode="{theme}" data-light-theme="light" data-dark-theme="dark"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{stylelinks}<style>body{{background:{bg}}}main{{max-width:846px;margin:24px auto;padding:16px}}@media(max-width:600px){{main{{margin:0}}}}</style><main><article class="markdown-body entry-content">{rendered}</article></main></html>'
            path=OUT/f'profile-{theme}.html';path.write_text(html,encoding='utf-8')
            for label,width in [('desktop',1280),('mobile',390),('mobile-small',320)]:
                page=browser.new_page(viewport={'width':width,'height':900},color_scheme=theme,reduced_motion='reduce')
                page.goto(path.as_uri())
                page.wait_for_function('Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)')
                info=page.evaluate('''()=>{const stats=[...document.images].filter(i=>i.currentSrc.includes('stats-'));const r=stats.map(i=>{const b=i.getBoundingClientRect();return {x:b.x,y:b.y,width:b.width,height:b.height}});return {height:document.querySelector('article').getBoundingClientRect().height,overflow:document.documentElement.scrollWidth>innerWidth,stats:r,images:[...document.images].map(i=>({alt:i.alt,source:i.currentSrc,loaded:i.naturalWidth>0})),selectableIntroduction:document.querySelector('article').innerText.includes('Estudante de'),details:document.querySelectorAll('details').length}}''')
                page.screenshot(path=OUT/f'{label}-{theme}.png',full_page=True)
                page.locator('summary').first.click()
                expanded_ok=not page.evaluate('document.documentElement.scrollWidth>innerWidth')
                results.append({'theme':theme,'viewport':width,'expanded_overflow_free':expanded_ok,**info})
                page.close()
        previous=subprocess.check_output(['git','show','HEAD:README.md']).decode('utf-8')
        previous_html=get('https://api.github.com/markdown',json.dumps({'text':previous,'mode':'gfm'}).encode()).decode()
        previous_html=previous_html.replace('src="assets/','src="../../assets/').replace('srcset="assets/','srcset="../../assets/')
        baseline=OUT/'published-baseline.html'
        baseline.write_text(f'<!doctype html><html data-color-mode="dark" data-light-theme="light" data-dark-theme="dark"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{stylelinks}<style>body{{background:#0D1117}}main{{max-width:846px;margin:24px auto;padding:16px}}@media(max-width:600px){{main{{margin:0}}}}</style><main><article class="markdown-body entry-content">{previous_html}</article></main></html>',encoding='utf-8')
        for width in (1280,390):
            page=browser.new_page(viewport={'width':width,'height':900},color_scheme='dark',reduced_motion='reduce')
            page.goto(baseline.as_uri())
            page.wait_for_function('Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)')
            before=page.locator('article').bounding_box()['height']
            after=next(v['height'] for v in results if v['theme']=='dark' and v['viewport']==width)
            comparison.append({'viewport':width,'published_readme_same_harness':before,'native_readme':after,'reduction_percent':100*(before-after)/before})
            page.close()
        bounds=[]
        for file in (ROOT/'assets/native').rglob('*.svg'):
            page=browser.new_page(reduced_motion='reduce')
            page.goto(file.as_uri())
            offending=page.evaluate('''()=>{const v=document.documentElement.viewBox.baseVal;return [...document.querySelectorAll('text')].filter(t=>{const b=t.getBBox();return b.x<-.5||b.x+b.width>v.width+.5||b.y<-.5||b.y+b.height>v.height+.5}).map(t=>t.textContent)}''')
            if offending:bounds.append({'file':str(file.relative_to(ROOT)),'text':offending})
            page.close()
        browser.close()
    report={'scope':'Local component validation with the real GitHub Markdown API output and live public GitHub CSS; not a capture of a newly published profile. Native pins are not simulated.','github_stylesheets':p.urls,'views':results,'svg_text_overflows':bounds,'same_harness_comparison':comparison}
    (OUT/'checks.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({'views':len(results),'overflows':sum(r['overflow'] for r in results),'svg_text_overflows':bounds,'same_harness_comparison':comparison,'layout':[{'width':r['viewport'],'theme':r['theme'],'stats_same_row':abs(r['stats'][0]['y']-r['stats'][1]['y'])<2,'height':round(r['height'])} for r in results]},ensure_ascii=False))

if __name__=='__main__':main()
