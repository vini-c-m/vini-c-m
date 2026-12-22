"""Compact GitHub-native composition. Standard library, no browser JavaScript."""
from datetime import date
from html import escape
import json
import math
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from profile_data import weekly, streaks

ROOT=Path(__file__).resolve().parents[1]
NS={'s':'http://www.w3.org/2000/svg'}
PURPLE,GOLD,LILAC='#552583','#FDB927','#A16AD2'
THEMES={'dark':{'text':'#E6EDF3','muted':'#B6ACCA','accent':GOLD,'rule':'#7540A4'},'light':{'text':'#24292F','muted':'#57606A','accent':PURPLE,'rule':'#A16AD2'}}
START='<!-- NATIVE-DATA:START -->'
END='<!-- NATIVE-DATA:END -->'

def text(x,y,value,size=14,fill='#24292F',weight=400,extra=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" {extra}>{escape(str(value))}</text>'

def wrap_svg(w,h,title,body,desc=''):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc"><title id="title">{escape(title)}</title><desc id="desc">{escape(desc or title)}</desc><style>text{{font-family:Arial,Helvetica,sans-serif}}</style>{body}</svg>\n'

def picture(stem,alt,width,mobile=False):
    sources=''
    if mobile:
        for theme in ('dark','light'):
            sources+=f'  <source media="(max-width: 600px) and (prefers-color-scheme: {theme})" srcset="{stem}-mobile-{theme}.svg">\n'
    for theme in ('dark','light'):
        sources+=f'  <source media="(prefers-color-scheme: {theme})" srcset="{stem}-{theme}.svg">\n'
    return f'<picture>\n{sources}  <img src="{stem}-light.svg" width="{width}" alt="{escape(alt,quote=True)}">\n</picture>'

def wordmark(theme):
    source=ET.parse(ROOT/'assets/banner.svg').getroot()
    defs=next(e for e in source.findall('s:defs',NS) if e.find("s:linearGradient[@id='letter-gold']",NS) is not None)
    paths=source.findall("s:path[@data-lettering='true']",NS)
    assert len(paths)==2
    # Keep both approved path elements byte-for-byte in their attribute values.
    body=ET.tostring(defs,encoding='unicode').replace('ns0:','').replace(':ns0','')
    if theme=='light':
        outline=ET.Element(paths[1].tag,dict(paths[1].attrib))
        outline.attrib.update({'fill':PURPLE,'stroke':PURPLE,'stroke-width':'82'})
        outline.attrib.pop('data-lettering',None)
        body+=ET.tostring(outline,encoding='unicode').replace('ns0:','').replace(':ns0','')
    for path in paths:
        body+=ET.tostring(path,encoding='unicode').replace('ns0:','').replace(':ns0','')
    return wrap_svg(900,166,'VINÍCIUS MENDES',f'<svg x="0" y="0" width="900" height="166" viewBox="30 45 900 166">{body}</svg>','Lettering aprovado preservado. Fundo transparente; contorno de contraste adicional apenas no tema claro.')

def icon_body(name):
    color=GOLD if name in ('Java','Python','PostgreSQL','Docker','GitHub') else '#D0ABF2'
    body='<rect x=".5" y=".5" width="55" height="55" rx="12" fill="#190C29" stroke="#7540A4" stroke-opacity=".7"/>'
    source=ROOT/'design/vendors/devicon'/ (name.lower().replace(' ','-')+'.svg')
    if source.exists():
        logo=ET.parse(source).getroot()
        for e in logo.iter():
            # Preserve recognizable geometry, recolor its positive shapes only.
            if e.attrib.get('fill')!='none':e.set('fill',color)
            if 'style' in e.attrib:
                e.set('style',re.sub(r'fill:(?!none)[^;]+',f'fill:{color}',e.attrib['style']))
        logo.set('x','11');logo.set('y','11');logo.set('width','34');logo.set('height','34')
        body+=ET.tostring(logo,encoding='unicode').replace('ns0:','').replace(':ns0','')
    elif name=='SQL':
        # SQL and REST are concepts, not products with an official brand mark.
        body+='<g fill="none" stroke="#D0ABF2" stroke-width="1.6"><ellipse cx="28" cy="17" rx="13" ry="5"/><path d="M15 17v21c0 7 26 7 26 0V17M15 27c0 7 26 7 26 0"/></g>'
        body+=text(28,38,'SQL',8,GOLD,700,'text-anchor="middle"')
    elif name=='REST APIs':
        body+=text(28,30,'{ }',22,color,700,'text-anchor="middle"')+text(28,43,'REST',8,GOLD,700,'text-anchor="middle"')
    else:raise ValueError(f'Missing verified logo: {name}')
    return body

def individual_icon(name):
    return wrap_svg(56,56,name,icon_body(name),'Logotipo reconhecível em contêiner individual Purple & Gold; SQL e REST usam símbolos descritivos.')

def breathing_icon(name, mobile=False):
    index=PRIMARY.index(name)
    # Fixed image slots reserve the entire travel, so only the artwork moves.
    travel=6 if mobile else 12
    position=index/(len(PRIMARY)-1)
    shift=round(travel*(2*position-1),2)
    x=(travel-shift)/2
    style=f'''<style>
@keyframes breathe {{
  0%,90%,100% {{ transform:translateX(0); }}
  40%,50% {{ transform:translateX({shift:g}px); }}
}}
.tile {{ animation:breathe 3s ease-in-out infinite; }}
@media (prefers-reduced-motion:reduce) {{ .tile {{ animation:none; }} }}
</style>'''
    tile=f'<g class="tile"><svg x="{x:g}" width="48" height="48" viewBox="0 0 56 56">{icon_body(name)}</svg></g>'
    return wrap_svg(48+travel,48,name,style+tile)

def separator():
    return wrap_svg(720,6,'Separador decorativo','<defs><linearGradient id="line" gradientUnits="userSpaceOnUse" x1="0" x2="720"><stop stop-color="#552583" stop-opacity="0"/><stop offset=".2" stop-color="#7540A4"/><stop offset=".66" stop-color="#FDB927"/><stop offset="1" stop-color="#FDB927" stop-opacity="0"/></linearGradient></defs><path d="M0 3H720" stroke="url(#line)" stroke-width="1"/>')

METRIC_GLYPHS=[
    'M4 3v10M4 6h6a3 3 0 0 0 3-3M2 2h4v3H2Zm0 9h4v3H2Zm9-11h4v3h-4Z',
    'M4 3v11M12 3v7a4 4 0 0 1-4 4H4M2 1h4v4H2Zm8 0h4v4h-4ZM2 12h4v4H2Z',
    'M2 2h10v13H2ZM2 11h10M5 5h4M5 8h3M12 3h2v12h-2',
    'm8 1 2.1 4.2 4.6.7-3.4 3.3.8 4.6L8 11.6l-4.1 2.2.8-4.6L1.3 5.9l4.6-.7Z',
]

def card_frame(c):
    return f'<rect x=".5" y=".5" width="339" height="141" rx="11" fill="none" stroke="{c["rule"]}" stroke-opacity=".65" stroke-width="1"/>'

def tilt_card(body, delay=0):
    # Each image keeps its full viewport for the surrounding README link.
    # Hinge at the top so the bottom edge rises inside the viewport.
    return f'''<defs><g id="card-art">{body}</g></defs><style>
@keyframes tilt {{
  0%,27.5%,100% {{ transform:perspective(520px) rotateX(0deg); }}
  13.75% {{ transform:perspective(520px) rotateX(-15deg); }}
}}
.tilt {{ width:100%; height:100%; transform-origin:50% 0%; animation:tilt 2s {delay:g}s ease-in-out infinite; }}
.tilt svg {{ display:block; }}
@media (prefers-reduced-motion:reduce) {{ .tilt {{ animation:none; }} }}
</style><switch>
<foreignObject width="340" height="142" requiredExtensions="http://www.w3.org/1999/xhtml">
  <div xmlns="http://www.w3.org/1999/xhtml" class="tilt"><svg xmlns="http://www.w3.org/2000/svg" width="340" height="142"><use href="#card-art"/></svg></div>
</foreignObject>
<use href="#card-art"/>
</switch>'''

def career(data,theme):
    c=THEMES[theme]
    body=card_frame(c)+text(14,27,'CAREER STATS',14,c['accent'],700)
    body+=f'<path d="M14 39H326" stroke="{c["rule"]}" stroke-opacity=".35"/>'
    for i,(label,value) in enumerate([('Commits',data['commits']),('PRs',data['pull_requests']),('Repos*',data['public_repositories']),('Estrelas*',data['stars'])]):
        x=14+i*79
        body+=f'<path d="{METRIC_GLYPHS[i]}" transform="translate({x} 51) scale(.72)" fill="none" stroke="{c["rule"]}" stroke-width="1.3" stroke-linejoin="round"/>'
        body+=text(x+16,62,label,11,c['text'])
        body+=text(x,96,value,29,c['accent'],700)
    body+=text(14,125,'365d: commits/PRs · * sem perfil; estrelas sem forks',11,c['muted'])
    return wrap_svg(340,142,'Career Stats — métricas públicas',tilt_card(body),'Commits e PRs no período de 365 dias; repositórios e estrelas no momento da coleta. Não são totais vitalícios de commits. Valores detalhados em texto no README.')

def languages(data,theme):
    c=THEMES[theme]
    values=list(data['languages'].items())[:4]
    rest=sum(list(data['languages'].values())[4:])
    if rest:values.append(('Outras',rest))
    total=sum(data['languages'].values())
    colors=['#7540A4','#A16AD2',GOLD,'#C99BF1','#7D7391']
    body=card_frame(c)+text(14,27,'MOST USED LANGUAGES',14,c['accent'],700)
    xpos=14
    for (label,value),color in zip(values,colors):
        w=312*value/total if total else 0
        body+=f'<rect x="{xpos:.4f}" y="43" width="{w:.4f}" height="7" fill="{color}"/>'
        xpos+=w
    for i,((label,value),color) in enumerate(zip(values,colors)):
        x,y=14+(i%3)*106,77+(i//3)*34
        body+=f'<circle cx="{x+3}" cy="{y-4}" r="3" fill="{color}"/>'
        body+=text(x+11,y,label,11,c['text'],600)
        body+=text(x+11,y+14,f'{100*value/total:.2f}%' if total else '0%',11,c['muted'])
    return wrap_svg(340,142,'Most Used Languages — bytes públicos',tilt_card(body,delay=.55),'Proporção de bytes públicos; não representa proficiência. Percentuais e escopo disponíveis em texto no README.')

def equalizer(data,theme,mobile=False):
    c=THEMES[theme]
    weeks=weekly(data)
    peak=max((w['count'] for w in weeks),default=0)
    w,h=(384,160) if mobile else (900,150)
    left,right,top,base=12,12,12,108
    H=base-top
    unit=H/20
    step=(w-left-right)/len(weeks)
    bw=step*.64
    body='''<defs><filter id="gold-glow" x="-80%" y="-150%" width="260%" height="400%"><feGaussianBlur stdDeviation=".65"/></filter></defs>
<style>
/* 8.667% of three seconds is the 260 ms pulse at each column. */
@keyframes wave { 0%,8.666667%,100% { filter:brightness(1); } 4.333333% { filter:brightness(1.5); } }
@keyframes gold-pulse { 0%,8.666667%,100% { opacity:.45; } 4.333333% { opacity:.76; } }
.wave { animation:wave 3s ease-in-out infinite; }
.gold-pulse { animation:gold-pulse 3s ease-in-out infinite; }
@media (prefers-reduced-motion:reduce) { .wave,.gold-pulse { animation:none; } }
</style>'''
    body+=f'<path d="M{left} {base}H{w-right}" fill="none" stroke="{c["muted"]}" stroke-opacity=".35"/>'
    months={}
    for i,g in enumerate(weeks):
        height=H*g['count']/peak if peak else 0
        segments=math.ceil(height/unit) if height else 0
        x=left+i*step+(step-bw)/2
        # Start 600 ms after the icons. Column offsets and pulse span total 2 s.
        delay=.6+1.74*i/max(1,len(weeks)-1)
        motion=f' class="wave" style="animation-delay:{delay:.4f}s"' if segments else ''
        body+=f'<g data-week="{g["week"]}" data-count="{g["count"]}" data-height="{height:.6f}"{motion}>'
        for j in range(segments):
            offset=j*unit
            sh=min(unit*.72,height-offset)
            y=base-offset-sh
            if j==segments-1:y,sh=base-height,height-offset
            color='#7540A4' if j<5 else '#A16AD2' if j<10 else '#B580E3' if j<16 else GOLD
            if theme=='dark':color='#9253C1' if j<5 else '#AF6EE5' if j<10 else '#D0ABF2' if j<16 else '#FFCC4D'
            edge=' stroke="#7540A4" stroke-width=".18"' if theme=='light' else ''
            # Decorative glow stays outside the data groups; only real bars emit it.
            body+=f'<rect x="{x:.4f}" y="{y:.4f}" width="{bw:.4f}" height="{sh:.4f}" rx=".4" fill="{color}"{edge}/>'
        if not segments:
            body+=f'<path d="M{x:.3f} {base+3}h{bw:.3f}" stroke="{c["muted"]}" stroke-opacity=".3"/>'
        body+='</g>'
        if segments>16:
            # Duplicate only the actual gold area as an aria-hidden halo. The
            # data-bearing group's geometry is unchanged and remains testable.
            pulse=f' class="gold-pulse" style="animation-delay:{delay:.4f}s"' if g['count']==peak else ''
            body+=f'<g aria-hidden="true" opacity=".45"{pulse}>'
            for j in range(16,segments):
                offset=j*unit
                sh=min(unit*.72,height-offset);y=base-offset-sh
                if j==segments-1:y,sh=base-height,height-offset
                body+=f'<rect x="{x:.4f}" y="{y:.4f}" width="{bw:.4f}" height="{sh:.4f}" rx=".4" fill="{GOLD}" filter="url(#gold-glow)"/>'
            body+='</g>'
        d=date.fromisoformat(g['end'])
        months.setdefault((d.year,d.month),[]).append(i)
    previous=None
    for (_,month),indices in months.items():
        x=left+(sum(indices)/len(indices)+.5)*step
        y=140 if mobile and previous is not None and x-previous<23 else 129
        label=['JAN','FEV','MAR','ABR','MAI','JUN','JUL','AGO','SET','OUT','NOV','DEZ'][month-1]
        body+=text(round(x,2),y,label,11,c['muted'],extra='text-anchor="middle"')
        previous=x
    return wrap_svg(w,h,'Contribuições semanais — equalizador digital',body,f'{len(weeks)} semanas entre {data["start"]} e {data["end"]}. Pico {peak}; escala linear; zeros sem preenchimento. Imagem animada sem filtros ou controles clicáveis. Dados em texto no README e no snapshot.')

def native_data(data):
    current,longest=streaks(data['days'])
    total=sum(d['count'] for d in data['days'])
    out=f'<p align="center"><strong>{total} contribuições</strong> · {data["start"]} a {data["end"]} · UTC</p>\n\n'
    out+='<details>\n<summary>Dados, sequências e metodologia</summary>\n\n'
    out+='| Métrica | Valor | Escopo |\n| --- | ---: | --- |\n'
    out+=f'| Commits indexados | {data["commits"]} | Busca pública por autor/data de committer no período; sem este perfil |\n'
    out+=f'| PRs criados | {data["pull_requests"]} | Públicos, no período; sem este perfil |\n'
    out+=f'| Repositórios | {data["public_repositories"]} | Públicos próprios, sem este perfil; consulta {data["as_of"]} |\n'
    out+=f'| Estrelas recebidas | {data["stars"]} | Repositórios próprios públicos, sem forks/perfil; consulta {data["as_of"]} |\n'
    out+=f'| Sequência atual | {current} dia(s) | Termina em {data["end"]}; limitada ao recorte |\n'
    out+=f'| Maior sequência | {longest} dia(s) | Somente nos 365 dias analisados |\n\n'
    out+=f'**Escala do equalizador:** {len(weekly(data))} semanas; pico de {max((w["count"] for w in weekly(data)),default=0)} contribuições por semana.\n\n'
    totalbytes=sum(data['languages'].values())
    out+='**Linguagens por bytes públicos:** '+', '.join(f'{k} {100*v/totalbytes:.2f}%' for k,v in data['languages'].items())+'. Não representa proficiência.\n\n' if totalbytes else '**Linguagens:** nenhum byte público nesta consulta.\n\n'
    out+='Calendário visível do GitHub; pode incluir totais privados anonimizados quando publicados pelo titular. Cada barra soma domingo a sábado dentro do recorte; bordas parciais não são extrapoladas. Altura linear = contagem semanal / pico × altura útil. Animação altera somente opacidade. A imagem não oferece tooltips por barra.\n\n[Snapshot real](data/public-snapshot.json) · [Metodologia completa](docs/NATIVE-PROPOSAL.md#dados-e-escala).\n\n</details>'
    return out

def replace_data(readme,data):
    if readme.count(START)!=1 or readme.count(END)!=1:raise ValueError('Native data markers must occur exactly once')
    begin=readme.index(START)+len(START)
    end=readme.index(END)
    if begin>end:raise ValueError('Native data markers are reversed')
    return readme[:begin]+'\n'+native_data(data)+'\n'+readme[end:]

PRIMARY=['Java','Spring Boot','Python','FastAPI','TypeScript','React','PostgreSQL','Docker']
URLS={'Java':'https://dev.java/','Spring Boot':'https://spring.io/projects/spring-boot','Python':'https://www.python.org/','FastAPI':'https://fastapi.tiangolo.com/','JavaScript':'https://developer.mozilla.org/en-US/docs/Web/JavaScript','TypeScript':'https://www.typescriptlang.org/','React':'https://react.dev/','HTML':'https://developer.mozilla.org/en-US/docs/Web/HTML','CSS':'https://developer.mozilla.org/en-US/docs/Web/CSS','PostgreSQL':'https://www.postgresql.org/','SQLite':'https://sqlite.org/','SQL':'https://www.postgresql.org/docs/current/sql.html','Electron':'https://www.electronjs.org/','Docker':'https://www.docker.com/','Git':'https://git-scm.com/','GitHub':'https://github.com/','REST APIs':'https://developer.mozilla.org/en-US/docs/Glossary/REST'}

def linked_icon(name, animate=False):
    slug=name.lower().replace(' ','-')
    label=escape(name,quote=True)
    directory='assets/native/icons'
    if animate:
        art=(f'<picture><source media="(max-width: 600px)" srcset="{directory}/{slug}-breathe-mobile.svg">'
             f'<img src="{directory}/{slug}-breathe.svg" height="48" alt="{label}" title="{label}"></picture>')
    else:
        art=f'<img src="{directory}/{slug}.svg" width="48" height="48" alt="{label}" title="{label}">'
    return f'<a href="{URLS[name]}" title="{label}">{art}</a>'

def primary_icon_row():
    return '\n'.join(linked_icon(name,animate=True) for name in PRIMARY)

def build_readme(data):
    out='<p align="center">\n'+picture('assets/native/wordmark','Vinícius Mendes — lettering aprovado',560)+'\n</p>\n\n'
    out+='<p align="center"><strong>Full Stack Developer in Training · Recife, BR</strong><br>Estudante de Análise e Desenvolvimento de Sistemas.<br>Construindo soluções full stack para problemas reais.</p>\n\n'
    out+='<p align="center"><img src="assets/native/separator.svg" width="680" height="6" alt=""><br>\n'+picture('assets/native/stats-career','Career Stats — valores e escopos em texto no expansor de dados',340)+'\n '+picture('assets/native/stats-languages','Most Used Languages — proporção de bytes públicos, não proficiência',340)+'\n</p>\n\n'
    out+='<h3 align="center">The Starting Lineup</h3>\n\n<p align="center">\n'+primary_icon_row()+'\n</p>\n\n'
    out+='<p align="center">'+' · '.join(PRIMARY)+'</p>\n\n'
    out+='<details>\n<summary>Stack completa e outras experiências</summary>\n\n<p align="center">\n'+' \n'.join(linked_icon(n) for n in URLS if n not in PRIMARY)+'\n</p>\n\n'
    out+='Backend: Java, Spring Boot, Python e FastAPI. Frontend: JavaScript, TypeScript, React, HTML e CSS. Dados: PostgreSQL, SQLite e SQL. Ferramentas: Docker, Electron, Git, GitHub e APIs REST.\n\n**Aureon Finance:** gestão financeira pessoal, processamento de documentos, classificação de transações e acompanhamento patrimonial. Descrição autorizada, sem link privado.\n\n</details>\n\n'
    config=json.loads((ROOT/'profile.json').read_text(encoding='utf-8'))
    links=[]
    for kind,url in config['contacts'].items():
        if url:
            label={'github':'GitHub','linkedin':'LinkedIn','email':'E-mail','portfolio':'Portfólio'}[kind]
            links.append(f'<a href="{escape(url,quote=True)}"><img src="assets/native/contact-{kind}.svg" height="30" alt="{label}"></a>')
    out+='<p align="center">'+' '.join(links)+'<br><img src="assets/native/separator.svg" width="680" height="6" alt=""></p>\n\n'
    out+='<h3 align="center">The Grind Never Stops</h3>\n\n<p align="center">\n'+picture('assets/native/equalizer','Equalizador: semanas reais, escala linear e semanas zeradas sem preenchimento. Dados acessíveis abaixo.',900,True)+'\n</p>\n\n'
    out+=START+'\n'+native_data(data)+'\n'+END+'\n\n<p align="center"><em>Consistency builds greatness.</em></p>\n'
    return out

def dynamic_assets(data):
    files={}
    for theme in THEMES:
        files[f'assets/native/stats-career-{theme}.svg']=career(data,theme)
        files[f'assets/native/stats-languages-{theme}.svg']=languages(data,theme)
        for mobile in (False,True):
            suffix='-mobile' if mobile else ''
            files[f'assets/native/equalizer{suffix}-{theme}.svg']=equalizer(data,theme,mobile)
    return files

def static_assets():
    files={'assets/native/separator.svg':separator()}
    for theme in THEMES:
        files[f'assets/native/wordmark-{theme}.svg']=wordmark(theme)
    for name in URLS:
        slug=name.lower().replace(' ','-')
        files[f'assets/native/icons/{slug}.svg']=individual_icon(name)
        if name in PRIMARY:
            files[f'assets/native/icons/{slug}-breathe.svg']=breathing_icon(name)
            files[f'assets/native/icons/{slug}-breathe-mobile.svg']=breathing_icon(name,mobile=True)
    config=json.loads((ROOT/'profile.json').read_text(encoding='utf-8'))
    for kind,url in config['contacts'].items():
        if not url:continue
        label={'github':'GitHub','linkedin':'LinkedIn','email':'E-mail','portfolio':'Portfólio'}[kind]
        # Compact genuine anchor badge. Only destinations in the authorized
        # configuration are emitted; no placeholder contact links.
        width=112 if kind!='portfolio' else 124
        badge=f'<rect x=".5" y=".5" width="{width-1}" height="29" rx="8" fill="#190C29" stroke="#7540A4"/>'
        if kind=='github':
            logo=ET.parse(ROOT/'design/vendors/devicon/github.svg').getroot()
            logo.set('x','11');logo.set('y','7');logo.set('width','16');logo.set('height','16')
            for e in logo.iter():e.set('fill',GOLD)
            badge+=ET.tostring(logo,encoding='unicode').replace('ns0:','').replace(':ns0','')
        else:
            badge+='<path d="M12 10h14v10H12ZM12 10l7 6 7-6" fill="none" stroke="#FDB927" stroke-width="1.2"/>' if kind=='email' else '<path d="M13 18l10-10m-8 0h8v8" fill="none" stroke="#FDB927" stroke-width="1.4"/>'
        badge+=text(37,20,label,12,'#F5F5F5',600)
        files[f'assets/native/contact-{kind}.svg']=wrap_svg(width,30,label,badge)
    return files
