# Auditoria — segunda rodada Purple & Gold

**Veredito: refinamento concluído e pronto para avaliação local.** A composição aprovada foi mantida e refinada; não houve reconstrução da coleta, das métricas ou da automação. Nenhum commit, push ou publicação foi feito.

## Novas prévias

- Perfil completo: [desktop escuro](../preview/desktop-dark.png), [desktop claro](../preview/desktop-light.png), [mobile 390 px](../preview/mobile-dark.png), [mobile claro](../preview/mobile-light.png) e [mobile 320 px](../preview/mobile-small-dark.png).
- [Banner individual](../preview/banner.png), [equalizador individual](../preview/equalizer.png) e [equalizador animado](../preview/equalizer-animation.gif), gravado a partir do SVG real.
- HTML local: [tema escuro](../preview/profile-dark.html) e [tema claro](../preview/profile-light.html). São prévias locais, não capturas de um perfil publicado.

## Alterações e avaliação visual

| Pedido | Refinamento e veredito |
| --- | --- |
| Lettering Lakers | Mesma fonte aberta e mesmos paths de base, com espessura de contorno ampliada de 20 para 62 unidades da fonte, altura proporcional maior, espaçamento ajustado e inclinação adicional. O gradiente ficou mais uniforme para evitar aspecto de contorno brilhante excessivo. Três traços discretos de velocidade reforçam a direção esportiva. Nome mais encorpado e menos associado à estética de luxo; não é cópia do wordmark proprietário. |
| Ausência da bola | Preservada. Nenhuma imagem ou emblema de basquete foi acrescentado. |
| Stack | Ícones passaram de 28 para 52 unidades no desktop (+86%) e de 28 para 44 no mobile (+57%), nas coordenadas intrínsecas dos SVGs. Cor lilás mais clara, maior contraste das bordas e nomes legíveis. O fator de escala da viewport é igual para comparar os tamanhos. |
| Docker e PostgreSQL | Inclusão fundamentada em Dockerfile e dependência Maven `org.postgresql:postgresql` do HemoChain. Apenas os nomes e os ícones foram acrescentados; nenhum arquivo técnico, configuração, URL privada ou resultado do projeto foi publicado. Não se executou Docker nesta tarefa. Todas as 17 tecnologias originalmente consideradas agora têm evidência de utilização. |
| Projetos | Grid 2×2 desktop e uma coluna mobile via `<picture>` e dois SVGs compostos. Mantidos os cards individuais. Faixas, esquemas e detalhes de canto diferentes distinguem os projetos, usando somente roxo e dourado. Textos mais diretos, sem funcionalidades novas ou resultados inventados. |
| Links dos projetos | Links dos dois repositórios públicos continuam nativos no README, abaixo do grid. Os cards no SVG composto não são hotspots clicáveis. Essa escolha evita depender de links internos em uma imagem SVG. |
| Equalizador | Mesmas 53 semanas, zeros, contagens e escala linear. Segmentos com gradientes roxo vibrante/lilás, dourado mais luminoso nos níveis superiores e halo leve. O halo é acabamento e não integra a altura medida da barra. |
| Animação | Energização progressiva por segmento e uma varredura decorativa ascendente. A animação termina após a entrada; não oscila dados nem inventa atividade. Geometria conferida ao longo dos 34 quadros capturados. Preferência de movimento reduzido testada. |
| Frase duplicada | “Consistency builds greatness.” permanece uma única vez na composição apresentada, dentro do equalizador. Removida a segunda ocorrência em Markdown. Cada variante do SVG contém a mesma frase, mas somente uma é exibida por viewport. |
| Legibilidade | Texto secundário mais claro, legendas e rótulos ampliados, descrições dos projetos em corpo maior e linguagens em três colunas no mobile. Rótulos dos meses curtos na borda do período foram escalonados para evitar colisão. Rótulos auxiliares ainda são pequenos em 320 px; metadados e metodologia permanecem acessíveis. |
| Extensão vertical | Banners e cards mais compactos, grid e metodologia em `<details>` nativo. A metodologia não foi removida: pode ser expandida. A comparação abaixo usa a mesma viewport, o mesmo CSS de enquadramento e o mesmo snapshot da primeira rodada. |
| Dark premium | Mantidos fundo escuro independente do tema, roxo estrutural, dourado pontual e grid discreto. O ganho de luz fica concentrado nos ícones e nos segmentos, sem aumentar o neon do restante da página. |

## Altura total medida nas prévias

| Viewport | Primeira rodada | Segunda rodada | Redução |
| --- | ---: | ---: | ---: |
| Desktop · 1280 px | 3870 px | 3220 px | 16.8% |
| Mobile · 390 px | 4047 px | 3458 px | 14.6% |
| Mobile · 320 px | 3578 px | 3035 px | 15.2% |

Essas medidas representam o enquadramento local de validação com a metodologia recolhida. O GitHub publicado pode usar outros espaçamentos, fontes e larguras de conteúdo. Expandir a metodologia aumenta a altura, como esperado.

## Validação executada

- **21 testes originais passaram**, sem alterar o arquivo de testes. Cobrem dias, semanas parciais, limites de ano e ano bissexto, zeros, proporção exata, topo fracionário, sequências, paginação, erros de API e preservação em falhas.
- Snapshot, `profile_data.py`, `update_profile.py`, workflow e testes originais permaneceram **idênticos byte a byte**, comparados por SHA-256 com a entrega anterior.
- Reexecução do build estático e da geração offline determinística conferida para não gerar alterações adicionais.
- **6 prévias** (1280, 390 e 320 px, temas claro e escuro): sem overflow horizontal, imagens quebradas ou erros de página. Textos dos SVGs dentro dos viewBoxes na medição do Chromium.
- Geometria e contagens das barras idênticas nos **34 quadros** da captura da animação. `prefers-reduced-motion: reduce` resultou em zero animações ativas no equalizador.
- API real de Markdown do GitHub utilizada novamente: `picture`, `source`, `details`, `summary`, alternativas e links preservados. Metodologia permanece como texto HTML/Markdown nativo.
- Workflow sem mudanças, novamente validado com **actionlint v1.7.12** e `bash -n` para o script de commit. Não foi executado no GitHub.
- **45 SVGs**, 214,837 bytes no conjunto; maior SVG com 32,302 bytes. Nenhum script, `foreignObject`, imagem embutida, URL externa, ID duplicado ou referência SVG não resolvida.
- **19 referências locais** presentes; quatro destinos públicos do README responderam HTTP 200; nenhuma imagem sem texto alternativo. Busca por padrões usuais de tokens e chaves privadas sem correspondências.

## Preservação, escopo e limites

Os valores continuam sendo os da consulta original: **117 contribuições, 89 commits indexados, 3 PRs criados, 3 repositórios públicos e 0 estrelas**, com o mesmo período de 28/11/2025 a 27/11/2026 e as definições detalhadas em [Manutenção](MAINTENANCE.md). O snapshot não foi atualizado para forçar números novos durante uma rodada estética. Sequência atual: 1 dia; maior no recorte: 5 dias. Linguagens e proporções permanecem iguais.

O pacote original `purple-gold-profile-review.zip` permanece intacto; uma cópia de segurança também está em `review/round-1/`, ignorada pelo Git. A segunda rodada tem pacote próprio `purple-gold-profile-refined-review.zip`.

Alterações de implementação: `scripts/render.py` e `scripts/build_design.py`. Alterações auxiliares: `tools/preview.py`, `tools/audit.py` e `tools/bundle.py`, para capturar as animações, conferir referências SVG e gerar o novo pacote. README, assets e documentação foram regenerados ou atualizados. Dois ícones e duas composições do grid foram acrescentados. O inventário completo está em [Arquivos](FILES.md).

Continuam pendentes os endereços autorizados de LinkedIn, e-mail e eventual portfólio. O botão público do GitHub foi preservado. Imagens anexadas não foram recebidas. Nenhum teste de Safari, Firefox ou leitor de tela real foi feito. Renderização pelo proxy/cache do GitHub e execução autenticada GraphQL/Actions dependem de uma publicação futura autorizada. As fontes e limites metodológicos da primeira rodada continuam documentados; nenhum resultado é apresentado como total vitalício.

## Fontes técnicas

- [SVG como imagem — MDN](https://developer.mozilla.org/en-US/docs/Web/SVG/Guides/SVG_as_an_image): restrições de execução e recursos externos.
- [Pipeline de markup do GitHub](https://github.com/github/markup): o HTML ainda passa por sanitização e pós-processamento; por isso foi consultada a API de Markdown para a composição final.
- [Diagnóstico e evidências das tecnologias](DIAGNOSIS.md) e [pesquisa original](RESEARCH.md).
