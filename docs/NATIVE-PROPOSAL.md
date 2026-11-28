# Proposta — perfil integrado ao GitHub

Status: **rascunho local, não publicado**. A versão remota permanece no commit `9e5bca6b341386365bd7957801fe733414ada2c0`. O backup integral está em `GitHub-Profile-Purple-Gold/review/approach-revision-backup/published.zip`, fora desta cópia de trabalho.

O objetivo desta revisão é reduzir painéis desenhados e dar prioridade ao conteúdo e à navegação do próprio GitHub. Não existe site, aplicação React, formulário externo ou camada de JavaScript no perfil.

## Referências reais e seus códigos

| Perfil publicado | Código examinado | Técnica observada e decisão |
| --- | --- | --- |
| [Anthony Fu](https://github.com/antfu) | [README](https://github.com/antfu/antfu/blob/main/README.md) | Navegação curta com links reais em `p`/`samp`, seguida pelos pins nativos. Referência principal de integração com a plataforma, sem duplicar o portfólio em cards. |
| [Cassidy Williams](https://github.com/cassidoo) | [README](https://github.com/cassidoo/cassidoo/blob/master/README.md) | Apresentação e projetos em texto selecionável com links, mantendo os repositórios fixados fora do README. Referência de conteúdo legível. Não se copiou a redação. |
| [Anurag Hazra](https://github.com/anuraghazra) | [README](https://github.com/anuraghazra/anuraghazra/blob/master/README.md) | Biografia em Markdown, ícones separados e duas estatísticas. A tabela usada para posicionar cards foi substituída por imagens inline, permitindo quebra de linha sem travar duas colunas no mobile. Os cards de projeto em imagem não foram adotados. |
| [DenverCoder1](https://github.com/DenverCoder1) | [README](https://github.com/DenverCoder1/DenverCoder1/blob/main/README.md) | `details`/`summary`, ícones envolvidos por links e atividade gerada entre marcadores. Foram aproveitados os mecanismos, sem repetir a quantidade de imagens, badges ou endpoints externos. |
| [Sindre Sorhus](https://github.com/sindresorhus) | [readme.md](https://github.com/sindresorhus/sindresorhus/blob/main/readme.md) | O código contém várias animações e imagens retro. Foi examinado como contraste, não tratado como exemplo de perfil textual só porque um extrator omite suas imagens. |

As três galerias pedidas anteriormente foram revisitadas como catálogos de técnicas, não como fonte de templates a copiar. As três imagens originais **não estão disponíveis na conversa**; não foi possível reavaliá-las. Reenviá-las permite comparar a proposta com as referências específicas.

## Interações possíveis e limites

A [documentação de markup](https://github.com/github/markup) explica a sanitização e o pós-processamento de HTML no GitHub. Antes da implementação, uma consulta real à API `POST /markdown` verificou a preservação de links, `details`, `summary`, tabelas, `picture`, `source`, dimensões de imagem e textos alternativos. O mesmo teste confirmou a remoção do estilo e da classe enviados pelo autor, dos handlers de evento e dos elementos executáveis de script, iframe, formulário e botão. Alguns elementos são escapados como texto, em vez de simplesmente desaparecerem. Os estilos que o próprio GitHub acrescenta a imagens não representam permissão para CSS customizado do README.

| Recurso | Experiência real |
| --- | --- |
| Texto, listas e links | Nativos, selecionáveis, pesquisáveis e navegáveis. |
| Ícone dentro de um link | Clicável; abre documentação oficial. `title` pode oferecer tooltip nativo no desktop; o nome também permanece como texto visível, sem depender de hover. |
| `details`/`summary` | Expansor real por mouse/teclado, sem scripts. Não é sistema de abas nem filtro. [Documentação](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/organizing-information-with-collapsed-sections). |
| Dois cards inline | Lado a lado se a largura útil comportar ambos; quebra para uma coluna se não comportar. Nenhum CSS customizado para forçar grid. |
| Imagens por tema | `picture` e `prefers-color-scheme`, com fallback. [Guia oficial](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/quickstart-for-writing-on-github). |
| Pins | Área nativa abaixo do README, configurada separadamente. Pode conter até seis itens; não pode ser inserida ou reposicionada por Markdown. [Documentação](https://docs.github.com/en/account-and-profile/how-tos/profile-customization/pinning-items-to-your-profile). |
| SVG animado | Animação visual, sem atualização de dados no navegador. Não é um gráfico interativo. |
| CSS, fontes e JavaScript arbitrários | Não podem controlar o perfil. Por isso a fonte exata do nome é preservada como SVG e o restante usa a tipografia do GitHub. |
| Gráfico com filtros, zoom, tabs ou tooltips por barra | Não oferecido no equalizador usado como imagem. Não se desenharam controles fictícios. |
| Checklist no README | Não é um formulário de visitante: no teste os checkboxes foram desabilitados. |
| Dados ao vivo | Não existem por JavaScript no README. A atualização continua diária via Actions e depende do cache do GitHub. |

As [restrições de SVG usado como imagem](https://developer.mozilla.org/en-US/docs/Web/SVG/Guides/SVG_as_an_image) também impedem tratar seu conteúdo como uma aplicação embutida.

## Composição implementada no rascunho

1. **Assinatura centralizada:** somente o nome em SVG transparente. Os atributos dos dois paths aprovados são preservados integralmente. A variante clara mantém o mesmo contorno roxo de contraste que já existia no rascunho, sem redesenhar as letras. Não há bola de basquete nem a frase “PURPLE & GOLD” no cabeçalho.
2. **Apresentação centralizada:** subtítulo, Recife/BR, curso e objetivo em texto nativo. Um único pequeno SVG de separador em degradê é reutilizado duas vezes, sem criar painéis de seção.
3. **Estatísticas logo abaixo:** dois cards de 340×142, transparentes, com bordas roxas finas, pequenos ícones de métricas e títulos dourados no escuro/roxos no claro. Métricas públicas e linguagens por bytes permanecem nos mesmos escopos. As métricas também ficam em texto real no expansor de dados. Cards inline quebram naturalmente para uma coluna.
4. **Stack centralizada:** oito logotipos principais com contêineres individuais de 56×56, exibidos a 48 px, cada um com link real. Os nomes ficam em texto selecionável. Um expansor contém as outras nove tecnologias, a classificação por camada e a descrição autorizada de Aureon Finance, sem URL privado. Quinze logotipos usam geometria do Devicon com versão e licença preservadas; SQL e REST usam símbolos descritivos, pois não são marcas de produto com um logotipo oficial.
5. **Contatos:** badges compactos após a stack, gerados exclusivamente a partir dos destinos autorizados em `profile.json`. Atualmente somente GitHub; LinkedIn, e-mail e portfólio continuam nulos e não são exibidos. O segundo separador vem depois dos contatos.
6. **Equalizador centralizado:** imagem transparente de 900×150 no desktop e 384×160 no mobile; período, total e frase de encerramento centralizados em texto real. Mantém semanas reais, escala linear e zeros sem preenchimento. Roxos mais vibrantes, ouro luminoso no topo e animação suave somente de opacidade. O halo decorativo só existe sobre segmentos dourados reais.
7. **Projetos:** nenhum grid ou card de projeto no README. Recomenda-se fixar Calculadora Full Stack, Automatizador de Diárias e o HemoChain público na área nativa do GitHub. Uma consulta somente de leitura confirmou os três como elegíveis e que ainda não há pins configurados. A configuração de pins não foi alterada nesta rodada.

Os quatro elementos gráficos principais são assinatura, dois cards e equalizador. Os 17 ícones, o separador reutilizável e o badge de contato são arquivos pequenos e independentes, não imagens representando seções. Introdução, nomes, período, contagens acessíveis, metodologia e frase final permanecem texto. Textos e links adotam as cores do tema GitHub; o alinhamento usa `align="center"` suportado pelo sanitizador, sem CSS customizado no README.

## Dados e escala

Os scripts de coleta, a fonte GraphQL e o snapshot real foram preservados. Nesta proposta os dados continuam sendo da coleta de 28/11/2026: 365 dias completos de 28/11/2025 a 27/11/2026, 117 contribuições, 53 semanas, pico semanal 29, 89 commits indexados e 3 PRs criados. Repositórios próprios públicos sem o perfil: 3; estrelas sem forks/perfil: 0. A sequência atual termina no último dia do recorte e a maior é limitada ao mesmo recorte.

Commits são resultados da busca pública por autor e data de committer, não um total vitalício. Linguagens representam bytes públicos de repositórios próprios, excluindo forks e perfil, não proficiência. O calendário pode incluir totais privados anonimizados se o titular já os tornou públicos.

Semanas são domingo–sábado, recortadas nas bordas do período. A altura é `96 × contribuições da semana / pico`, em coordenadas SVG. São usados até 20 segmentos, com topo fracionário para manter proporcionalidade. Valores zero não recebem retângulos. A animação altera somente opacidade e respeita movimento reduzido. Não há tooltip prometido dentro da imagem.

`scripts/update_profile.py` continua coletando e validando tudo antes da publicação atômica dos arquivos. A alteração local passa a gerar os cards/equalizadores de `assets/native/` e a atualizar somente o bloco delimitado por `NATIVE-DATA` no README. Marcadores ausentes ou duplicados causam falha. O workflow local foi adaptado para armazenar esses arquivos e o bloco de texto; preserva permissões, cron, autoria do bot e a verificação contra commits vazios. Não foi executado no GitHub nesta revisão.

## Validação e estado da proposta

- 27 testes passam: 21 originais e seis da versão nativa para paths aprovados, geometria real do equalizador, ausência de preenchimento fictício, fundo transparente, isolamento do bloco de texto gerado, integridade dos logotipos e preservação de suas formas.
- O workflow local passa no `actionlint`.
- A API real de Markdown do GitHub processou o rascunho. As prévias usam as folhas de estilo públicas reais do GitHub, sem desenhar uma interface falsa de pins.
- Seis combinações de 1280, 390 e 320 px com temas claro/escuro: sem overflow horizontal ou texto SVG fora do viewBox. Os cards ficam lado a lado na maior largura e quebram para uma coluna nas menores. O expansor principal foi aberto e conferido.
- Comparação no mesmo ambiente de teste e com a mesma largura útil: de 2572 para 987 px no desktop (−61,6%); de 3313 para 1237 px no mobile de 390 px (−62,7%). São alturas locais do conteúdo do README fechado, não medições da página real publicada nem da altura dos pins. O refinamento acrescenta bordas, ícones maiores e centralização; mantém a redução substancial em relação à implementação publicada original.
- Quatro simulações completas, em desktop de 1440 px e mobile de 390 px, claro/escuro: HTML público real do perfil com apenas o README substituído, sem scripts do GitHub. Foto, barra lateral, navegação e cards nativos de repositórios são reais. Não foram inventados pins. Todos os SVGs carregaram e os expansores abriram sem overflow horizontal. A área assíncrona de atividade nativa permanece como carregamento nesta simulação offline; não é um defeito do README nem uma validação da página nova publicada.
- A animação foi amostrada em 48 quadros por ciclo de 3,6 s. As opacidades variam, os atributos e a geometria das 53 semanas permanecem idênticos; com movimento reduzido a animação é desativada. O GIF serve apenas à revisão; o README usa o SVG original.
- Os 18 links externos de tecnologias/contato retornaram HTTP 200. Nenhum recurso local referenciado está ausente. A varredura de padrões conhecidos de credenciais nos arquivos alterados não encontrou ocorrências; não é uma alegação de auditoria universal de segredos.
- Hashes confirmaram a preservação integral de `assets/banner.svg`, snapshot real, workflow, coleta, atualizador e 21 testes originais em relação ao início deste refinamento. A geração offline terminou com zero arquivos alterados. O remoto e o HEAD local permanecem em `9e5bca6b341386365bd7957801fe733414ada2c0`.
- A versão nova ainda não foi publicada nem verificada visualmente em um perfil real. Essa limitação é explícita; o funcionamento final dos temas e do cache será conferido após autorização de publicação.

As prévias estão em `review/native-preview/`. Todos os arquivos originais não utilizados pelo novo README permanecem nesta cópia como referência; nenhuma exclusão foi feita no repositório publicado. A pasta original, seu README, seus pins e seu workflow não foram alterados. Nenhum commit ou push foi realizado nesta rodada.

## Manutenção do refinamento

- `python scripts/build_native.py`: reconstrói README e recursos locais a partir do snapshot real e dos logotipos já armazenados, sem rede.
- `python scripts/update_profile.py --snapshot data/public-snapshot.json`: valida a geração diária offline e preserva a composição fora dos marcadores. Sem alterações, não reescreve arquivos.
- `python tools/preview_native.py` e depois `python tools/preview_full_profile.py`: usam a API de Markdown e o HTML/CSS público do GitHub para reproduzir as prévias. Exigem Playwright e Pillow apenas no ambiente local de QA.
- `tools/vendor_logos.py`: importação pontual dos SVGs Devicon fixados em commit; não é executado no workflow. Origem e hashes estão em `design/vendors/devicon/sources.json`, licença em `design/vendors/devicon/LICENSE` e atribuição em `THIRD_PARTY_NOTICES.md`.
- `profile.json`: somente contatos autorizados. Campos nulos não criam badges. Nenhum placeholder de e-mail ou LinkedIn é publicado.
- O backup anterior a este refinamento está em `review/final-refinement/native-before.zip`. Os hashes dos arquivos que deveriam permanecer intactos estão em `review/final-refinement/preserved-hashes.json`.
- Nesta rodada, o workflow e a coleta não foram modificados, nem executados remotamente. As alterações existentes no workflow do rascunho pertencem à rodada anterior e continuam locais.
