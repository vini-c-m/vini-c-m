"""Local full-profile simulation using the actual public GitHub page as its shell.

Only its README is replaced. This does not publish, edit pins, or execute GitHub
page scripts. The native sidebar, avatar, navigation and repository data are
captured from the current public profile rather than invented.
"""
from pathlib import Path
from html import unescape
from io import BytesIO
import json
import re
from urllib.parse import urljoin
from urllib.request import Request, urlopen
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'review/native-preview'
CAPTURE=ROOT/'review/final-refinement'

def get(url):
    with urlopen(Request(url,headers={'User-Agent':'Local-Profile-Review'}),timeout=30) as r:return r.read().decode('utf-8')

def main():
    shell=(CAPTURE/'profile-live.html').read_text(encoding='utf-8')
    rendered=(OUT/'github-rendered.html').read_text(encoding='utf-8')
    rendered=rendered.replace('src="assets/','src="'+(ROOT/'assets').as_uri()+'/').replace('srcset="assets/','srcset="'+(ROOT/'assets').as_uri()+'/')
    rendered=rendered.replace('href="data/','href="'+(ROOT/'data').as_uri()+'/').replace('href="docs/','href="'+(ROOT/'docs').as_uri()+'/')
    shell,n=re.subn(r'(<article\b[^>]*class="[^"]*markdown-body[^"]*"[^>]*>).*?(</article>)',lambda m:m[1]+rendered+m[2],shell,count=1,flags=re.S)
    assert n==1,'Expected exactly one public Profile README article'
    # Resolve the native public contribution fragment once, without page JS.
    frame=re.search(r'<include-fragment\b[^>]*src="([^"]*tab=contributions[^"]*)"[^>]*>.*?</include-fragment>',shell,re.S)
    contribution_fragment_loaded=False
    if frame:
        fragment=get(urljoin('https://github.com',unescape(frame[1])))
        if ('Contribution' in fragment or 'contribution' in fragment) and '<article' not in fragment and '<html' not in fragment:
            shell=shell[:frame.start()]+fragment+shell[frame.end():]
            contribution_fragment_loaded=True
    shell=re.sub(r'<script\b[^>]*>.*?</script>','',shell,flags=re.S|re.I)
    shell=re.sub(r'<link\b[^>]*rel="(?:modulepreload|preload)"[^>]*>','',shell,flags=re.I)
    shell=shell.replace('<head>','<head><base href="https://github.com/">',1)
    report={'scope':'LOCAL SIMULATION from the real public GitHub HTML; only README replaced; no publication and no pins simulated. GitHub page scripts removed.','native_contribution_fragment_loaded':contribution_fragment_loaded,'limitation':'Native asynchronous activity may remain as a loading placeholder in this offline simulation; avatar, navigation and popular repository cards are real public HTML.','views':[]}
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for theme in ('dark','light'):
            themed=re.sub(r'data-color-mode="[^"]*"',f'data-color-mode="{theme}"',shell,count=1)
            themed=re.sub(r'data-dark-theme="[^"]*"','data-dark-theme="dark"',themed,count=1)
            themed=re.sub(r'data-light-theme="[^"]*"','data-light-theme="light"',themed,count=1)
            note='<div class="color-bg-subtle color-fg-muted p-2 text-center f6">PRÉVIA LOCAL · README não publicado · interface pública atual do GitHub</div>'
            themed=re.sub(r'(<body\b[^>]*>)',lambda m:m[1]+note,themed,count=1)
            path=OUT/f'full-profile-{theme}.html';path.write_text(themed,encoding='utf-8')
            for label,width in [('desktop',1440),('mobile',390)]:
                page=browser.new_page(viewport={'width':width,'height':1000},color_scheme=theme,reduced_motion='reduce',java_script_enabled=False)
                page.goto(path.as_uri(),wait_until='load')
                page.wait_for_function('Array.from(document.querySelectorAll("article img")).every(i=>i.complete&&i.naturalWidth>0)')
                data=page.evaluate('''()=>{const a=document.querySelector('article');const stats=[...a.querySelectorAll('img')].filter(i=>i.currentSrc.includes('stats-')).map(i=>{const r=i.getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height}});return {overflow:document.documentElement.scrollWidth>innerWidth,articleHeight:a.getBoundingClientRect().height,stats,readmeImagesLoaded:[...a.querySelectorAll('img')].every(i=>i.complete&&i.naturalWidth>0),avatarLoaded:[...document.images].some(i=>i.src.includes('avatars.githubusercontent.com')&&i.naturalWidth>0),nativeRepositoryLinks:[...document.querySelectorAll('.pinned-item-list-item a.text-bold')].map(a=>a.getAttribute('href')),details:a.querySelectorAll('details').length}}''')
                full=page.screenshot(path=OUT/f'full-{label}-{theme}.png',full_page=True)
                box=page.locator('article').bounding_box()
                Image.open(BytesIO(full)).crop((int(box['x']),int(box['y']),int(box['x']+box['width']),int(box['y']+box['height']))).save(OUT/f'context-readme-{label}-{theme}.png')
                page.locator('article summary').first.click()
                data['expandedWithoutOverflow']=not page.evaluate('document.documentElement.scrollWidth>innerWidth')
                report['views'].append({'theme':theme,'viewport':width,**data})
                page.close()
        # Sample the real SVG CSS animation without changing any data geometry.
        page=browser.new_page(viewport={'width':900,'height':150},color_scheme='dark',reduced_motion='no-preference')
        page.goto((ROOT/'assets/native/equalizer-dark.svg').as_uri())
        page.evaluate('document.documentElement.style.background="#0D1117"')
        animations=page.evaluate('document.getAnimations().length')
        before=page.locator('[data-week]').evaluate_all('(gs)=>gs.map(g=>[g.dataset.week,g.dataset.count,g.dataset.height,g.innerHTML])')
        frames=[];opacities=[]
        for i in range(48):
            t=3600*i/48
            page.evaluate('(t)=>document.getAnimations().forEach(a=>{a.pause();a.currentTime=t})',t)
            if i in (0,24):opacities.append(page.locator('.led').first.evaluate('(e)=>getComputedStyle(e).opacity'))
            frames.append(Image.open(BytesIO(page.screenshot())).convert('RGB'))
        frames[0].save(OUT/'equalizer-animated-dark.gif',save_all=True,append_images=frames[1:],duration=75,loop=0,optimize=True)
        after=page.locator('[data-week]').evaluate_all('(gs)=>gs.map(g=>[g.dataset.week,g.dataset.count,g.dataset.height,g.innerHTML])')
        page.emulate_media(reduced_motion='reduce')
        reduced=page.locator('.led').first.evaluate('(e)=>getComputedStyle(e).animationName')
        report['animation']={'animations':animations,'sampled_opacities':opacities,'data_geometry_unchanged':before==after,'reduced_motion_animation_name':reduced,'frames':len(frames),'duration_seconds':3.6,'scope':'Animated SVG sampled locally; GIF is review-only and is not used by the README.'}
        demo=OUT/'equalizer-animation.html'
        demo.write_text('<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Equalizador — prévia local</title><style>body{background:#0D1117;color:#E6EDF3;font:14px system-ui;max-width:900px;margin:24px auto;padding:16px}img{max-width:100%;height:auto}a{color:#A16AD2}</style><p>Prévia local · animação real do SVG · dados e geometria preservados</p><img src="../../assets/native/equalizer-dark.svg" alt="Equalizador animado"><p>Sem filtros ou controles simulados. A animação altera somente opacidade.</p></html>',encoding='utf-8')
        browser.close()
    (OUT/'full-profile-checks.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False))

if __name__=='__main__':main()
