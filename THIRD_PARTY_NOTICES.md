# Fontes e recursos de terceiros

O lettering principal é derivado de **Libre Bodoni Italic, peso 700**, sob **SIL Open Font License 1.1**. A fonte e o texto integral da licença estão em `design/fonts/`. Na segunda rodada, os outlines receberam contornos mais encorpados, espaçamento mais compacto, proporções mais altas, inclinação adicional e traços de velocidade. O arquivo de fonte não foi renomeado nem modificado e não é carregado pelo navegador do perfil.

Origem: [google/fonts — ofl/librebodoni](https://github.com/google/fonts/tree/main/ofl/librebodoni). O projeto original [googlefonts/Libre-Bodoni](https://github.com/googlefonts/Libre-Bodoni) está arquivado; isso não revoga sua licença. A licença acompanha a distribuição local.

Os ícones da versão nativa refinada usam geometria reconhecível do **Devicon**, sob licença **MIT**, no commit `32fe1d3b3f36ad11f90ab94f7db59738139c2bf6`. Os 15 SVGs de origem, a licença integral e um manifesto com URLs e hashes estão em `design/vendors/devicon/`. Os contêineres Purple & Gold e a recoloração foram feitos localmente; as formas dos logotipos foram preservadas. SQL e REST são conceitos e usam símbolos descritivos próprios, sem atribuir a eles um logotipo oficial inexistente. Os antigos ícones autorais permanecem apenas nos componentes arquivados.

Referências consultadas: [Devicon](https://github.com/devicons/devicon), [Skill Icons](https://github.com/tandpfun/skill-icons) e [Simple Icons](https://github.com/simple-icons/simple-icons). Não há dependência dos seus serviços para renderizar ou atualizar o perfil. Marcas e logotipos pertencem aos respectivos titulares; a licença do conjunto não implica endosso nem revoga políticas de marca.

A composição usa cores e referências tipográficas conceituais aos Lakers, sem incorporar seu logotipo ou emblemas. A pesquisa de semelhança não é uma alegação de usar a fonte proprietária oficial da equipe.

Python e biblioteca padrão bastam para a atualização diária. `fonttools`, `Pillow` e `Playwright` são ferramentas auxiliares locais de construção e QA, com suas licenças próprias; não são incorporados como código às imagens ou exigidos para visualizá-las.
