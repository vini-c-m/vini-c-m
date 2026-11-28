"""Original Purple & Gold vector components. No external image or font loads."""
from datetime import date
from html import escape
import math
from profile_data import weekly, streaks

INK, DEEP, PURPLE, VIBRANT, LIGHT, GOLD, WHITE, MUTED = '#0D1117','#0D0618','#552583','#7540A4','#A16AD2','#FDB927','#F5F5F5','#CDC4DD'

def text(x, y, value, size=16, color=WHITE, weight=400, extra=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" {extra}>{escape(str(value))}</text>'

def rect(x,y,w,h,fill,rx=0,extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {extra}/>'

def line(x,y,x2,y2,color=PURPLE,extra=''):
    return f'<path d="M{x} {y}H{x2}" stroke="{color}" {extra}/>' if y == y2 else f'<path d="M{x} {y}L{x2} {y2}" stroke="{color}" {extra}/>'

def svg(w,h,title,body,description=''):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">
<title id="title">{escape(title)}</title><desc id="desc">{escape(description or title)}</desc>
<defs>
 <linearGradient id="bg" x2="1" y2="1"><stop stop-color="{INK}"/><stop offset="1" stop-color="{DEEP}"/></linearGradient>
 <linearGradient id="gold" x2="0.25" y2="1"><stop stop-color="#FFE6AC"/><stop offset=".45" stop-color="{GOLD}"/><stop offset="1" stop-color="#C78920"/></linearGradient>
 <radialGradient id="glow"><stop stop-color="{PURPLE}" stop-opacity=".36"/><stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/></radialGradient>
 <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{LIGHT}" stroke-opacity=".055"/></pattern>
</defs>
<style>text{{font-family:Arial,Helvetica,sans-serif}} .mono{{font-family:Consolas,'Liberation Mono',monospace}} @keyframes reveal{{from{{opacity:.7}}to{{opacity:1}}}} @keyframes breathe{{0%,100%{{opacity:.3}}50%{{opacity:.65}}}} .reveal{{animation:reveal 1.1s ease-out both}} .pulse{{animation:breathe 5s ease-in-out infinite}} @media(prefers-reduced-motion:reduce){{.reveal,.pulse{{animation:none!important}}}}</style>
{rect(0,0,w,h,'url(#bg)',16)}{rect(.5,.5,w-1,h-1,'none',16,extra=f'stroke="{PURPLE}" stroke-opacity=".65"')}
{body}</svg>\n'''

def name_paths(font_path, value):
    # Design-time dependency only; daily generation does not import fontTools.
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    font = instantiateVariableFont(TTFont(font_path), {'wght':700})
    glyphs, cmap, x, output = font.getGlyphSet(), font.getBestCmap(), 0, []
    for ch in value:
        name = cmap[ord(ch)]
        pen = SVGPathPen(glyphs, ntos=lambda n: str(round(n,2)).rstrip('0').rstrip('.') if '.' in str(round(n,2)) else str(round(n,2)))
        glyphs[name].draw(TransformPen(pen,(1,0,0,1,x,0)))
        output.append(pen.getCommands())
        x += glyphs[name].width - (55 if ch != ' ' else -70)
    return ''.join(output), x, font['head'].unitsPerEm

def banner(paths,width,upem,mobile=False):
    w,h = (480,292) if mobile else (960,296)
    pad = 30 if mobile else 48
    body = rect(0,0,w,h,'url(#grid)',16)
    body += '<defs><linearGradient id="letter-gold" x2=".25" y2="1"><stop stop-color="#FFD565"/><stop offset=".45" stop-color="#FDB927"/><stop offset="1" stop-color="#E6A625"/></linearGradient></defs>'
    body += f'<ellipse cx="{w*.77}" cy="155" rx="{w*.55}" ry="220" fill="url(#glow)"/>'
    # Receding planes and direction lines, no sports pictograms.
    for j in range(4):
        x = w - 180 + j*26
        body += f'<path d="M{x} 28l100 142-100 142" fill="none" stroke="{LIGHT}" stroke-opacity="{.07+j*.02}"/>'
    body += line(pad,35,pad+28,35,GOLD,extra='stroke-width="3"')
    body += text(pad+40,40,'PORTFOLIO / RECIFE, BR',14 if not mobile else 17,MUTED,extra='letter-spacing="1.2" class="mono"')
    if not mobile:
        body += text(912,40,'VM / 001',12,LIGHT,extra='text-anchor="end" letter-spacing="2" class="mono"')
    # Libre Bodoni Bold Italic outlines, with heavier gold strokes, lower shadow,
    # tightened spacing and motion rules inspired by the Lakers wordmark.
    factor = (w-2*pad-24)/(width+upem*.12)
    baseline = 157 if mobile else 194
    # Taller, compact black-italic silhouette with extra forward shear.
    # Reuse the licensed outlines; no change to the original font file.
    stretch=1.62 if mobile else 1.38
    for j in range(3):
        y=baseline-(18+j*13)*(1 if mobile else 1.6)
        body+=line(pad-12-j*2,y,pad+62-j*12,y,GOLD,extra=f'stroke-width="{1.5 if mobile else 2}" stroke-opacity=".5"')
    for dy,fill,stroke in [(4,'#000000','#000000'),(0,'url(#letter-gold)','url(#letter-gold)')]:
        body += f'<path data-lettering="true" d="{paths}" transform="translate({pad},{baseline+dy}) scale({factor},-{factor*stretch}) skewX(7)" fill="{fill}" stroke="{stroke}" stroke-width="62" stroke-linejoin="round" paint-order="stroke"/>'
    body += line(pad,baseline+19,w-pad,baseline+19,GOLD,extra='stroke-opacity=".4"')
    if mobile:
        body += text(pad,209,'FULL STACK DEVELOPER',21,WHITE,700,extra='letter-spacing="1"')
        body += text(pad,234,'IN TRAINING',18,MUTED,extra='letter-spacing="2.5"')
        body += text(pad,272,'Build. Learn. Repeat.',20,GOLD)
    else:
        body += text(pad,239,'FULL STACK DEVELOPER IN TRAINING',19,WHITE,700,extra='letter-spacing="2.4"')
        body += text(pad,274,'Build. Learn. Repeat.',18,MUTED)
        body += text(w-pad,274,'DEVELOPER EDITION',13,LIGHT,extra='text-anchor="end" letter-spacing="2" class="mono"')
    body += f'<circle class="pulse" cx="{w-pad}" cy="{h-40}" r="3" fill="{GOLD}"/>'
    return svg(w,h,'Vinícius Mendes — Full Stack Developer in Training',body,'PORTFOLIO / RECIFE, BR. VINÍCIUS MENDES. Build. Learn. Repeat. Purple & Gold — Developer Edition.')

GLYPHS = {
 'Java':'M7 16h10v3a4 4 0 0 1-8 0v-3m8 0h2a2 2 0 0 1 0 4h-2M9 12c-4-4 7-4 3-9m2 10c-3-3 6-3 3-6M6 23h15',
 'Spring Boot':'M5 21C2 10 10 3 23 3c0 14-6 23-18 18ZM5 21 19 7m-7 7v-5m0 5h5',
 'Python':'M6 13V6q0-3 6-3h6q3 0 3 4v6H9v5M21 13v8q0 3-6 3H9q-3 0-3-4v-7h12V8M11 6h1m3 15h1',
 'FastAPI':'m16 2-11 13h8l-2 11L23 11h-9Z',
 'JavaScript':'M3 3h22v22H3ZM12 9v10q0 3-4 1m14-10q-7-3-7 2c0 4 8 2 7 6q-1 4-7 1',
 'TypeScript':'M3 3h22v22H3ZM6 9h11m-5 0v13m11-12q-7-3-7 2c0 4 8 2 7 6q-1 4-7 1',
 'React':'M14 2v24M2 8l24 12M2 20 26 8M5 5q18-5 18 9T5 23Q-4 8 14 5t9 18',
 'HTML':'m8 6-6 8 6 8m12-16 6 8-6 8M16 3l-5 22',
 'CSS':'M4 3h20l-2 20-8 3-8-3ZM9 9h10l-1 10-4 1-4-1m0-5h8',
 'SQLite':'M4 7c0-6 20-6 20 0s-20 6-20 0Zm0 0v14c0 6 20 6 20 0V7M4 14c0 6 20 6 20 0',
 'SQL':'M4 7c0-6 20-6 20 0s-20 6-20 0Zm0 0v14c0 6 20 6 20 0V7m-14 8 4 3-4 3',
 'Electron':'M5 5c12-8 26 17 18 18S-4 3 5 5Zm18 0C11-3-3 22 5 23S32 3 23 5ZM11 14h6m-3-3v6',
 'Git':'m14 1 13 13-13 13L1 14Zm-5 6 10 10m-7-7v10m0-10h7v7',
 'GitHub':'M14 2a12 12 0 0 0-4 23v-5c-4 0-6-2-6-6 0-2 1-4 2-5V5l5 2h6l5-2v4c1 1 2 3 2 5 0 4-2 6-6 6v5A12 12 0 0 0 14 2Z',
 'REST APIs':'M8 4H3v20h5m12-20h5v20h-5M8 10h12m-4-4 4 4-4 4M20 18H8m4-4-4 4 4 4',
 'Docker':'M2 14h19c1-4 4-4 6-3-1 2-3 4-6 4-1 8-15 11-19-1Zm4-1V8h5v5m0 0V8h5v5m0 0V8h5v5M11 8V3h5v5M6 19h1',
 'PostgreSQL':'M6 24V10C6 0 24 0 24 10v9c0 5-6 6-7 2l-1-11m-5 1h1m8 0h1M6 13C0 9 0 21 6 20m5-3c-3 7 5 10 6 4M9 4c-3-3-7 0-6 5'
}

def icon(name,x,y,size=28,color=LIGHT):
    return f'<g transform="translate({x},{y}) scale({size/28})" fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="{GLYPHS[name]}"/></g>'

def stack(mobile=False):
    w,h = (480,700) if mobile else (960,332)
    groups = [('01 / BACKEND',['Java','Spring Boot','Python','FastAPI']),('02 / FRONTEND',['JavaScript','TypeScript','React','HTML','CSS']),('03 / DATA',['PostgreSQL','SQLite','SQL']),('04 / TOOLS & APIS',['Electron','Docker','Git','GitHub','REST APIs'])]
    body = ''
    if mobile:
        y=24
        for label,items in groups:
            body+=text(24,y+12,label,18,LIGHT,extra='letter-spacing="1" class="mono"')
            for i,name in enumerate(items):
                tx,ty=24+(i%2)*222,y+27+(i//2)*64
                body+=rect(tx,ty,210,56,'#181024',8,extra='stroke="#654282"')
                body+=icon(name,tx+10,ty+6,44,GOLD if name in ('Java','React','PostgreSQL','Docker') else '#C99BF1')
                body+=text(tx+66,ty+35,name,18,WHITE,500)
            y+=27+math.ceil(len(items)/2)*64+12
        return svg(480,y,'The starting lineup — tecnologias verificadas',body,'Java, Spring Boot, Python, FastAPI, JavaScript, TypeScript, React, HTML, CSS, PostgreSQL, SQLite, SQL, Electron, Docker, Git, GitHub e APIs REST. Docker e PostgreSQL comprovados em artefatos técnicos locais do projeto acadêmico, sem publicação de código privado.')
    for gi,(label,items) in enumerate(groups):
        x,y = 28+(gi%2)*464,26+(gi//2)*154
        body += text(x,y+10,label,16,LIGHT,extra='letter-spacing="1" class="mono"')
        for i,name in enumerate(items):
            tilew = (440-(len(items)-1)*8)/len(items)
            tx,ty = x+i*(tilew+8),y+27
            body += rect(tx,ty,tilew,98,'#181024',9,extra='stroke="#654282"')
            body += icon(name,tx+tilew/2-26,ty+8,52,GOLD if name in ('Java','React','PostgreSQL','Docker') else '#C99BF1')
            body += text(tx+tilew/2,ty+84,name,15,WHITE,extra='text-anchor="middle"')
    return svg(w,h,'The starting lineup — tecnologias verificadas',body,'Backend: Java, Spring Boot, Python e FastAPI. Frontend: JavaScript, TypeScript, React, HTML e CSS. Dados: PostgreSQL, SQLite e SQL. Ferramentas: Electron, Docker, Git, GitHub e APIs REST. Docker e PostgreSQL comprovados em artefatos locais do projeto acadêmico; detalhes privados preservados.')

def career(data,mobile=False):
    w,h = (480,396) if mobile else (960,224)
    metrics = [('COMMITS',data['commits'],'busca pública · 365d'),('PULL REQUESTS',data['pull_requests'],'criados · 365 dias'),('REPOSITÓRIOS',data['public_repositories'],'públicos · sem perfil'),('ESTRELAS',data['stars'],'recebidas · sem forks')]
    body = text(26,32,'CAREER / PUBLIC RECORD',17 if mobile else 15,LIGHT,extra='class="mono" letter-spacing="1.2"')
    for i,(label,value,caption) in enumerate(metrics):
        x,y = (24+(i%2)*230,50+(i//2)*142) if mobile else (24+i*234,50)
        tw=210 if mobile else 210
        body += rect(x,y,tw,130,'#110C1C',10,extra='stroke="#654282"')
        body += text(x+16,y+26,label,16 if mobile else 14,LIGHT,700,extra='letter-spacing=".6"')
        body += text(x+16,y+80,f'{value:02d}',46 if value<10000 else 34,GOLD,700,extra='class="mono" letter-spacing="-2"')
        body += line(x+16,y+93,x+194,y+93,PURPLE)
        body += text(x+16,y+116,caption,16 if mobile else 14,MUTED)
    stamp=data.get('as_of',str(date.fromisoformat(data['end'])))
    if mobile:
        body += text(26,h-43,f'Commits/PRs: {data["start"]} — {data["end"]}',15,MUTED)
        body += text(26,h-19,f'Repositórios/estrelas: {stamp} UTC',15,MUTED)
    else:
        body += text(26,h-17,f'Commits/PRs: {data["start"]} — {data["end"]} UTC  /  Repositórios/estrelas: {stamp}',12,MUTED,extra='class="mono"')
    return svg(w,h,'Career stats — métricas públicas com escopo explícito',body,'Commits são resultados da busca pública por autor e data de committer; não são todos os commits da carreira. Pull requests criados no período. Repositórios públicos próprios, exceto perfil. Estrelas de repositórios próprios sem forks e sem perfil. Snapshot até '+data['end']+'.')

def languages(data,mobile=False):
    w,h = (480,254) if mobile else (960,210)
    total = sum(data['languages'].values())
    values = list(data['languages'].items())[:4]
    if len(data['languages'])>4:
        values.append(('Outras',sum(list(data['languages'].values())[4:])))
    colors = [GOLD,LIGHT,VIBRANT,PURPLE,'#7D7391']
    body = text(26,35,'LANGUAGE DISTRIBUTION',17 if mobile else 15,LIGHT,extra='letter-spacing="1.2" class="mono"')
    body += text(26,61,'Bytes de código em repositórios públicos próprios',16,MUTED)
    xpos=26
    for (label,size),color in zip(values,colors):
        length = (w-52)*size/total if total else 0
        body += rect(xpos,84,length,12,color,1)
        xpos+=length
    for i,((label,size),color) in enumerate(zip(values,colors)):
        x,y = (26+(i%3)*148,135+(i//3)*54) if mobile else (26+i*180,140)
        body += rect(x,y-13,5,20,color,1)
        body += text(x+16,y,label,20 if mobile else 17,WHITE,700)
        body += text(x+16,y+21,f'{(100*size/total if total else 0):.2f}%',17 if mobile else 15,MUTED,extra='class="mono"')
    if mobile:
        body += text(26,h-18,'Bytes / sem forks e perfil · não é proficiência',16,MUTED)
    else:
        body += text(26,h-17,'Sem forks e sem perfil · distribuição por bytes, não proficiência',14,MUTED)
    return svg(w,h,'Linguagens — distribuição de bytes públicos',body,'Não representa habilidade, tempo de experiência ou linhas de código. Exclui forks e o repositório de perfil. Dados da API de linguagens do GitHub.')

def streak(data,mobile=False):
    current,longest = streaks(data['days'])
    total=sum(d['count'] for d in data['days'])
    w,h = (480,174) if mobile else (960,142)
    body=''
    for i,(value,label) in enumerate([(total,'CONTRIBUIÇÕES'),(current,'SEQUÊNCIA ATUAL'),(longest,'MAIOR SEQUÊNCIA')]):
        cell=w/3
        x=cell*i+cell/2
        body+=text(x,65 if not mobile else 61,str(value),34 if mobile else 38,GOLD,700,extra='text-anchor="middle" class="mono"')
        body+=text(x,89,label,15 if mobile else 14,LIGHT,extra='text-anchor="middle"')
        if i:
            body+=line(cell*i,28,cell*i,105,PURPLE)
    if mobile:
        body+=text(24,127,'Sequências em dias · limitadas aos 365 dias',17,MUTED)
        body+=text(24,153,'Atual: termina em '+data['end']+' / UTC',16,MUTED)
    else:
        body+=text(24,129,'365 dias / calendário visível · sequências em dias, limitadas ao recorte · atual termina em '+data['end'],12,MUTED)
    return svg(w,h,'Contribuições e sequências no período',body,f'{total} contribuições. Sequência atual: {current} dias consecutivos terminando em {data["end"]}. Maior sequência dentro do período: {longest} dias. O calendário pode incluir totais privados anonimizados se o titular os tornou visíveis. Não é um recorde de toda a carreira.')

PROJECTS=[
 {'slug':'automatizador-diarias','num':'01','name':'Automatizador de Diárias','category':'WORKFLOW AUTOMATION','lines':['Do PDF à conferência de dados.','Extração de documentos, cruzamento de informações','e validação para apoiar processos administrativos.'],'mobile':['Do PDF à conferência de dados.','Extração de documentos, cruzamento de','informações e validação para apoiar','processos administrativos.'],'tech':'Python / FastAPI / TypeScript / React / SQLite','url':'https://github.com/vini-c-m/ExtratorDiarias','symbol':'flow'},
 {'slug':'calculadora-fullstack','num':'02','name':'Calculadora Full Stack','category':'SCIENTIFIC / DESKTOP','lines':['Uma interface. Um motor de cálculo próprio.','API de cálculo científico em camadas, interface React','e aplicação desktop empacotada com Electron.'],'mobile':['Uma interface. Um motor de cálculo próprio.','API de cálculo científico em camadas,','interface React e aplicação desktop','empacotada com Electron.'],'tech':'Java / Spring Boot / React / Electron','url':'https://github.com/vini-c-m/calculadora-fullstack','symbol':'calc'},
 {'slug':'aureon-finance','num':'03','name':'Aureon Finance','category':'PERSONAL FINANCE','lines':['Organização financeira com visão de patrimônio.','Gestão financeira pessoal, processamento de documentos,','classificação de transações e acompanhamento patrimonial.'],'mobile':['Organização financeira e patrimônio.','Gestão financeira pessoal, processamento','de documentos, classificação de transações','e acompanhamento patrimonial.'],'tech':'Apresentação conceitual autorizada pelo autor','url':None,'symbol':'layers'},
 {'slug':'hemochain','num':'04','name':'HemoChain','category':'ACADEMIC / HEALTHCARE','lines':['Tecnologia aplicada à saúde.','Projeto acadêmico de desenvolvimento de software','relacionado à saúde e à doação de sangue.'],'mobile':['Tecnologia aplicada à saúde.','Projeto acadêmico de desenvolvimento','de software relacionado à saúde','e à doação de sangue.'],'tech':'Projeto acadêmico / descrição autorizada pelo autor','url':None,'symbol':'chain'}
]

PROJECT_COPY = {
 'flow': ['Extração de PDFs, cruzamento de', 'informações e validação de dados', 'para processos administrativos.'],
 'calc': ['API de cálculo científico em camadas,', 'interface React e aplicação desktop', 'empacotada com Electron.'],
 'layers': ['Gestão financeira, processamento de', 'documentos, classificação de transações', 'e acompanhamento patrimonial.'],
 'chain': ['Projeto acadêmico de software', 'relacionado à saúde e à', 'doação de sangue.']
}

def project(p,mobile=False):
    w,h=(480,236) if mobile else (468,266)
    accent={'flow':'#C99BF1','calc':GOLD,'layers':'#FFD783','chain':'#B994E8'}[p['symbol']]
    body=rect(0,0,w,5,accent,2)
    body+=text(24,32,p['num']+' / '+p['category'],14,accent,extra='class="mono" letter-spacing=".4"')
    body+=text(24,66 if mobile else 74,p['name'],26,WHITE,700,extra='letter-spacing="-.6"')
    shapes={
      'flow':'M0 0h16v16H0Zm16 8h10v14h12m-5-5 5 5-5 5M38 14h16v16H38Z',
      'calc':'M0 3h43v27H0ZM8 10h27M8 18h6m-3-3v6m12-3h10',
      'layers':'m0 8 22-8 22 8-22 8Zm0 10 22 8 22-8M0 28l22 8 22-8',
      'chain':'M0 8 8 0h12l8 8v12l-8 8H8l-8-8Zm28 0 8-8h12l8 8v12l-8 8H36l-8-8M21 14h14'
    }
    body+=f'<g transform="translate({w-77},18) scale(.7)" fill="none" stroke="{accent}" stroke-width="1.6" opacity=".45"><path d="{shapes[p["symbol"]]}"/></g>'
    # Different corner geometry keeps each project recognizable within one system.
    if p['symbol']=='flow':
        body+=f'<path d="M{w-6} 105v43l-23 23" fill="none" stroke="{accent}" stroke-opacity=".22"/>'
    elif p['symbol']=='calc':
        for k in range(3):body+=rect(w-18-k*12,124,4,4,accent,1,extra='opacity=".35"')
    elif p['symbol']=='layers':
        body+=f'<path d="M{w-60} 174l50-20v13l-50 20Z" fill="{accent}" opacity=".06"/>'
    else:
        body+=f'<path d="M{w-15} 112v44m-22-22h44" stroke="{accent}" stroke-opacity=".18"/>'
    for i,value in enumerate(PROJECT_COPY[p['symbol']]):
        body+=text(24,(99 if mobile else 112)+i*23,value,19 if mobile else 18,MUTED)
    body+=line(24,h-80,w-24,h-80,accent,extra='stroke-opacity=".35"')
    tech=p['tech']
    import textwrap
    rows=textwrap.wrap(tech,44)
    for i,value in enumerate(rows):
        body+=text(24,h-58+i*21,value,16,accent)
    body+=text(24,h-15,'REPOSITÓRIO PÚBLICO ↗' if p['url'] else 'DESCRIÇÃO AUTORIZADA',14,accent,extra='class="mono" letter-spacing=".6"')
    return svg(w,h,p['name'],body,' '.join(p['lines'])+' '+p['tech']+'. '+('Link no README, abaixo do grid.' if p['url'] else 'Descrição autorizada, sem link privado.'))

def project_grid(mobile=False):
    # Each nested SVG keeps its own namespaced definitions and accessible title.
    import re
    cw,ch=(480,236) if mobile else (468,266)
    gap=12 if mobile else 24
    w,h=(480,4*ch+3*gap) if mobile else (960,2*ch+gap)
    body=''
    for i,p in enumerate(PROJECTS):
        x,y=(0,i*(ch+gap)) if mobile else ((i%2)*(cw+gap),(i//2)*(ch+gap))
        card=project(p,mobile)
        prefix=f'project-{i}-'
        ids=re.findall(r'id="([^"]+)"',card)
        for ident in ids:
            card=card.replace(f'id="{ident}"',f'id="{prefix}{ident}"').replace(f'url(#{ident})',f'url(#{prefix}{ident})')
        card=card.replace('aria-labelledby="title desc"',f'aria-labelledby="{prefix}title {prefix}desc"')
        card=card.replace('<svg ',f'<svg x="{x}" y="{y}" ',1)
        body+=card
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="grid-title grid-desc"><title id="grid-title">Featured projects</title><desc id="grid-desc">Grid de quatro projetos: Automatizador de Diárias, Calculadora Full Stack, Aureon Finance e HemoChain. Duas colunas no desktop e uma no mobile. Links públicos no README abaixo da imagem.</desc>{body}</svg>\n'

def equalizer(data,mobile=False):
    weeks=weekly(data)
    peak=max((g['count'] for g in weeks), default=0)
    total=sum(g['count'] for g in weeks)
    w,h=(480,366) if mobile else (960,352)
    left,right= (30,28) if mobile else (46,32)
    top,base=(112,250) if mobile else (108,254)
    chart_w=w-left-right
    chart_h=base-top
    max_segments=24
    unit=chart_h/max_segments
    step=chart_w/len(weeks)
    bar_w=step*(.68 if mobile else .62)
    body=rect(0,0,w,h,'url(#grid)',16)
    body+='''<defs>
<linearGradient id="led-low" x2="0" y2="1"><stop stop-color="#A16AD2"/><stop offset="1" stop-color="#7540A4"/></linearGradient>
<linearGradient id="led-mid" x2="0" y2="1"><stop stop-color="#C99BF1"/><stop offset="1" stop-color="#9253C1"/></linearGradient>
<linearGradient id="led-high" x2="0" y2="1"><stop stop-color="#E4C7FF"/><stop offset="1" stop-color="#A16AD2"/></linearGradient>
<linearGradient id="led-gold" x2="0" y2="1"><stop stop-color="#FFF0BE"/><stop offset="1" stop-color="#FDB927"/></linearGradient>
<filter id="led-glow" x="-35%" y="-90%" width="170%" height="280%"><feGaussianBlur stdDeviation=".65"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>'''
    body+=f'''<style>@keyframes energize{{0%{{opacity:.58}}45%{{opacity:1}}70%{{opacity:.85}}100%{{opacity:1}}}}.segment{{animation:energize 1.4s ease-out both}}@keyframes panel-sweep{{0%{{opacity:0;transform:translateY(0)}}20%{{opacity:.28}}100%{{opacity:0;transform:translateY(-{chart_h}px)}}}}.panel-sweep{{opacity:0;animation:panel-sweep 2.5s ease-out .15s both}}@media(prefers-reduced-motion:reduce){{.segment,.panel-sweep{{animation:none!important}}.panel-sweep{{display:none}}}}</style>'''
    body+=f'<ellipse cx="{w*.63}" cy="220" rx="{w*.55}" ry="180" fill="url(#glow)"/>'
    body+=text(26 if mobile else 34,31,'CONTRIBUTION FREQUENCY',17 if mobile else 15,LIGHT,extra='letter-spacing="1.1" class="mono"')
    body+=text(26 if mobile else 34,72,str(total),36,GOLD,700,extra='class="mono"')
    body+=text(110 if mobile else 130,69,'CONTRIBUIÇÕES / 365 DIAS',16 if mobile else 15,MUTED,extra='class="mono"')
    body+=text(26 if mobile else 34,96,f'{data["start"]} — {data["end"]} / UTC',15 if mobile else 14,MUTED,extra='class="mono"')
    if mobile:
        body+=text(w-26,96,f'PICO {peak}',15,LIGHT,extra='text-anchor="end" class="mono"')
    if not mobile:
        body+=text(w-34,69,f'{len(weeks)} SEMANAS / PICO {peak}',13,LIGHT,extra='text-anchor="end" class="mono"')
    for fraction in (.5,1):
        y=base-chart_h*fraction
        body+=line(left,y,w-right,y,PURPLE,extra='stroke-opacity=".4" stroke-dasharray="2 6"')
    body+=line(left,base,w-right,base,LIGHT,extra='stroke-opacity=".4"')
    month_positions={}
    for i,g in enumerate(weeks):
        x=left+i*step+(step-bar_w)/2
        height=chart_h*g['count']/peak if peak else 0
        # Exact linear envelope. Segment gaps are clipped from the envelope;
        # a fractional top segment preserves height, including one contribution.
        segments=math.ceil(height/unit) if height else 0
        body+=f'<g data-week="{g["week"]}" data-count="{g["count"]}" data-height="{height:.6f}"><title>{g["start"]} a {g["end"]}: {g["count"]} contribuições ({g["days"]} dias)</title>'
        for j in range(segments):
            offset=j*unit
            seg_h=min(unit*.72,height-offset)
            y=base-offset-seg_h
            # Keep exact envelope at each segment boundary, including last sliver.
            if j==segments-1:
                y=base-height
                seg_h=height-offset
            color = 'url(#led-low)' if j<5 else 'url(#led-mid)' if j<14 else 'url(#led-high)'
            if j>=20 or (peak and g['count']>=peak*.8 and j>=segments-3):
                color='url(#led-gold)'
            body+=rect(round(x,3),round(y,4),round(bar_w,3),round(seg_h,4),color,.6,extra=f'class="segment" filter="url(#led-glow)" style="animation-delay:{i*.009+j*.022:.3f}s"')
        if g['count']==0:
            body+=line(round(x,3),base+4,round(x+bar_w,3),base+4,LIGHT,extra='stroke-opacity=".35"')
        body+='</g>'
        # Label first included week's month, then the week containing a month start.
        d=date.fromisoformat(g['end'])
        key=(d.year,d.month)
        month_positions.setdefault(key,[]).append(i)
    previous_label=None
    for (_,month),indices in month_positions.items():
        label=['JAN','FEV','MAR','ABR','MAI','JUN','JUL','AGO','SET','OUT','NOV','DEZ'][month-1]
        xpos=left+(sum(indices)/len(indices)+.5)*step
        label_y=base+40 if mobile and previous_label is not None and xpos-previous_label<26 else base+27
        body+=text(round(xpos,2),label_y,label,12,MUTED,extra='class="mono" text-anchor="middle"')
        previous_label=xpos
    body+=line(left,base,w-right,base,'#E4C7FF',extra='class="panel-sweep" stroke-width="1"')
    body+=text(26 if mobile else 34,h-43,'Consistency builds greatness.',20 if mobile else 21,WHITE,600)
    body+=text(26 if mobile else 34,h-18,f'Escala linear: 0–{peak} / semana · zero = vazio',16 if mobile else 14,MUTED)
    desc=f'Equalizador digital autoral. {len(weeks)} semanas de domingo a sábado, recortadas de {data["start"]} a {data["end"]}, incluindo semanas parciais. Total {total}, pico semanal {peak}. Altura igual à contagem dividida pelo pico, sem arredondamento para segmentos inteiros. Semanas zeradas não têm barras. Calendário visível do GitHub; pode conter totais privados anonimizados quando publicados pelo titular. A energização progressiva dos segmentos altera somente a opacidade, acompanhada de uma linha decorativa de varredura. Contagens, posições e alturas das barras são constantes. Sem animação, as barras ficam totalmente visíveis.'
    return svg(w,h,'The grind never stops — Equalizador Digital Purple & Gold',body,desc)

def footer(mobile=False):
    w,h=(480,148) if mobile else (960,116)
    body=f'<ellipse cx="{w/2}" cy="130" rx="{w/2}" ry="150" fill="url(#glow)"/>'
    body+=line(26,28,w-26,28,PURPLE)
    body+=line(26,28,90,28,GOLD,extra='stroke-width="2"')
    if mobile:
        body+=text(26,65,'Championship mentality.',22,WHITE,700)
        body+=text(26,94,'One commit at a time.',20,GOLD)
    else:
        body+=text(34,72,'Championship mentality. One commit at a time.',24,WHITE,600)
    body+=text(26 if mobile else 34,h-20,'VINÍCIUS MENDES / PURPLE & GOLD',14 if mobile else 13,LIGHT,extra='letter-spacing="1.4" class="mono"')
    return svg(w,h,'Championship mentality. One commit at a time.',body)

def contact(label,kind):
    glyph={'email':'M3 6h24v18H3ZM3 6l12 10L27 6','linkedin':'M4 11v14m0-21v1m8 20V11m0 6c0-8 13-8 13 0v8','github':GLYPHS['GitHub'],'portfolio':'M3 5h24v20H3ZM3 11h24M7 8h1m3 0h1m-3 10 4-3m-4 3 4 3m9-6-4 3 4 3'}[kind]
    body=f'<g transform="translate(18 12)" fill="none" stroke="{GOLD}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="{glyph}"/></g>'
    body+=text(60,33,label,17,WHITE,600)
    body+=line(18,49,190,49,GOLD,extra='stroke-opacity=".45"')
    return svg(216,62,label,body)

def dynamic_assets(data):
    out={}
    for mobile in (False,True):
        suffix='-mobile' if mobile else ''
        for name,fn in [('career-stats',career),('languages',languages),('streak',streak)]:
            out[f'assets/cards/{name}{suffix}.svg']=fn(data,mobile)
        out[f'assets/animations/contribution-equalizer{suffix}.svg']=equalizer(data,mobile)
    return out
