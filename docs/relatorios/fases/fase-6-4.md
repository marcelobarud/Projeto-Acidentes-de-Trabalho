# Fase 6.4 — Destilação de conhecimento técnico e visual

**Data** 08/12/2026

**Estado** acervo produzido e verificado.

**Base homologada** `3e2c34c1349e1ca6631ff11bf1e1b10ea0cdf881`.

**Acervo externo** O acervo de referências visuais do CAT 2026 é mantido separadamente do repositório. Ele documenta como a exploração de referências, as propostas A, B e C e o mockup aprovado orientaram o design do painel Web. O README central do acervo orienta a consulta aos guias, aos exemplos e às capturas. As referências que já integravam a biblioteca local foram preservadas.

## Inventário

Os caminhos da coluna de origem são relativos ao repositório e podem ser consultados com `git show 3e2c34c:caminho`.

| Pasta do acervo | Conhecimento extraído | Origem homologada |
|---|---|---|
| `design-system/` | Paleta, Inter variável, hierarquia, espaçamentos, raios, iluminação, gradientes, sombras, foco, contraste e movimento reduzido. | `web/premium/style.css`, `web/premium/methodology.css`, `DESIGN.md`, Fase 6.3 |
| `layouts/` | Grade de 12 colunas, cabeçalho visualmente flutuante, trilho aderente, composição modular e pontos de reorganização. | `web/premium/style.css`, `web/premium/main.tsx`, `web/premium/methodology.tsx` |
| `componentes/` | KPI em destaque, cartão analítico, segmentado, filtro com pesquisa por chave e descrição, seleção múltipla, chips e detalhes. Amostra HTML/CSS/JS isolada. | `web/premium/ui.tsx`, `web/premium/main.tsx`, `web/premium/style.css` |
| `graficos/` | Barras horizontais, colunas com gradiente, rosca de CSS, série temporal, treemap carregado sob demanda e perfil demográfico. Exemplos de opções ECharts. | `web/premium/charts.tsx`, `web/premium/treemap.ts`, `web/premium/style.css`, `web/vite.config.js` |
| `svg/` | Intensidade em raiz quadrada, gradientes para volume, coroplético, chaves compartilhadas, foco e ranking coordenado. Amostra de formas fictícias. | `web/premium/charts.tsx`, `web/src/contornos.json`, `web/src/limites-uf.json`, relatório 6.1 e proveniência cartográfica da Fase 4.3.2.1 |
| `interacoes/` | Filtros por origem, atualização atômica dos agregados, descarte de resposta obsoleta, foco, estados e tratamento de denominadores. | `web/premium/main.tsx`, `web/premium/api.ts`, `web/backend/premium.py`, `web/tests/browser.mjs` |
| `arquitetura/` | React/Vite, FastAPI local, DuckDB, validação de catálogo e consulta única. Demonstração com cinco eventos fictícios em memória. | `web/premium/api.ts`, `web/backend/main.py`, `web/backend/analytics.py`, `web/backend/premium.py`, `web/backend/snapshot.py` |
| `capturas/` | Quatro páginas completas em desktop e uma visão geral em celular. Créditos, licenças, instruções de obtenção e limites de uso. | `web/.local/fase-6-3/` e `web/tests/quality.mjs`, Fase 6.3 |
| `metodologia/` | Pesquisa, alternativas A/B/C, combinação de B e C, referência Finexy, mockup, briefing completo encaminhado pelo usuário, implementação e homologação. | `web/direcao-visual.md`, relatórios 6.0, 6.2.1, 6.2.2, 6.2.3 e 6.3 |

## Reutilização

Abra `componentes/amostra.html` e `svg/placas.html` diretamente no navegador. As amostras têm dados fictícios, tipografia de sistema e formas próprias. Os guias registram os valores exatos em uso na versão homologada, inclusive o gradiente com escurecimento atrás do texto, o foco do atalho de salto e a preferência por movimento reduzido. As receitas `graficos/opcoes.mjs` e `interacoes/consulta.mjs` podem ser integradas em um projeto que já tenha o ambiente apropriado. A consulta demonstrativa `arquitetura/api_demo.py` usa as dependências Python já disponíveis no ambiente Web do CAT.

Para adaptar, defina chaves, catálogos, papéis de calendário, denominadores e o tratamento de ausências do novo projeto. Separe a unidade e as regras do CAT da lógica genérica de estado e apresentação. Confirme contraste, truncamento, largura disponível e custos de consulta e renderização com os dados de destino. As medições da Fase 6.3 continuam vinculadas ao CAT, às amostras e ao equipamento da homologação.

## Material e direitos

O acervo tem 22 arquivos e um manifesto `SHA256SUMS.txt`, incluindo cinco capturas produzidas na Fase 6.3, copiadas byte a byte. As imagens são evidências locais da versão do projeto. A fonte Inter e as geometrias do CAT foram documentadas por referência, com origem e orientação de obtenção. A camada de UF preserva a atribuição ao IBGE 2025. Imagens de Finexy, do catálogo e do mockup, binários de fonte, arquivos de geometria originais, código instalado de dependências, ambientes, builds e dados do snapshot ficaram fora do acervo. A publicação de recursos que apareçam nas capturas deve considerar seus direitos de origem.

## Verificação e limites

- Links relativos e arquivos referenciados foram conferidos. Os PNGs foram verificados por CRC e igualdade com os originais. O manifesto SHA-256 identifica todos os 22 arquivos.
- No Edge, a amostra HTML foi aberta como arquivo local em 390 e 1440 px. Foram verificados o link de salto, a busca por código e descrição sem acento, a seleção, Escape com restauração de foco, alternância para rosca e largura da página. A amostra SVG foi operada por teclado em ambas as direções, com seleção compartilhada entre geometria e lista. Os dois exemplos abriram sem requisições externas ou erros JavaScript.
- As opções de colunas e treemap foram renderizadas em SVG pelo ECharts já instalado. Uma resposta atrasada foi descartada no exemplo de revisão. O exemplo DuckDB reproduziu totais, união, interseção vazia, ranking preservado e rejeição de chave inválida pelo modelo. O Gitleaks do acervo externo terminou sem achados.
- A verificação foi focada no material extraído. As auditorias e medições da aplicação homologada permanecem registradas na [Fase 6.3](fase-6-3.md). O encerramento da Fase 6.4 modifica documentação. A aplicação Web, o Power BI, o pipeline e o snapshot v3 foram preservados.
