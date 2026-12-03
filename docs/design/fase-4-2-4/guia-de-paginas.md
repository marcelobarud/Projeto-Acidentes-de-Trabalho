# Guia de construção de páginas — Fase 4.3

Este guia é preparação; não autoriza criar páginas nesta fase. Use o PBIP salvo e o inventário da Fase 4.2.4 como referência, não as propostas históricas experimentais.

1. Defina pergunta, população, período de ocorrência e limitações da fonte; use a denominação **Registros de CAT**.
2. Escolha medidas de negócio homologadas e filtros relevantes. Identifique denominadores, contexto e comportamento sem dados antes do visual.
3. Planeje a distribuição no canvas 1920 × 1200 usando as coordenadas observadas no inventário como referência flexível; reserve espaço para os dois estados do menu, e teste leitura em escala de monitor convencional.
4. Duplique e adapte o background base editável apenas quando for vantajoso. Não desenhe nele dados, textos dinâmicos, filtros, botões ou superfícies que já tenham preenchimento no visual. Exporte PNG no tamanho exato e verifique alinhamento após aplicar em uma cópia.
5. Replique os objetos e grupos do menu existente com seus controles, ordem de sobreposição e bookmarks de expandir/recolher. Os bookmarks atuais têm `suppressData: true`: confirme em cada cópia que alternam visibilidade sem alterar o contexto da página. Não crie páginas vazias nem ative destinos inexistentes. A navegação real e a sincronização entre páginas pertencem à Fase 4.3.
6. Reutilize os quatro cartões HTML e suas medidas de apresentação, apontando-as às medidas de negócio em vez de duplicar regras. Preserve estado sem dados, formatos pt-BR, cores e dimensões; valide restrições do HTML Content Secure. Veja [componentes HTML](../componentes-html.md).
7. Selecione visuais nativos, Deneb ou HTML segundo a necessidade. Ajuste títulos, eixos, legendas, ranking, ordenação e tooltips conforme o inventário; o tema separado não controla todo o CSS, SVG ou Vega.
8. Configure interações e ordem de tabulação; não infira lateralidade na silhueta. Teste seleção e limpeza, filtros cruzados e ausência de dados, documentando limitações.
9. Reconcilie medidas e denominadores com agregações independentes no mesmo contexto; teste filtros externos e combinações, sem somar vistas anatômicas equivalentes.
10. Disponibilize ao usuário roteiro de homologação visual e interativa; registre sua aprovação e cenários efetivamente reportados, sem confundi-los com verificações estruturais do Codex.
11. Documente decisões e resultados, execute testes e revisão independente, e siga a política de commit e exportação do projeto.

## Recursos e limites

- Menu: [relatório 4.2.1](../../relatorios/fases/fase-4-2-1.md), bookmarks da página e evidências históricas. O filtro é preservado na alternância do menu, mas propagação entre páginas não foi implementada.
- Iconografia: [prancha e licença](../consolidacao/iconografia.md); ícones são imagens e não substituem ações, texto acessível ou foco. A prancha histórica não é a associação ativa; o PBIP atual registra arquivos `cat-*.svg` próprios em StaticResources. Ao reutilizar, confirme registro e referência de cada recurso.
- Anatomia: [relatório 4.2.3](../../relatorios/fases/fase-4-2-3.md) e [referência independente](../../dados/referencia-tooltips-fase-4-2-3.md). Não use imagens 3D experimentais como geometria ativa.
- Tema: aplicar apenas em cópia controlada; comparar visuais aprovados antes de substituir o tema do relatório principal.
- Contraste, navegação por teclado, acessibilidade formal e desempenho são verificações próprias, não garantidas automaticamente pelos tokens ou por um teste visual.
