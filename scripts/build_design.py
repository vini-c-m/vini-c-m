"""Regenerate the static visual identity. Requires fontTools only at design time."""
import json
from pathlib import Path
from html import escape
from render import banner, name_paths, stack, project, project_grid, PROJECTS, footer, contact, icon, svg
from update_profile import publish

ROOT=Path(__file__).resolve().parents[1]

def picture(path,alt):
    stem=path[:-4]
    return f'<picture>\n  <source media="(max-width: 600px)" srcset="{stem}-mobile.svg">\n  <img src="{path}" width="960" alt="{escape(alt,quote=True)}">\n</picture>'

def main():
    outlines,width,upem=name_paths(ROOT/'design/fonts/LibreBodoni-Italic[wght].ttf','VINÍCIUS MENDES')
    files={}
    for mobile in (False,True):
        suffix='-mobile' if mobile else ''
        files[f'assets/banner{suffix}.svg']=banner(outlines,width,upem,mobile)
        files[f'assets/stack{suffix}.svg']=stack(mobile)
        files[f'assets/footer{suffix}.svg']=footer(mobile)
        files[f'assets/projects/project-grid{suffix}.svg']=project_grid(mobile)
        for p in PROJECTS:
            files[f'assets/projects/{p["slug"]}{suffix}.svg']=project(p,mobile)
    from render import GLYPHS
    for label in GLYPHS:
        slug=label.lower().replace(' ','-')
        files[f'assets/icons/{slug}.svg']=svg(40,40,label,icon(label,6,6))
    config=json.loads((ROOT/'profile.json').read_text(encoding='utf-8'))
    contact_html=[]
    for kind,label in [('linkedin','LinkedIn'),('email','E-mail'),('portfolio','Portfólio'),('github','GitHub')]:
        files[f'assets/contacts/{kind}.svg']=contact(label,kind)
        url=config['contacts'].get(kind)
        if url:
            from urllib.parse import urlparse
            parsed=urlparse(url)
            if parsed.scheme!='https' and not(kind=='email' and parsed.scheme=='mailto'):
                raise ValueError('Contacts require HTTPS or mailto')
            contact_html.append(f'<a href="{escape(url,quote=True)}"><img src="assets/contacts/{kind}.svg" width="216" alt="{label} de Vinícius Mendes"></a>')
    readme=picture('assets/banner.svg','Vinícius Mendes — Full Stack Developer in Training. Recife, BR. Build. Learn. Repeat.')
    readme+='\n\nEstudante de **Análise e Desenvolvimento de Sistemas**, construindo soluções full stack com foco em organização, aprendizado e problemas reais.\n\n'
    readme+='## 01 — THE STARTING LINEUP\n\n'+picture('assets/stack.svg','Tecnologias com utilização comprovada: Java, Spring Boot, Python, FastAPI, JavaScript, TypeScript, React, HTML, CSS, PostgreSQL, SQLite, SQL, Electron, Docker, Git, GitHub e APIs REST. Docker e PostgreSQL verificados em artefatos locais do projeto acadêmico; detalhes privados preservados.')
    readme+='\n\n## 02 — CAREER STATS\n\n'
    for name,alt in [('career-stats','Commits e pull requests no período de 365 dias; repositórios e estrelas públicos. Escopos e datas em cada card.'),('languages','Linguagens por bytes de código nos repositórios públicos próprios, sem forks ou perfil. Não representa proficiência.'),('streak','Contribuições e sequências em dias, limitadas aos 365 dias analisados. Não são recordes de toda a carreira.')]:
        readme+=picture(f'assets/cards/{name}.svg',alt)+'\n\n'
    readme+='<details>\n<summary>Escopo dos dados e metodologia</summary>\n\nCommits: resultados indexados da busca pública do GitHub por autor e data de committer. PRs: criados no período. Ambos excluem este repositório. Linguagens: bytes da API, sem forks; não representam proficiência. Sequências limitadas ao recorte de 365 dias. O calendário visível pode incluir totais privados anonimizados se publicados pelo titular.\n\n[Metodologia completa e atualização](docs/MAINTENANCE.md).\n\n</details>\n\n'
    readme+='## 03 — FEATURED PROJECTS\n\n'
    readme+=picture('assets/projects/project-grid.svg','Projetos: '+' '.join(p['name']+'. '+' '.join(p['lines']) for p in PROJECTS))+'\n\n'
    readme+='[Automatizador de Diárias ↗](https://github.com/vini-c-m/ExtratorDiarias) · [Calculadora Full Stack ↗](https://github.com/vini-c-m/calculadora-fullstack) · [Mais projetos](https://github.com/vini-c-m?tab=repositories)\n\n'
    readme+='Aureon Finance e HemoChain: descrições autorizadas, sem links privados.\n\n'
    readme+='## 04 — THE GRIND NEVER STOPS\n\n'+picture('assets/animations/contribution-equalizer.svg','Equalizador Digital Purple & Gold: cada barra representa uma semana real; escala linear, semanas parciais recortadas e semanas zeradas sem preenchimento. O período e o pico estão identificados no gráfico.')
    readme+='\n\nEscala linear · semanas reais · [Dados e escala](docs/MAINTENANCE.md#dados-e-escala).\n\n'
    readme+='## 05 — CONNECT WITH ME\n\n'+'\n'.join(contact_html)+'\n\n'
    readme+=picture('assets/footer.svg','Championship mentality. One commit at a time.')+'\n'
    files['README.md']=readme
    print(f'{publish(files)} design files changed.')

if __name__=='__main__':
    main()
