"""Local-only visual QA. Does not serve or publish a website."""
from pathlib import Path
import hashlib
import json
import re
from io import BytesIO
from urllib.request import Request,urlopen
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'preview'
OUT.mkdir(exist_ok=True)

STYLE='''*{box-sizing:border-box}body{margin:0;font-family:Arial,Helvetica,sans-serif;background:var(--bg);color:var(--fg);font-size:16px;line-height:1.55}.frame{max-width:1026px;margin:28px auto;border:1px solid var(--border);border-radius:8px;padding:32px}article{width:100%}h2{font-size:23px;letter-spacing:-.5px;border-bottom:1px solid var(--border);padding-bottom:10px;margin:36px 0 22px}h2:first-of-type{margin-top:30px}p{margin:0 0 18px}picture{display:block;margin-bottom:14px}picture img{width:100%;height:auto;display:block;border:0}a{color:var(--link);text-decoration:none}a:hover{text-decoration:underline}a img{max-width:100%}sub{font-size:12px;line-height:1.7}svg.octicon{display:none}@media(max-width:600px){body{font-size:15px}.frame{margin:0;border:0;padding:16px}h2{font-size:20px;letter-spacing:-.65px;margin-top:30px}picture{margin-bottom:12px}}'''

def build_html(theme):
    rendered=(ROOT/'review/readme-rendered.html').read_text(encoding='utf-8')
    # File previews need asset paths resolved relative to this folder.
    rendered=rendered.replace('src="assets/','src="../assets/').replace('srcset="assets/','srcset="../assets/')
    colors=('--bg:#0D1117;--fg:#E6EDF3;--border:#30363D;--link:#A16AD2;' if theme=='dark' else '--bg:#FFFFFF;--fg:#1F2328;--border:#D0D7DE;--link:#552583;')
    html=f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Prévia local — Purple & Gold</title><style>:root{{{colors}}}{STYLE}</style><main class="frame"><article>{rendered}</article></main></html>'
    p=OUT/f'profile-{theme}.html'
    p.write_text(html,encoding='utf-8')
    return p

def main():
    cache=ROOT/'review'
    cache.mkdir(exist_ok=True)
    markdown=(ROOT/'README.md').read_text(encoding='utf-8')
    digest=hashlib.sha256(markdown.encode()).hexdigest()
    marker=cache/'markdown-source.sha256'
    if not (cache/'readme-rendered.html').exists() or not marker.exists() or marker.read_text()!=digest:
        req=Request('https://api.github.com/markdown',data=json.dumps({'text':markdown,'mode':'gfm'}).encode(),headers={'Content-Type':'application/json','User-Agent':'PurpleGold-Local-Review'})
        with urlopen(req,timeout=30) as response:
            (cache/'readme-rendered.html').write_bytes(response.read())
        marker.write_text(digest)
    results=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for theme in ['dark','light']:
            html=build_html(theme)
            for name,width in [('desktop',1280),('mobile',390),('mobile-small',320)]:
                page=browser.new_page(viewport={'width':width,'height':900},device_scale_factor=1,reduced_motion='reduce')
                errors=[]
                page.on('pageerror',lambda err: errors.append(str(err)))
                page.goto(html.as_uri())
                page.wait_for_function('Array.from(document.images).every(i => i.complete && i.naturalWidth > 0)')
                page.wait_for_timeout(2000)
                page.screenshot(path=OUT/f'{name}-{theme}.png',full_page=True)
                info=page.evaluate('''() => ({overflow:document.documentElement.scrollWidth>innerWidth,images:[...document.images].map(i=>({alt:i.alt,src:i.currentSrc,loaded:i.naturalWidth>0}))})''')
                results.append({'theme':theme,'viewport':width,'height':page.evaluate('document.documentElement.scrollHeight'),'errors':errors,**info})
                page.close()
        # Inspect native SVG text bounds at each component's intrinsic size.
        bounds=[]
        for path in (ROOT/'assets').rglob('*.svg'):
            page=browser.new_page()
            page.goto(path.as_uri())
            offending=page.evaluate('''() => {const s=document.documentElement;const v=s.viewBox.baseVal;return [...document.querySelectorAll('text')].map(t=>({text:t.textContent,b:t.getBBox()})).filter(o=>o.b.x<-.5||o.b.y<-.5||o.b.x+o.b.width>v.width+.5||o.b.y+o.b.height>v.height+.5).map(o=>o.text)}''')
            if offending: bounds.append({'file':str(path.relative_to(ROOT)),'text':offending})
            page.close()
        # Individual SVG screenshots and an animation recorded from actual SVG.
        for label,rel in [('banner','assets/banner.svg'),('banner-mobile','assets/banner-mobile.svg'),('equalizer','assets/animations/contribution-equalizer.svg'),('equalizer-mobile','assets/animations/contribution-equalizer-mobile.svg')]:
            path=ROOT/rel
            page=browser.new_page(viewport={'width':480 if label.endswith('-mobile') else 960,'height':420},reduced_motion='reduce')
            page.goto(path.as_uri())
            page.locator('svg').screenshot(path=OUT/f'{label}.png')
            page.close()
        page=browser.new_page(viewport={'width':960,'height':352})
        page.goto((ROOT/'assets/animations/contribution-equalizer.svg').as_uri())
        frames=[]
        geometry=[]
        for t in range(34):
            page.evaluate('(ms)=>document.getAnimations().forEach(a=>{a.pause();a.currentTime=ms})',t*100)
            geometry.append(page.evaluate('''()=>[...document.querySelectorAll('[data-week]')].map(g=>({count:g.dataset.count,height:g.dataset.height,rects:[...g.querySelectorAll('rect')].map(r=>[r.x.baseVal.value,r.y.baseVal.value,r.width.baseVal.value,r.height.baseVal.value])}))'''))
            frames.append(Image.open(BytesIO(page.screenshot())).convert('RGB'))
        frames[0].save(OUT/'equalizer-animation.gif',save_all=True,append_images=frames[1:],duration=[100]*33+[1800],loop=0)
        stable_geometry=all(frame==geometry[0] for frame in geometry)
        page.emulate_media(reduced_motion='reduce')
        motion_disabled=page.evaluate('document.getAnimations().length===0')
        page.close()
        browser.close()
    report={'views':results,'svg_text_overflows':bounds,'animation_geometry_invariant':stable_geometry,'reduced_motion_disables_animation':motion_disabled}
    (OUT/'visual-checks.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({'views':len(results),'page_overflows':sum(r['overflow'] for r in results),'page_errors':sum(len(r['errors']) for r in results),'svg_text_overflows':bounds,'animation_geometry_invariant':stable_geometry,'reduced_motion_disables_animation':motion_disabled},ensure_ascii=False))

if __name__=='__main__':
    main()
