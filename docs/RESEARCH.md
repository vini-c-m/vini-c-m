# Pesquisa e direção artística

Esta é a pesquisa de base da primeira rodada. O refinamento posterior preservou a fonte e a paleta, reforçou o desenho dos contornos e acrescentou energização por segmento, uma varredura decorativa no equalizador e o grid responsivo de projetos. Os resultados atuais estão em [Auditoria da segunda rodada](AUDIT.md). Docker e PostgreSQL foram posteriormente comprovados por inspeção técnica local, descrita no diagnóstico, sem publicação dos artefatos de origem.

Repositórios, READMEs e metadados de licença consultados em **28/11/2026**. “Disponível” significa que a página e/ou a API respondeu na consulta; não é uma garantia de uptime nem um teste completo de cada serviço de geração.

## Referências solicitadas

| Referência | Disponibilidade / licença observada | Análise aplicada à composição |
| --- | --- | --- |
| [awesome-github-profile-readme](https://github.com/abhisheknaiidu/awesome-github-profile-readme) | Disponível; CC0-1.0 nos metadados do repositório | Catálogo de padrões de apresentação, separação entre conteúdo e widgets. Exemplos individuais podem ter licenças próprias. Nenhum template foi incorporado. |
| [awesome-github-profile](https://github.com/beydemirfurkan/awesome-github-profile) | Disponível; MIT | Demonstra SVG local e animação sem scripts; embasou a escolha do formato. Foram evitados filtros pesados e combinações excessivas de efeitos. |
| [199 best templates](https://github.com/Ashfaq-Riyaldeen/199-best-github-profile-readme-templates) | Disponível; licença não identificada nos metadados da API | Organização por estilos e discussão de falhas/cache em cards de terceiros. Não foi usado material de template. |
| [capsule-render](https://github.com/kyechan99/capsule-render) | Disponível; MIT | Demonstra banners SVG parametrizados; a proposta usa geometria própria, arquivos locais e lettering em paths. O endpoint de geração não é dependência do perfil. |
| [readme-typing-svg](https://github.com/DenverCoder1/readme-typing-svg) / [demo](https://readme-typing-svg.demolab.com/) | Repositório e demo disponíveis; MIT | Efeito de digitação pode funcionar como imagem SVG. Optou-se por texto estável para facilitar leitura do nome e do subtítulo. Não se adicionou digitação decorativa. |
| [skill-icons](https://github.com/tandpfun/skill-icons) / [skillicons.dev](https://skillicons.dev/) | Repositório e página disponíveis; MIT no repositório | Ícones de tecnologias ajudam a varredura, mas cores por fornecedor fragmentariam a paleta. Foram desenhados símbolos próprios com traço consistente. O conteúdo interativo do site não foi testado. |
| [Shields.io](https://shields.io/) / [código](https://github.com/badges/shields) | Página e documentação disponíveis; Apache-2.0 no código | Badges são compatíveis como imagens; não foram usados por ocuparem espaço com linguagem visual diferente da proposta. |
| [Simple Icons](https://simpleicons.org/) / [código](https://github.com/simple-icons/simple-icons) | Página acessível; código/documentação disponíveis; CC0-1.0 | Referência para ícones monocromáticos. A licença do conjunto não elimina condições específicas de marcas. Não se incorporou o conjunto. |
| [github-readme-stats](https://github.com/anuraghazra/github-readme-stats) | Disponível; MIT | O README documenta limites e indisponibilidade do endpoint público, recomenda geração via Actions e alerta para limites de repositórios em certas opções. A solução própria pagina a listagem pública e rejeita buscas incompletas. |
| [lowlighter/metrics](https://github.com/lowlighter/metrics) | Disponível; MIT | Amplo sistema de plugins e geração por Action; é mais complexo que o necessário para este perfil. Foram retidos os princípios de geração periódica e SVG local. |
| [github-readme-activity-graph](https://github.com/Ashutosh00710/github-readme-activity-graph) | Disponível; MIT | A documentação descreve gráfico de atividade de 31 dias. Esse escopo não serve ao equalizador de 365 dias e não foi tratado como anual. |
| [github-profile-3d-contrib](https://github.com/yoshi389111/github-profile-3d-contrib) | Disponível; MIT | Demonstra consulta GraphQL com GITHUB_TOKEN e geração diária no repositório. Não se copiou o calendário 3D nem sua geometria. |

As compatibilidades acima foram analisadas pela documentação e pelo formato de imagem utilizado. A implementação final não requer nenhum desses serviços para servir seus componentes. Não se testaram todas as opções, plugins ou geradores externos desses projetos.

## Lettering

As referências de identificação tipográfica divergem sobre o nome exato do desenho proprietário dos Lakers. [Delta Fonts](https://deltafonts.com/los-angeles-lakers-font/) aponta semelhança com Bauer Bodoni Black Italic; [Font Meme](https://fontmeme.com/lakers-font/) relaciona o lettering a Bodoni Italic. São referências visuais secundárias, não comprovação da fonte oficial ou de uma licença de uso.

A escolha técnica verificável foi [Libre Bodoni](https://github.com/google/fonts/tree/main/ofl/librebodoni), com [licença SIL OFL](https://github.com/googlefonts/Libre-Bodoni/blob/master/OFL.txt). O nome usa a versão itálica em peso 700, com espaçamento mais fechado, engrossamento visual dos contornos, gradiente dourado e sombra baixa. Letras são convertidas em paths, incluindo o acento de VINÍCIUS, para manter a forma sem fontes instaladas. A semelhança está nas serifas Didone, inclinação, contraste dos traços e presença do dourado; não é uma reprodução literal do wordmark da equipe.

## Sistema visual

Base: `#0D1117` e `#0D0618`; estrutura e luz: `#552583`, `#7540A4`, `#A16AD2`; destaques: `#FDB927`; texto: `#F5F5F5`. Tons auxiliares derivados da mesma família são usados em bordas e texto secundário. A distribuição foi orientada pela predominância escura pedida, com roxo em superfícies e linhas e dourado em nome, números, pontos selecionados e pico semanal. Não foi alegado um percentual de pixels exato.

O banner define o vocabulário: planos inclinados, linhas finas, grade de baixa opacidade e luminosidade ampla. Os cards repetem a borda de 1 px, o fundo independente do tema e a tipografia auxiliar monoespaçada. Os projetos recebem esquemas próprios: pipeline documental, calculadora, camadas patrimoniais e uma cadeia abstrata para saúde. Nenhum elemento usa bola de basquete.

Animações: revelação escalonada por opacidade, uma única vez no equalizador, mais um ponto discreto com pulso lento no banner. A legibilidade é mantida desde o primeiro quadro. `prefers-reduced-motion` desativa o movimento. A versão sem execução de CSS continua com opacidade padrão completa. A [documentação de SVG como imagem](https://developer.mozilla.org/en-US/docs/Web/SVG/Guides/SVG_as_an_image) orientou a ausência de scripts e recursos externos.

Cada composição densa possui uma versão mobile própria, evitando reduzir um dashboard de duas colunas a texto ilegível. O `<picture>` seleciona a variante; todos os fundos continuam escuros mesmo quando o GitHub está no tema claro. Os títulos das seções e a apresentação permanecem texto nativo do README, acompanhando o tema do GitHub.
