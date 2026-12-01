# Conceito de fundo comum — Fase 4.1.1

**Estado: proposta experimental para aprovação humana.** [Fonte editável SVG](fundo-comum.svg) · [Exportação PNG 1920 × 1200](fundo-comum.png). O fundo não foi aplicado a outras páginas e não fixa a distribuição de cartões ou gráficos.

## Estrutura

O canvas mede 1920 × 1200 px. O fundo geral `#F4F1EB` ocupa toda a página; a faixa de navegação `#25292B` ocupa x=0 a 92 px, altura 1200 px. A área analítica começa em x=120 px, com margem direita de 28 px. Uma linha horizontal de 1 px na cor `#DED8CF` percorre x=120 a 1892, em y=150, demarcando de forma opcional o cabeçalho. A composição e a altura real do cabeçalho devem ser verificadas na página antes da aplicação: a linha é um elemento de proposta, não uma regra fixa para todas as páginas.

O grid é orientativo: margem analítica de 28 px após o rail; unidade de espaçamento de 8 px e intervalos preferenciais de 16, 24 e 32 px. As superfícies `#FFFFFF`, bordas `#DED8CF`, texto `#202B31` e acento `#E95D28` são tokens experimentais da identidade; laranja vivo não deve ser usado como texto pequeno sem contraste suficiente. A disposição de filtros, visuais, títulos e métricas permanece responsabilidade de cada página e não está desenhada no fundo.

## Adaptação

1. Duplique o SVG para o novo contexto e mantenha o original como fonte de referência.
2. Ajuste a altura e posição da linha de cabeçalho ou remova-a conforme a página; não incorpore nela títulos dinâmicos.
3. Exporte PNG sem redimensionamento para 1920 × 1200 e, no Power BI, aplique-o com transparência e ajuste apropriados ao canvas. Valide a renderização e a legibilidade no Desktop.
4. Crie cartões, filtros, gráficos, seleção e botões como elementos separados; defina suas posições e interações por página. Não inclua valores, itens de navegação, estados ativos ou áreas clicáveis no arquivo de fundo.

As cores e coordenadas derivam da composição consolidada em preparação; a aplicação efetiva deste conceito, contraste e compatibilidade de exportação dependem de validação no Desktop. Não é uma identidade ou fundo global aprovado.
