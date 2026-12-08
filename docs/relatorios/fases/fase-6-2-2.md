# Fase 6.2.2 — Reconstrução visual da aplicação Web

**Data** 08/12/2026 · **Estado** identidade visual aprovada pelo usuário. Refinamentos disponíveis em `/premium/`.

A implementação segue o briefing recuperado no chat de apoio. O mockup **Laboratório CAT** orientou a composição das seis análises, a hierarquia e o acabamento. A captura **Finexy** orientou a compactação dos controles, as superfícies claras e a navegação em cápsulas. [Instruções de execução](../../../web/README.md)

| Página | Entrega |
|---|---|
| **Visão geral** | Cabeçalho flutuante, barra de atalhos de seção, quatro filtros, chips e quatro indicadores. Grade com anatomia, UF, CNAE/CBO, composição por tipo, evolução e perfil demográfico. |
| **Observatório** | Espaço ampliado para mapa de UF cadastral, ranking, seleção de qualquer UF e evolução temporal no mesmo recorte. |
| **Análises** | Anatomia e ranking de regiões, atividades e ocupações com ranking ou treemap, composição por tipo e perfil por idade ou sexo. |
| **Metodologia** | Unidade, período, denominadores, ausências, fontes e acesso às implementações anteriores. |

O cabeçalho abre páginas e a barra lateral leva às seções da página ativa. O recorte permanece em memória ao navegar. O painel da raiz e o laboratório anterior ficam acessíveis e mantêm estados próprios. O dashboard usa contagens e participações derivadas da publicação homologada.

## Sistema visual

| Elemento | Implementação |
|---|---|
| Tipografia | Inter Variable 4.1 local, algarismos tabulares, título e indicadores de até 44 px e títulos de módulos de 18–20 px em desktop. [Licença SIL OFL 1.1](https://github.com/rsms/inter/blob/v4.1/LICENSE.txt) |
| Superfícies | Fundo #F2EEEB com luz radial, cartões branco a branco aquecido, trilhas #EAE5E1, texto #211C19 e cantos de 20–22 px. Sombras ambientais e bordas claras. |
| Acentos | Laranja industrial #E95D28, luz #FFB774, foco #983800 e cápsulas ativas em grafite. Acento petróleo no perfil. O cartão principal tem gradiente aquecido e uma onda ornamental sem significado temporal. |
| Visualizações | Gradientes por segmento no SVG anatômico, malha IBGE reaproveitada, rosca CSS, barras e treemap ECharts. As vistas anterior e posterior aplicam a mesma escala aos grupos. |
| Movimento | Transições breves após consulta, contornos para foco e seleção, abertura dos filtros e destaque de valores. CSS e ECharts respeitam a preferência por movimento reduzido. |

Além dos anexos, a implementação aproveita padrões de seleção da **Glide Select** e de revelação e troca de valor da **Transitions.dev**, já avaliados no projeto. Os efeitos são próprios. O conjunto de pacotes permanece o mesmo. A fonte Inter e o aviso de licença são os recursos externos acrescentados. [Inventário da Fase 6.0](../../../web/direcao-visual.md)

## Consultas e filtros

O endpoint adicional `POST /api/premium` usa os CSVs originais do snapshot v3. Uma instrução parametrizada agrega as seis análises em uma leitura da fato, sem materialização persistente. A rota `/api/analysis` e seu modelo de resposta foram preservados.

- Seleções múltiplas dentro de um controle formam uma união. Diferentes controles se intersectam. A seleção em anatomia, UF, CNAE, CBO ou rosca preserva as categorias comparáveis no módulo de origem. Os denominadores correspondentes são retornados pela API.
- A UF é cadastral do empregador. Ausências permanecem na base percentual. Vistas anatômicas compartilham a chave de grupo. A cobertura retira a própria seleção anatômica.
- O calendário mantém a janela de ocorrência homologada. O acumulado soma os meses incluídos no recorte. Idade e sexo mantêm as categorias da publicação, inclusive ausentes e indeterminadas.
- CNAE/CBO usam descrições oficiais quando disponíveis. A nova consulta cancela a entrega da requisição anterior ao navegador e descarta respostas obsoletas. A consulta DuckDB em execução pode terminar no servidor.

## Verificações e avaliação

O build TypeScript/Vite e os dez testes Python passaram. Os resultados conferidos incluem 624.843 registros, 525.062 elegíveis, 99.781 fora da silhueta, 210.843 para São Paulo, 22.439 sem UF, 56.402 para CNAE 8610 e 589 para Mãos + Doença. No Edge, foram verificados os módulos, a persistência dos filtros nas páginas, navegação por teclado, busca CNAE, alternância temporal, seleção no mapa e limpeza.

O cotejo com o mockup verificou a hierarquia do cabeçalho, título e filtros, os quatro indicadores e as duas linhas analíticas. A anatomia mantém o contorno do projeto e simula volume com gradientes vetoriais. As capturas completas da visão geral em 1440 × 900, 1920 × 1080, 2560 × 1440 e largura de 390 px, além de capturas dos componentes, ficam em `web/.local/`.

Na rodada exploratória do Edge, a primeira resposta da rota integrada após o build informou 827 ms de consulta. As 17 seguintes tiveram mediana de 441 ms e faixa de 275–518 ms, incluindo cenários com e sem filtros. A medição é do SQL no servidor, com seis módulos, sem controle de cache. A mediana de 279 ms da Fase 6.1 continua como evidência do recorte anterior, com carga e roteiro diferentes. [Medições da Fase 6.1](fase-6-1.md)

## Refinamentos após a aprovação visual

A interface premium recebeu a marca **CAT 2026** com a tipografia, o ícone e o acento cromático existentes. O perfil passou a mostrar permanentemente os quatro cartões por sexo ao lado do gráfico etário. As contagens e participações continuam vinculadas ao recorte.

Segmentadores, filtros ativos, rankings e treemaps usam os mesmos rótulos deriváveis das dimensões oficiais. O endpoint `GET /api/premium/metadata` fornece as descrições para os controles e a busca considera também os códigos. As seleções e consultas preservam as chaves da publicação. Descrições longas podem ser abreviadas na visualização e ficam completas no tooltip. Os casos sem informação, sem correspondência e com marcador CBO permanecem identificados.
