# Fase 6.2.1 — Exploração criativa da interface Web

**Data** 08/12/2026 · **Estado** três propostas disponíveis para avaliação visual.

A avaliação do usuário considerou a fundação da Fase 6.1 promissora e a composição visual insuficiente como referência definitiva. O painel funcional continua na raiz. O laboratório fica em `/lab/`, com rotas por parâmetro e navegação que mantém o mesmo recorte ativo durante a troca entre propostas. Os resultados técnicos e de desempenho da Fase 6.1 continuam registrados no [relatório da fase](fase-6-1.md).

## Três propostas

| Proposta | Conceito, visualizações e interação | Vantagem e limite |
|---|---|---|
| **A · Editorial analítica** | Capa assimétrica com título serifado, total e silhueta interativa em placa escura. A leitura continua por capítulos de evolução mensal e de lesões ou agentes. A série de área tem escala a partir de zero e seleção por mês. Um inspetor mostra contagem e participações da região anatômica em foco. | A hierarquia favorece leitura e apresentação de uma descoberta por vez. A leitura completa exige rolagem, com menos domínios simultâneos. A série e os rankings editoriais apresentam referências fixas. |
| **B · Dashboard modular** | Grade clara com indicadores contextuais, mosaico proporcional CNAE, rosca de tipos, anatomia e barras de idade. O mosaico aplica filtro cruzado e oferece lista expansível com valores. A alternância CNAE/CBO muda o conteúdo do módulo. A legenda da rosca aciona filtros de tipo. | Favorece comparação simultânea e oferece painel mais denso. O mosaico inclui até oito categorias da ordenação e as já selecionadas com contagem. Para áreas pequenas, a lista oferece leitura mais precisa. Ocupações, composição por tipo e demografia aparecem como referências fixas. |
| **C · Observatório de dados** | Atlas cadastral em grafite, mapa estadual no centro e inspetor de UF com contagem e participação. Alterna ranking de estados e regiões. Na sequência, calendário de volume em heatmap com seleção mensal e desenho anatômico com consulta ao vivo. | Favorece exploração territorial e foco em uma entidade. A leitura tem dois contextos lado a lado: geografia e calendário de referência, anatomia filtrável. A seleção de UF atualiza o inspetor dentro do atlas. |

## Referências que influenciaram a implementação

Além do [inventário da Fase 6.0](../../../web/direcao-visual.md), foram consultadas prévias locais e aplicados princípios de composição, hierarquia e interação.

| Origem | Aplicação |
|---|---|
| UI Catalogue · **Atlas Defense AI Network Landing Page**, prévia `01M4ZE8R8MWX0F1743X600J6JN` | Em A, manchete serifada alinhada a painel técnico independente. Em C, coordenar cartografia, enquadramento em grade e inspetor de texto. |
| UI Catalogue · **Employee Analytics Dashboard UI Animation**, prévia `01M4ZS33H1965SC9EZXA219VKB`, e **Stripe Radar**, tela 320 | Em B, leitura a partir de indicadores e módulos alinhados. A grade foi recomposta para dar protagonismo ao mosaico e à composição por tipo. |
| UI Catalogue · **Dark Mode Habit Tracker Mobile App Animation**, prévia `01M5NZBXFG893H21V2DYN9N8F2` | Em C, células temporais de intensidade com rótulo e valor, organizadas em ordem cronológica. |
| Referências do projeto · **Relatórios semanais**, **Knowvio** e contornos do Deneb | Matriz temporal como detalhe em C, controles próximos dos dados em B e anatomia com as chaves e o desenho homologados tecnicamente. [DESIGN.md](../../../DESIGN.md) |
| **Glide Select** e **Transitions.dev** | Contorno e fundo no estado selecionado em B/C, painel lateral revelado em todas as propostas e mudança breve de valor quando os indicadores atualizam. Os valores finais são apresentados assim que chegam. [Glide Select](https://reactbits.dev/micro/glide-select) · [Panel reveal, Tabs sliding e Number subtle change](https://transitions.dev/library.html) |

As prévias e o código externo serviram de referência conceitual. O laboratório usa React, TypeScript, CSS e SVG já disponíveis no projeto, sem dependências adicionais. O atlas adapta a malha IBGE 2025 em TopoJSON para caminhos SVG simplificados, com simplificação por arco compartilhado, projeção e arredondamento para a escala da interface. As 27 UFs foram preservadas. A base cartográfica é atribuída na interface. [Proveniência e licença da malha](../../pesquisas/fase-4-3-2-1-cartografia.md)

## Cobertura analítica e evolução após o aceite

| Domínio | No laboratório | Para responder ao recorte ativo |
|---|---|---|
| Contagem, cobertura, anatomia e CNAE | API e regras existentes. Indicadores, silhueta e mosaico identificados como consulta ao vivo. | Aprofundar rankings e opções de detalhamento conforme o design escolhido. |
| Série mensal e calendário | Nove valores reconciliados. Selecionar mês altera o filtro dos componentes ao vivo. | Agregar por mês preservando o contexto e explicitar meses completos e comparação temporal. |
| UF e região cadastral | 27 contagens, cinco regiões e ausências reconciliadas. Inspetor e alternância locais, com denominador incluindo ausências. | Agregar por UF e região com os filtros e reconstruir o denominador que retira somente a dimensão geográfica. |
| Tipos, CBO e idade | Composição por tipo, cinco CBOs e faixas etárias de referência. | Agregar contagem, ranking e disponibilidades por dimensão no contexto filtrado. |
| Agentes e natureza | Duas distribuições marginais de cinco categorias na A. | Consultas de ranking filtrável. Um Sankey exigiria pares de categorias em uma mesma linha e regras explícitas de leitura. As margens atuais são insuficientes. |

Os valores fixos estão identificados junto a cada visual e foram extraídos das [reconciliações de indicadores](../../pesquisas/fase-4-3-1-1-reconciliacao.md) e [geografia](../../pesquisas/fase-4-3-2-1-reconciliacao-uf.md). As vistas anterior e posterior compartilham a mesma chave anatômica. Uma distribuição esquerda/direita exigiria validação de lateralidade na fonte.

## Conferência no navegador

O build inclui duas entradas estáticas. O Edge abriu as três propostas no servidor local e confirmou a renderização em 1.440 × 900 px e ausência de rolagem horizontal em 390 px. As capturas de página inteira foram revisadas e estão disponíveis em `web/.local/`. A conferência incluiu foco por teclado na silhueta, Mãos, Mãos + Doença (589), persistência ao trocar de proposta, mosaico CNAE 8610 (56.402), alternância CBO, mudança de UF, ranking de regiões e retorno ao painel funcional (624.843). O mapa teve as 27 feições dentro da área SVG. As capturas usam movimento reduzido. Esta verificação é pontual e a avaliação visual definitiva cabe ao usuário.
