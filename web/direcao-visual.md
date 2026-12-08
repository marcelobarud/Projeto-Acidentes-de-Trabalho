# Direção visual e experiência

## Inventário de referências

Consulta em 07/12/2026 por documentação, índices e amostras estáticas. As referências são opcionais. Os materiais de terceiros permanecem nas fontes de origem.

| Fonte e amostra | Aplicação possível | Uso e compatibilidade |
|---|---|---|
| Biblioteca local `D:\Codex\Referencias-Visuais` · UI Catalogue, commit instalado `37206dff4fe7dead2f636f74d2c4ec12f41b7272` | Índices para pesquisar composição, gráficos, filtros e transições. O README da instalação registra 5.627 designs, 192 apps e 66.846 registros de telas. A pasta `outras-fontes/` está reservada e vazia. Os vídeos ficaram fora do checkout. | GPL-3.0 é a licença do repositório do catálogo. As telas e imagens têm autoria e direitos próprios. Consulta manual às prévias, sem dependência ou custo de execução para o dashboard. [Catálogo](https://github.com/Danil0v3s/ui-catalogue) |
| UI Catalogue · Stripe, tela 320 (`App-Stripe-4.md`) | Amostra observada de métricas resumidas acima de gráficos de barras com contexto e legenda próximos. Explorar essa hierarquia ao comparar registros, partições e ausências. | Usar a hierarquia como referência. Marca, layout e arte da captura pertencem aos respectivos titulares. |
| UI Catalogue · Linear, telas 58–59 (`App-Linear.md`, prévia da tela 59 inspecionada) | Menu de filtros por atributo, opções secundárias e lista atrás da sobreposição. Aproveitar o princípio de filtros próximos dos dados e manter os valores escolhidos legíveis fora do menu. | Referência para interação. A Web pode executar o comportamento com controles semânticos e CSS próprio. |
| Transitions.dev · Panel reveal, Tooltip open/close, Tabs sliding e Number subtle change | Revelar filtros, abrir detalhes por foco/clique, indicar a alternância mapa/ranking e sinalizar mudança de valor. Preferir mudanças discretas e preservar a posição do conteúdo. | Receitas CSS e variantes React/TypeScript conforme o item. A documentação apresenta um núcleo gratuito e recursos Pro pagos. Os termos distinguem ferramentas e receitas, permitem uso em produtos nas condições aplicáveis e restringem redistribuição da biblioteca como kit concorrente. Verificar o item e a modalidade no momento de incorporar. [Catálogo](https://transitions.dev/library.html) · [Termos](https://transitions.dev/terms.html) · [Planos](https://transitions.dev/pro.html) |
| React Bits · Glide Select e Count Up | Destaque móvel entre opções como inspiração na seleção. Para cartões, mostrar o valor final assim que a consulta concluir e destacar a atualização com transição breve. | Variantes React JS/TS com CSS/Tailwind. Dependências variam por receita e precisam ser verificadas no código da versão escolhida. A licença atual é MIT + Commons Clause, com avisos obrigatórios e restrições sobre redistribuição dos componentes em si. Confirmar termos separados de itens Pro. [Glide Select](https://reactbits.dev/micro/glide-select) · [Count Up](https://reactbits.dev/text-animations/count-up) · [Licença](https://github.com/DavidHDev/react-bits/blob/main/LICENSE.md) |
| Knowvio, Finexy e Relatórios semanais · capturas anteriores do projeto | Knowvio inspira hierarquia entre navegação, filtros e indicadores. Finexy sugere navegação compacta e grupos de cartões. Relatórios semanais combina indicadores e uma matriz temporal como detalhe secundário. | Capturas de terceiros inspecionadas na pasta ignorada `docs/design/referencias/`. Direitos de redistribuição seguem pendentes. Construir composições próprias. [Inventário](../DESIGN.md) |
| Manequim histórico, propostas A/B/C e versão consolidada | O manequim serve como registro da exploração. A versão consolidada fornece hierarquia cromática, contorno de interação e comportamento analítico de referência. A Web pode combinar vistas quando houver espaço e alterná-las em telas estreitas. | A imagem histórica de terceiros fica como referência. O projeto usa a anatomia original aceita no Power BI como ponto de partida para avaliar os contornos. [Identidade](../docs/design/propostas-identidade-visual.md) · [Anatomia](../docs/relatorios/fases/fase-4-2-3.md) |

## Identidade cromática

| Papel | Referência efetiva do relatório |
|---|---|
| Fundo, superfícies, texto e estrutura | Canvas quente `#F4F1EB`, branco `#FFFFFF`, grafite `#25292B`, texto secundário `#566168` e borda `#DED8CF`. |
| Acento da interface e séries | Laranja industrial `#E95D28`, com hierarquia e estado ativo também indicados por rótulos, contornos ou ícones. |
| Anatomia | Escala quantitativa Deneb dinâmica com raiz quadrada, de `#DED8CF` a `#A84200`, contornos brancos e destaque `#202B31`. Usar a mesma escala para as duas vistas em cada recorte. |
| Mapa | Extremos ativos `#F5E4D7` e `#983800`, ausência de dados no visual `#DED8CF`, limites brancos. `#EFC2A3`, `#E99565` e `#E95D28` são referências intermediárias documentadas. |

A paleta parte do [inventário ativo](../docs/design/fase-4-2-4/inventario-ativo.md), com conferência pontual dos extremos nos visuais Deneb e Shape Map do PBIR ativo. Testar contraste em cada combinação de texto, fundo, foco e estado.

## Experiência proposta

- Organizar a navegação em torno de perguntas. Começar por uma visão geral que encaminhe para exploração anatômica, geografia do empregador e metodologia. Avaliar áreas independentes de tempo, perfil, atividade ou ocupação conforme o volume de conteúdo e as tarefas reais.
- Exibir período, total, filtros ativos e limpeza a partir da mesma área. Em largura reduzida, recolher os controles em painel com contagem de seleções e retorno de foco ao fechar. Usar tipografia legível em pt-BR e algarismos tabulares para comparações.
- Tornar a anatomia operável por ponteiro, toque e teclado. Vistas anterior e posterior compartilham a seleção, a escala e a identidade do grupo. Oferecer uma lista de regiões com os mesmos valores e ações. Separar a leitura de registros fora da figura e explicitar a base de cada participação.
- Alternar entre mapa cadastral e ranking com a seleção preservada. Fazer o vínculo por código IBGE e oferecer lista/tabela das UFs. Identificar as ausências fora da geografia desenhada. Conferir 27 vínculos, legibilidade das divisas e preservação da topologia da derivação.
- Preferir barras horizontais ordenadas para rankings e séries cronológicas para tendência. Avaliar pequenos múltiplos por tipo de acidente e matriz mês × grupo quando a densidade justificar. Usar eixos, unidades, legendas e notas de parcialidade. Tooltips por foco ou toque devem oferecer contagem, população de referência e recorte, com detalhes persistentes acessíveis.
- Em telas largas, aproximar visuais que se filtram mutuamente. Em telas estreitas, empilhar pela ordem de leitura, dimensionar gráficos pelo contêiner e garantir que títulos, resumos, ações e filtros continuem disponíveis a 200% de zoom.
- Priorizar transições rápidas de seleção e navegação, sem atrasar a atualização do dado. Aplicar `prefers-reduced-motion` a CSS, gráficos e componentes. Preservar foco, oferecer acionamento sem hover e indicar carregamento, vazio e erro de forma distinguível.
