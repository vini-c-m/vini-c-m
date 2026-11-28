# Manutenção — Purple & Gold / Developer Edition

Implementação local para `vini-c-m/vini-c-m`. Nenhum repositório remoto foi criado ou alterado. O Profile README só será exibido depois que existir um repositório público com esse nome e um `README.md` na raiz, conforme a [documentação do GitHub](https://docs.github.com/en/account-and-profile/how-tos/profile-customization/managing-your-profile-readme).

## Componentes

- `README.md`: composição com Markdown, links HTML e imagens locais.
- `assets/banner*.svg`: nome em outlines da Libre Bodoni Bold Italic; nenhuma fonte remota.
- `assets/stack*.svg` e `assets/icons/`: ícones de interpretação autoral, organizados por camada.
- `assets/projects/`: quatro cards individuais preservados e duas composições `project-grid*.svg`; grade 2×2 no desktop e uma coluna no mobile. Os dois links públicos ficam no README abaixo do grid, pois hyperlinks internos de SVG não são utilizados quando ele é uma imagem.
- `assets/cards/`: estatísticas, distribuição de linguagens e sequências.
- `assets/animations/`: equalizador em desktop e mobile.
- `assets/contacts/`: quatro botões prontos; o README só ativa destinos preenchidos em `profile.json`.
- `assets/footer*.svg`: encerramento visual.
- `data/public-snapshot.json`: datas, contagens agregadas e bytes públicos usados pelos componentes dinâmicos. Sem nomes de repositórios privados ou metadados de documentos.
- `scripts/profile_data.py`: coleta, paginação, validação, agregação semanal e sequências.
- `scripts/render.py`: sistema visual e geometria SVG.
- `scripts/update_profile.py`: coleta e geração conjunta das métricas e do equalizador, com staging e rollback.
- `scripts/build_design.py`: reconstrução das peças estáticas e do README.
- `.github/workflows/update-profile.yml`: atualização diária e execução manual.
- `tests/test_profile.py`: testes de comportamento e integridade dos dados.
- `tools/`: ferramentas locais de pesquisa, prévias e auditoria; não são dependências de renderização do perfil.

## Dados e escala

O período tem **365 dias UTC completos**, terminando ontem. Hoje é excluído para evitar tratar um dia incompleto como um dia encerrado. Datas inicial e final são inclusivas. A consulta de produção usa [`user.contributionsCollection` e `contributionCalendar`](https://docs.github.com/en/graphql/reference/users), com início às `00:00:00Z` e fim às `23:59:59Z`.

Cada barra agrega domingo a sábado e inclui **somente os dias dentro do período**. As duas bordas podem ter semanas parciais; não há extrapolação para sete dias nem preenchimento de datas ausentes. O agrupamento usa datas, sem assumir que o ano tem exatamente 52 semanas. Neste snapshot há 53 barras, com 2 dias na primeira semana e 6 na última.

Para contagem semanal `c`, pico semanal `p` e altura útil `H`:

```text
altura = H × c / p, quando p > 0
altura = 0, quando p = 0
```

São usados até 24 segmentos visuais, separados por pequenos intervalos. O último segmento pode ser parcial para manter a altura **exatamente proporcional**, em vez de arredondar contribuições para blocos inteiros. A energização progressiva altera somente opacidade; nunca a contagem, a altura calculada ou a ordem das semanas. Uma linha decorativa de varredura aparece uma vez, sem representar atividade adicional. Um valor zero gera apenas uma marca abaixo da linha de base, sem retângulos preenchidos. Gradientes roxos e um halo leve melhoram a leitura; o halo não integra a medida da altura. Os quatro níveis mais altos da escala usam dourado, assim como os três segmentos superiores das semanas com pelo menos 80% da atividade máxima.

O calendário mede contribuições reconhecidas pelo GitHub, não todos os commits Git. Pode incluir totais privados anonimizados se o titular já os disponibilizou publicamente. Nenhum detalhe privado é solicitado, armazenado ou mostrado. Com fontes e permissões distintas, o calendário público e o GraphQL podem apresentar totais diferentes; o campo `source` registra qual foi usada. Não se altera a visibilidade da conta.

### Escopo de cada métrica

| Métrica | Definição |
| --- | --- |
| Commits | `search/commits`, `author:vini-c-m`, `is:public`, `committer-date:início..fim`, excluindo o repositório de perfil. A busca considera commits indexados da branch padrão, conforme [GitHub Docs](https://docs.github.com/en/search-github/searching-on-github/searching-commits). Pode incluir merges e contribuições públicas em repositórios de outros titulares. Não é um total de toda a carreira. |
| Pull requests | Busca pública de PRs criados pelo autor no período; inclui abertos e fechados e exclui o repositório de perfil. |
| Repositórios | Repositórios públicos de propriedade da conta no momento da consulta, incluindo forks, exceto o de perfil. Listagem paginada até o fim. |
| Estrelas | Soma atual de estrelas em repositórios públicos próprios, excluindo forks e perfil. Não é a quantidade de estrelas obtidas apenas nos 365 dias. |
| Contribuições | Soma diária do calendário para os 365 dias. Não deve ser somada aos commits ou PRs: há sobreposição de conceitos. |
| Sequência atual | Dias consecutivos com contribuição terminando exatamente no último dia do período. Se ontem tem zero, a sequência é zero, mesmo que hoje tenha atividade. |
| Maior sequência | Maior sequência de dias positivos **dentro do recorte**. Não é apresentada como recorde vitalício. |
| Linguagens | Bytes informados por `/repos/{owner}/{repo}/languages`, somados entre repositórios públicos próprios, sem forks e sem o perfil. As quatro primeiras aparecem nominalmente; o restante é agrupado como Outras. Não representa habilidade, tempo, linhas ou experiência. |

Respostas de busca com `incomplete_results: true` são rejeitadas. Erros não viram métricas zero. O calendário precisa conter todos os 365 dias, sem duplicatas, em ordem e com contagens inteiras não negativas. O total GraphQL precisa coincidir com a soma dos dias. É possível haver atrasos de indexação no GitHub; não se corrigem números manualmente.

### Bootstrap local e produção

Não havia autenticação no `gh` local e o conector não ofereceu repositórios. Para gerar uma prévia real sem pedir credenciais, a primeira coleta usou REST público para métricas e o calendário HTML público hospedado no próprio GitHub para os dias. O HTML é interpretado pelos textos de contagem, nunca pelos níveis de cor.

```powershell
python scripts/update_profile.py --public-bootstrap
```

Esse modo está explicitamente registrado como `github-public-html-bootstrap` no snapshot. É um modo de preparação local e pode falhar se o GitHub mudar o HTML. **O workflow não usa esse fallback:** ele consulta a API GraphQL com o `GITHUB_TOKEN` e falha preservando os arquivos se houver erro. A execução autenticada desse caminho ainda precisa ser confirmada no ambiente GitHub após uma publicação autorizada.

## Execução e manutenção

A atualização dinâmica e os testes exigem somente **Python 3.12 e biblioteca padrão**. Não há `pip install` no workflow.

```powershell
# Regerar offline exatamente a partir dos dados incluídos
python scripts/update_profile.py --snapshot data/public-snapshot.json

# Atualizar pelas APIs; GH_TOKEN ou GITHUB_TOKEN fornecido pelo ambiente
python scripts/update_profile.py

# Testar
python -m unittest discover -s tests -v
```

Para reconstruir banner, ícones, cards estáticos e README, instale `fonttools` em um ambiente virtual e execute:

```powershell
python scripts/build_design.py
```

O arquivo `design/fonts/LibreBodoni-Italic[wght].ttf` e sua licença estão incluídos e permanecem intactos. O lettering refinado mantém essa base, com contornos engrossados, espaçamento ajustado, proporção mais alta, inclinação adicional de 7° no espaço da fonte e três traços discretos de velocidade. Alterações no nome são feitas em `build_design.py`; descrições e tecnologias dos cards ficam em `render.py`. Os arquivos SVG finais não precisam da fonte instalada. As demais linhas de texto usam fallbacks locais Arial/Helvetica e Consolas/Liberation Mono.

Para reproduzir as prévias locais, instale `requirements-design.txt`, execute `python -m playwright install chromium` e `python tools/preview.py`. Essa ferramenta consulta a API de Markdown do GitHub para verificar a sanitização e abre somente arquivos locais no Chromium headless. As imagens, o GIF e os resultados ficam em `preview/`, ignorado pelo Git. `python tools/audit.py` verifica assets, links e referências externas.

### Contatos

Preencha somente endereços autorizados em `profile.json`, por exemplo seu URL HTTPS completo ou `mailto:` com seu endereço real, e regenere o design. Campos `null` não entram no README. Não há e-mail ou LinkedIn público identificado nas fontes consultadas. Os três botões já estão desenhados, mas permanecem sem links no perfil até receber seus destinos.

### Workflow

Agendamento: `09:23 UTC` / `06:23 America/Fortaleza`, diariamente, mais `workflow_dispatch`. O GitHub pode atrasar cron e desativar agendamentos em repositórios públicos sem atividade por 60 dias; veja [eventos de workflow](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule). O arquivo não dispara por `push` e não cria ciclos de execução.

A permissão global é vazia. O único job recebe `contents: write`, necessária para armazenar os SVGs. A autenticação usa o token temporário do GitHub, sem PAT e sem escopos privados adicionais. As duas Actions estão fixadas por SHA. `persist-credentials` fica desativado. A autenticação de push é efêmera, sem gravar token no URL remoto.

Os commits usam exclusivamente `github-actions[bot]`, sem coautoria humana, e só incluem os arquivos gerados permitidos. O workflow não altera o README nem os projetos e não força push. O teste `git diff --cached --quiet` impede commits sem mudanças. A autoria do bot evita atribuir a atualização automática a Vinícius; o repositório de perfil também é excluído das buscas de commits, PRs e linguagens. Contribuições manuais feitas pelo usuário no perfil continuam sujeitas às regras nativas do calendário do GitHub.

O script só inicia a substituição depois de coletar e validar **todos** os dados e renderizar **todos** os SVGs. Em falhas de rede, nada é sobrescrito. Arquivos temporários são substituídos no mesmo diretório; se uma substituição falha, os já substituídos são restaurados. Uma interrupção abrupta do processo durante substituições locais não é uma transação de filesystem global; no workflow, uma falha impede o commit, preservando a última versão remota.

## Compatibilidade visual

O README usa imagens SVG externas via `<img>` e `<picture>`, aceitos na resposta da API de Markdown do GitHub durante a validação. As variantes mobile são selecionadas com `source media="(max-width: 600px)"`. Sem suporte a `picture`, permanece o SVG desktop como fallback. O servidor do GitHub pode transformar URLs e usar cache de imagens.

Não há JavaScript, React, `foreignObject`, fontes remotas, CSS externo, embeds ou serviços de badges em runtime. Há CSS embutido nos próprios SVGs para animações discretas e `prefers-reduced-motion`. Sem animação, todos os valores e formas continuam completos. A energização dos segmentos e a varredura rodam uma vez no equalizador; um pequeno ponto decorativo do banner pulsa suavemente. A preferência de movimento reduzido desativa esses efeitos. A metodologia permanece acessível no bloco nativo `<details>` do README, com texto ampliado e sem depender de scripts.

Links ficam no Markdown/HTML ao redor dos cards; não se depende de hyperlinks internos de SVG usados como imagem. Todos os elementos do README têm `alt`; os SVGs possuem `title` e `desc`. Leitores de tela podem priorizar o `alt` do `<img>` em vez dos metadados internos do SVG. O tamanho visual dos rótulos auxiliares do gráfico é pequeno em 320 px; os valores e o período permanecem nos metadados e no snapshot acessível no repositório.

As prévias são um **modelo local de apresentação do README**, produzido a partir do HTML retornado pela API de Markdown; não são uma captura do perfil publicado. Fontes, espaçamentos externos, cache e enquadramento podem variar na interface real. O calendário nativo do GitHub não é alterado.
