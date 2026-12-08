# Diretrizes de design e registro vigente

Este documento orienta a interface do painel de acidentes de trabalho e registra os direcionamentos visuais aprovados e as referências ativas. A silhueta anatômica é o ponto de entrada da análise. Filtros, indicadores e tabelas devem ajudar a interpretar os registros de CAT e a cobertura do recorte. Consulte este guia e as referências locais ao iniciar uma tarefa de interface.

A sequência de desenvolvimento visual e homologação está no [plano diretor](docs/governanca/plano-diretor-visual.md); o início de cada fase depende de direcionamento do usuário.

## Referências locais

As capturas são de terceiros e ficam em `docs/design/referencias/` para consulta neste workspace. A pasta é ignorada pelo Git enquanto os direitos de redistribuição estiverem pendentes. Os caminhos abaixo seguem a ordem dos anexos e servem para localizar os arquivos nas próximas etapas.

| Referência | Caminho local relativo à raiz | Elementos a considerar |
|---|---|---|
| 01 · Painel educacional Knowvio | `docs/design/referencias/01-knowvio-navegacao-modular.png` | Barra lateral com item ativo, controle de recolhimento e grupos hierárquicos. Separação entre navegação e conteúdo. Indicadores de leitura rápida, módulos bem delimitados e filtros próximos dos dados que controlam. A captura mostra o controle de recolhimento. Seu comportamento fica para validar no protótipo. |
| 02 · Painel financeiro Finexy | `docs/design/referencias/02-finexy-barra-compacta.png` | Barra estreita de ícones como referência para o estado recolhido e indicação clara do item ativo. Alinhamentos regulares, respiro entre módulos e contraste de peso visual entre informação principal e detalhes. |
| 03 · Painel de relatórios semanais | `docs/design/referencias/03-relatorios-semanais-hierarquia.png` | Navegação expandida com ícones e rótulos, seção ativa perceptível, títulos que organizam a leitura e padrões repetidos para cartões. Controles próximos da seção à qual se aplicam. |

## Diretrizes do painel

### Direcionamento aprovado em 1º de dezembro de 2026

O usuário escolheu combinar o estilo e a identidade cromática da proposta B refinada com a distribuição analítica da C refinada. Esta orientação substitui a conclusão das três propostas como alternativas independentes; suas páginas permanecem no histórico. A página consolidada, seus detalhes de espaçamento, menu e aplicação dos tokens permanecem experimentais e sujeitos à avaliação visual.

Em ajuste de escopo posterior, o usuário transferiu para a Fase 4.2 expansão e recolhimento, navegação entre páginas, tooltips, estados de seleção, bookmarks e preservação do contexto de filtros. O menu desta fase é estático; os ícones de expansão e filtro foram ocultados para não sugerir ações disponíveis. Os nomes permanecem agrupados no topo do rail e não estão alinhados individualmente aos ícones, limitação registrada para a evolução. A aprovação estética não foi concedida.

Na Fase 4.2.1, o laboratório confirmou expansão/recolhimento com `Doença` (17.605 registros), tooltip e navegação entre páginas experimentais. A seleção permaneceu na origem ao retornar, mas não foi compartilhada com o destino. O usuário encerrou a experimentação e aprovou consolidar o relatório ativo em uma página baseada no menu funcional, chamada `Visão geral`. A homologação técnica dessa página única foi concluída: salvamento, reabertura e atualização completa ocorreram sem erro, e os visuais renderizaram. A revisão independente pós-Desktop não apontou bloqueios. As propostas e páginas experimentais antigas permanecem no histórico Git, nos relatórios e nas capturas. A reconciliação confirmou 624.852 registros no snapshot, dos quais 624.843 têm ocorrência entre janeiro e setembro e 9 em outubro parcial. Páginas analíticas reais e sincronização dos filtros entre elas serão construídas e homologadas na Fase 4.3. Foco, contraste e identidade visual continuam sujeitos à avaliação humana. Consulte o [relatório da Fase 4.2.1](docs/relatorios/fases/fase-4-2-1.md).

Na Fase 4.2.2, quatro cartões e quatro filtros renderizaram no Desktop; foram testados seleção e limpeza nos filtros individuais de tipo, período, CNAE e CBO, além dos contextos período + `Doença` (2.132), CNAE `0011` (1 registro, 1 elegível, zero fora da silhueta) e CNAE `0011` + janeiro (sem registros, mensagens explícitas nos quatro cartões). A seleção anatômica `Mãos` filtrou o ranking a 174.698 registros. O subtítulo de cobertura esclarece que sua leitura ignora a seleção anatômica. O PBIP principal foi salvo, reaberto e atualizado com o snapshot local válido. Uma rodada do Performance Analyzer registrou HTML 279–280 ms, linha nativa 330 ms, Deneb 287 ms e visuais nativos 322–326 ms; sem baseline comparável, não há conclusão de desempenho. Quatro capturas finais estão em `docs/design/capturas/fase-4-2-2-{pagina,filtro,detalhes,cartoes}.png`. A revisão independente não apontou bloqueantes e 32 testes aplicáveis passaram. O rótulo `All`, a rolagem e cenários não testados permanecem como limitações; Gitleaks não encontrou vazamentos no conteúdo preparado. A identidade visual segue experimental, sem aprovação estética. [Relatório da Fase 4.2.2](docs/relatorios/fases/fase-4-2-2.md) · [Documentação dos componentes HTML](docs/design/componentes-html.md).

A navegação deve ser compacta e expansível, com iconografia consistente, áreas acessíveis e identificação da página ativa. Estados ou ações ainda não implementados devem ser documentados, sem representação enganosa. Em decisão de escopo da Fase 4.2.3, o usuário interrompeu as tentativas de criar outra geometria e manteve a representação anatômica original como base. A aparência tridimensional foi retirada dos requisitos obrigatórios; não se deve retomar a criação de manequim nesta fase. O foco é homologar comportamento, mapeamento e integridade analítica da geometria existente. Essa decisão não equivale à aprovação estética definitiva da identidade do painel. O conceito de fundo separa estrutura comum de visuais e controles dinâmicos; sua replicação depende de aprovação. Fontes editáveis e documentação estão em `docs/design/consolidacao/`.

- **Requisitos.** Interface limpa com identidade própria, componentes reutilizáveis e navegação funcional nos estados recolhido e expandido. A silhueta permanece central. Validar as propostas definitivas com o usuário.
- **Preferências.** Aparência de produto digital, página maior que os protótipos anteriores e uso prioritário da área disponível para análise.
- **Navegação lateral retrátil.** Manter as mesmas rotas e a mesma ordem nos dois estados. No recolhido, usar ícones reconhecíveis, nomes acessíveis e dicas textuais. No expandido, mostrar ícone e rótulo. Destacar a página ativa com mais de um sinal visual e preservar o contexto dos filtros ao alternar o menu.
- **Hierarquia visual.** Deixar visíveis o título, o recorte temporal e os filtros ativos. Dar prioridade à silhueta e à informação necessária para interpretá-la. Usar indicadores de apoio e detalhamento tabular quando fizerem avançar a análise. Manter o denominador e a cobertura legíveis junto aos indicadores que dependem deles.
- **Organização modular.** Alinhar módulos por uma mesma grade e repetir margens, alinhamentos e espaçamentos entre páginas. Reunir título, controle e conteúdo de um visual em uma unidade. Distinguir filtros globais de controles locais e preservar área útil para a figura e os dados.
- **Consistência e limpeza.** Definir padrões de títulos, cartões, filtros, tabelas e estados de seleção, foco, ausência de dados e indisponibilidade. Usar rótulos curtos em português e hierarquia tipográfica discreta. Manter contraste e sinais textuais para estados e seleções.
- **Identidade própria.** Usar as capturas como referência de organização e interação. Escolher gráficos, métricas, arranjos e cores com base no objetivo do painel de CAT e nas características dos dados. Criar composições próprias, sem replicar layouts ou paletas das referências.

## Propostas experimentais da Fase 4.1

### Diagnóstico para o refinamento da Fase 4.1.1

A avaliação do usuário identificou aparência convencional, cartões pouco integrados, navegação simplificada, segmentações dominantes e excesso de tabelas. As referências sugerem uma interface composta por módulos, hierarquia tipográfica forte, navegação reconhecível, cores usadas seletivamente e gráficos variados. O Knowvio reúne navegação agrupada, indicadores compactos e controles junto aos módulos; o Finexy combina rail estreito, cartões de diferentes proporções e um acento pontual; o painel semanal reforça agrupamentos, padrões repetidos e controles contextuais. Esses princípios orientam uma solução original para os dados da CAT, sem copiar os layouts ou valores das referências.

Para as experiências desta fase, considere escala de espaçamento coerente, áreas clicáveis e estados de foco, superfícies e bordas consistentes, além de contexto temporal e denominadores visíveis. A identidade, paleta, tipografia, composição e tecnologia anatômica definitivas continuam pendentes de aprovação humana.

Na Fase 4.1, as páginas LAB do relatório `powerbi/CAT 2026.pbip` foram usadas para comparar três direções experimentais, com capturas diretas e teste do filtro de tipo. Elas não representam a estrutura atual do relatório consolidado; os registros permanecem no histórico do Git e nas capturas/documentação. Nenhuma proposta, token, navegação ou dimensão foi aprovada como padrão definitivo. Ver [comparação e limitações](docs/design/propostas-identidade-visual.md).

| Proposta histórica da Fase 4.1 | Direção | Tokens PBIR registrados no protótipo | Composição e navegação registradas no protótipo | Captura Desktop histórica |
|---|---|---|---|---|
| A · Editorial contemporânea | Direção editorial, teal e grafite | Canvas `#F2F4F4`; texto `#20282E`; acento `#087E80`; apoio `#59636B`; superfície `#FFFFFF`; borda `#D8DEDF`; ativo `#006A68` | Faixa lateral estática de 64 px; cabeçalho e navegação textual; três cartões; série mensal, espaço anatômico e quatro tabelas analíticas. | [proposta-a.png](docs/design/capturas/proposta-a.png) |
| B · Segurança industrial | Direção modular, laranja e grafite | Canvas `#F3F1EC`; texto `#202B31`; acento `#F26A21`; apoio `#566168`; superfície `#FFFFFF`; borda `#DED8CF`; destaque `#A84200` | Rail de 64 px e painel textual lateral de 220 px; três cartões; série mensal, espaço anatômico e quatro tabelas analíticas. | [proposta-b.png](docs/design/capturas/proposta-b.png) |
| C · Observatório analítico | Direção analítica, azul | Canvas `#071A2B`; texto `#EAF2F7`; azul de superfície/menu `#102B42`; acento `#44B4D2`; apoio `#AFC4D2`; tabela/superfície branca; borda `#29485E` | Rail estático de 70 px e navegação textual no cabeçalho; série mensal, espaço anatômico, três cartões e quatro tabelas analíticas. | [proposta-c.png](docs/design/capturas/proposta-c.png) |

O registro histórico das três propostas descreve canvas de 1920 × 1200 px e ajuste à largura. Os PBIR então definiam canvas, preenchimentos, bordas e cores por página/visual. A tipografia registrada inclui títulos de 32–36 pt, textos a partir de 16 pt e cartões 40/18 pt; a legibilidade em resoluções usuais permanecia em aberto. Esses valores descrevem protótipos experimentais da Fase 4.1, não a página consolidada nem tokens globais aprovados. Cada protótipo tinha três cartões, uma linha mensal, quatro segmentações e quatro tabelas analíticas. A referência anatômica era provisória, tipográfica e composta por glifos; não representava dados nem permitia seleção. Os menus eram caixas de texto estáticas: não navegavam, não expandiam/recolhiam e não preservavam filtros por interação.

As capturas históricas das propostas mostram o PBIP com dados: **624.843 Registros de CAT**, **84,0% de cobertura da silhueta** e **99.781 registros não elegíveis**. O teste então realizado do filtro de tipo mostrou 17.605 registros com **Doença** selecionada e 624.843 ao limpar o filtro. As capturas foram feitas a 1366 × 720 px, com o relatório em 39% de zoom; textos e tabelas ficavam pequenos nessa escala. Esses registros dizem respeito às propostas anteriores, não homologam a página consolidada. Contraste acessível, foco por teclado, nomes acessíveis, tooltips e comportamento responsivo permanecem sujeitos a validação conforme o escopo vigente. Não inferir conformidade WCAG somente pelos HEX. O projeto foi salvo, fechado e reaberto, e o modelo atualizado por comando TMSL antes dos últimos ajustes textuais das páginas.

### Registro de direcionamento — Fase 4.2.3

O usuário interrompeu a experimentação de outra geometria e manteve a representação anatômica original, sem requisito tridimensional. Depois de avaliar manualmente a versão salva e fazer ajustes no próprio relatório, confirmou que o resultado atual está correto. A fase está encerrada tecnicamente. Esse aceite geral não enumera individualmente os cenários testados. Vistas anterior e posterior da mesma região compartilham uma identidade analítica, sem inferir lateralidade nem duplicar registros. Consulte o [relatório da Fase 4.2.3](docs/relatorios/fases/fase-4-2-3.md) e o [plano diretor](docs/governanca/plano-diretor-visual.md).
### Referência anatômica complementar

A imagem de referência enviada pelo usuário está em `docs/design/referencias/04-manequim-anatomico.jpg`, ignorada pelo Git e fora da exportação documental. Ela registra uma referência visual histórica, mas não é requisito ativo para a Fase 4.2.3. A decisão posterior do usuário é manter a geometria anatômica original do relatório e não prosseguir com novas versões de manequim ou com requisito de aparência tridimensional. Os direitos de redistribuição da imagem não foram verificados; ela não foi embutida nas páginas.

## Geometria anatômica ativa

A geometria anatômica original foi preservada. O usuário avaliou manualmente e confirmou que o resultado atual está correto, após realizar ajustes diretamente no relatório. Essa confirmação aprova o estado visual corrente para esta entrega, sem afirmar que todos os cenários foram testados separadamente. Vistas anterior e posterior que representam a mesma região usam uma identidade analítica única; a fonte não fornece lateralidade para inferir.

Atualize este documento conforme as decisões e validações sejam concluídas. [Contexto e decisões do projeto](docs/projeto.md)

### Referências tipográficas avaliadas — Fase 4.2.3

A implementação pelo Codex propôs na página Visão geral: título principal 32 pt, subtítulo 16 pt, breadcrumb 14 pt, filtros 18/16 pt e eixos/rótulos em geral 14–16 pt. No mapa, rótulos das vistas usam 16 px e a legenda 14 px. Os quatro cartões HTML usam títulos 20 px, valores 46 px, textos complementares 18 px e preenchimento 8 × 18 px. Durante a homologação manual, o usuário fez ajustes diretamente no relatório e confirmou que a versão atual está correta; portanto, esses valores registram a proposta técnica inicial e não necessariamente cada valor final salvo no PBIP. Consulte o relatório da fase para a distinção entre os ajustes implementados e os realizados pelo usuário.

## Página UF — atualização de 04/12/2026

O usuário aprovou visualmente a página geográfica consolidada, incluindo o Shape Map, a paleta Laranja Industrial e a proposta de alternar entre mapa e ranking. Esta aprovação registra a avaliação visual comunicada pelo usuário; não comprova individualmente cada ação, tooltip ou contexto de seleção. A versão consolidada substitui a página UF anterior após backup local verificável e inspeção de dependências. A Visão geral foi preservada. Consulte o [relatório da Fase 4.3.2.1](docs/relatorios/fases/fase-4-3-2-1.md), a [reconciliação independente](docs/pesquisas/fase-4-3-2-1-reconciliacao-uf.md) e a [cartografia IBGE](docs/pesquisas/fase-4-3-2-1-cartografia.md).

A referência cromática do mapa é `#F5E4D7` no menor volume, `#EFC2A3`, `#E99565` e `#E95D28` como tons intermediários, `#983800` no maior volume e `#DED8CF` para ausência de dados; fundo, limites e títulos seguem branco/preto conforme a especificação aprovada. A escala contínua é orientada por registros de CAT. Os tons intermediários são referências da paleta e podem ser interpolados pelo Shape Map conforme as opções suportadas pelo visual.

O vínculo geográfico usa a geometria oficial IBGE 2025. A comparação independente confirmou 27/27 correspondências entre `NomeUFOficial` e os nomes da geometria (`NM_UF`/`name`) após NFC, 27 códigos IBGE únicos e zero UF sem correspondência; a malha contém 15 MultiPolygon e 12 Polygon. Para janeiro–setembro/2026, a referência independente fecha 624.843 registros: 602.404 com UF identificada, 22.439 sem informação geográfica e zero sem correspondência. São Paulo soma 210.843 (33,7434%, aproximadamente 33,7% do total geral). A localização refere-se ao cadastro do empregador, não ao local do acidente. A identidade visual do mapa foi aprovada pelo usuário; filtros combinados, preservação das seleções ao alternar, limpeza de seleção cruzada, tooltips e estados sem correspondência devem ser descritos como testes manuais pendentes enquanto não houver evidência individual.

Em 04/12/2026 foi definida uma arquitetura inicial de três páginas: `Visão geral`, `UF` e `Metodologia e fontes`. Naquele momento, a terceira página ainda era futura. A consolidação aprovada em 05/12/2026 está registrada na seção “Arquitetura vigente e página Metodologia”. A arquitetura histórica de oito páginas continua preservada apenas como histórico.


## Design System reutilizável — Fase 4.2.4

A referência corrente é o PBIP aprovado, com canvas 1920 × 1200; a extração das posições e estilos está no [inventário ativo](docs/design/fase-4-2-4/inventario-ativo.md). O [catálogo estruturado](docs/design/fase-4-2-4/paleta-sistema.json) distingue valores encontrados de estados herdados ou não definidos. Não converter automaticamente unidades PBIR `D`, CSS px e fontes Vega.

O [tema JSON experimental](docs/design/fase-4-2-4/tema-power-bi-experimental.json) é separado e não foi aplicado: seus `dataColors` são proposta e podem substituir cores herdadas dos gráficos. Testá-lo primeiro em cópia. Formatação nativa, CSS dos cartões HTML, SVG e Vega/Deneb têm fontes próprias; o tema não as controla integralmente. A escala anatômica continua dinâmica na especificação ativa.

O [background base editável](docs/design/fase-4-2-4/backgrounds/README.md) preserva o menu e as superfícies como objetos do relatório. A composição específica da Visão geral permanece nos visuais, evitando duplicação. Para construir páginas futuras, siga o [guia prático](docs/design/fase-4-2-4/guia-de-paginas.md); nenhuma página foi adicionada nesta fase. Os SVGs atuais registrados diferem da prancha histórica, como documentado no inventário. Contraste, foco, acessibilidade e aplicação efetiva dos novos recursos exigem validação própria.

### Fase 4.3.1 — Anatomia

A página Anatomia foi uma implementação experimental não aprovada e foi retirada do relatório ativo durante a consolidação manual. Seu relatório permanece como histórico, sem homologação da proposta. Consulte o [relatório](docs/relatorios/fases/fase-4-3-1.md).

### Exploração QHD — Fase 4.3.1.1

A proposta integrada em 2560 × 1440 foi avaliada e não aprovada; sua página foi retirada do relatório ativo. A visão geral manual em 1920 × 1200 é agora a referência aceita pelo usuário. Os registros QHD permanecem apenas no histórico e no relatório da fase. [Relatório](docs/relatorios/fases/fase-4-3-1-1.md).

## Referência vigente — Visão geral manual consolidada

Em 03/12/2026, o usuário considerou aceitável a versão salva da página única `Visão geral`, reconstruída manualmente em 1920 × 1200. Esta composição manual é a referência atual e substitui as propostas experimentais de Anatomia e QHD, que não foram aprovadas e foram retiradas do relatório ativo. O usuário conduz a composição visual; o Codex apoia medidas, componentes e validações. A aceitação geral da aparência atual não documenta individualmente cada cenário de interação.

O menu atual mantém o rail recolhido de 116 × 1200 px e o painel expandido de 442 × 1200 px, com quatro segmentadores integrados: período (`DimCalendario[AnoMes]`), tipo (`DimTipoAcidente[Rotulo]`), atividade econômica (`DimCNAE[AtividadeExibicao]`) e ocupação (`DimCBO[OcupacaoExibicao]`). Os SVGs de navegação, filtros, menu e tendência têm caixas de 65 × 65 px e preservam seus viewBoxes e traçados. O ícone de filtros é branco. A expansão e o recolhimento usam bookmarks configurados com `suppressData=true`, para não capturar/restaurar dados. Estes valores descrevem a referência corrente; não são uma norma global aprovada de Design System. Ver [inventário atual](docs/design/fase-4-2-4/inventario-ativo.md).

As propostas anteriores de Anatomia e Visão geral QHD foram encerradas sem aprovação. A página QHD e a Anatomia experimental foram removidas na consolidação; os experimentos permanecem registrados em relatórios e backups locais. A arquitetura complementar de páginas continua suspensa para decisão posterior.

## Arquitetura vigente e página Metodologia — 05/12/2026

O relatório aprovado contém três páginas, nesta ordem: `Visão geral`, `UF` e `Metodologia e fontes`. A página de Metodologia foi aprovada pelo usuário no estado atualmente salvo, inclusive após ajustes manuais feitos diretamente no relatório. A aprovação do estado geral não registra individualmente cada interação como testada. Esta consolidação não inicia a Fase 5.

Na página `Metodologia e fontes`, quatro cartões superiores HTML seguem a grade e o espaçamento da página `Visão geral`, mantendo seus valores e medidas. Os subtítulos finais de versão, como “Snapshot v3”, foram removidos desses cartões e dos cartões de qualidade. O texto “Do dado público à análise” é uma caixa de texto separada; cada uma das seis etapas é um visual HTML independente, sem a borda branca ao redor. A tipografia das etapas segue a decisão específica do usuário: identificadores 16 px, títulos 20 px e descrições 22 px. Esses tamanhos registram esta composição e não estabelecem tokens globais para todo o relatório.

Os quatro cartões de qualidade permanecem individuais e preservam os conteúdos, ressalvas e medidas de apresentação aprovados. Os quatro blocos inferiores — composição B, limitações analíticas, glossário e fontes oficiais — são compostos com elementos nativos do Power BI, em duas colunas e duas linhas; os botões de fonte mantêm os endereços oficiais. A distribuição completa, as dimensões observadas e a separação entre HTML e elementos nativos estão no [inventário atualizado](docs/design/fase-4-2-4/inventario-ativo.md) e no [relatório da Fase 4.3.3](docs/relatorios/fases/fase-4-3-3.md).

## Segmentadores de período e barra de filtros — 07/12/2026

Os segmentadores de período no menu das páginas `Visão geral` e `UF` usam `DimCalendario[Mes]`, cuja origem gera os nomes completos em `pt-BR` e cuja ordenação por `DimCalendario[MesNumero]` mantém janeiro–setembro em sequência cronológica. O filtro de página continua usando `DimCalendario[AnoMes]` e os nove valores de `2026-01` a `2026-09`, preservando a janela analítica homologada. O modo Dropdown e a seleção múltipla existente foram mantidos.

A barra `HTML | Filtros aplicados` é reutilizada nas duas páginas. Para o período, apresenta o nome completo do mês quando há uma única seleção e a quantidade quando há múltiplos meses; o período-base de janeiro–setembro/2026 continua distinto de seleções adicionais. Os gráficos mensais permanecem vinculados a `AnoMes`. Não houve alteração de medidas de negócio, relações de datas ou filtros de outras dimensões. Em 07/12/2026, o usuário reportou a homologação manual dos dois segmentadores e da barra nas duas páginas. Essa confirmação não discrimina cenários individuais; o Desktop não foi automatizado pelo Codex nesta entrega. Consulte o [inventário atualizado](docs/design/fase-4-2-4/inventario-ativo.md) e o [relatório da Fase 4.3.4](docs/relatorios/fases/fase-4-3-4.md).

## Tooltip geográfica e geometria simplificada — Fase 5.2, 07/12/2026

O tooltip do Shape Map da página `UF` inclui o nome de `RegiaoBrasileira` por meio da medida textual de apresentação `FatoCAT[Região brasileira]`. A documentação da Microsoft orienta adicionar campos e medidas no espaço de Tooltips e consultar o valor ao passar o cursor ([tooltips visuais](https://learn.microsoft.com/en-us/power-bi/visuals/power-bi-visualization-visual-tooltips)). O percentual existente continua usando o denominador que remove apenas os filtros de `DimUFEmpregador`, incluindo registros sem informação geográfica; a contagem e a paleta não foram modificadas. A vinculação estrutural precisa ser conferida visualmente no Desktop.

A geometria simplificada está aplicada ao recurso ativo referenciado por `report.json`, preservando 27 códigos, nomes/regiões, arcos compartilhados e 1.034 anéis. A geometria IBGE original foi preservada em `powerbi/recuperacao-fase-5-2/` para restauração e possível uso futuro na versão Web; o candidato permanece em `powerbi/candidatos-fase-5-2/`. A documentação da Microsoft confirma que Shape Map aceita TopoJSON e que o formato codifica topologia compartilhando limites ([Shape Map](https://learn.microsoft.com/en-us/power-bi/visuals/power-bi-shape-map)). Em 07/12/2026, o usuário reportou homologação manual do PBIP após a promoção e confirmou o funcionamento do relatório. Essa aprovação geral não enumera cenários individuais de gradiente, contornos, hover ou alternância mapa/ranking. A comparação e os limites constam no [relatório da Fase 5.2](docs/relatorios/fases/fase-5-2.md).

## Encerramento da versão Power BI — 07/12/2026

O relatório definitivo tem as páginas Visão geral, UF e Metodologia e fontes. A geometria simplificada ativa é estruturalmente idêntica à candidata compacta; o arquivo ativo, formatado, ocupa 33.365.511 bytes, enquanto a candidata compacta ocupa 6.464.905 bytes. A redução de tamanho do recurso ativo frente à geometria original é 16,47%. Não há medição comparável de desempenho. O inventário, a referência analítica para a futura versão Web e o roadmap preliminar estão no [relatório final da Fase 5.3](docs/relatorios/fases/fase-5-3.md).

## CAT 2026 Web — direção definitiva · 08/12/2026

O usuário aprovou manualmente a interface premium, os refinamentos e a Metodologia ampliada. A rota principal contém Visão geral, Observatório, Análises e Metodologia. As três páginas analíticas compartilham os filtros e apresentam agregados do mesmo snapshot. A Metodologia mantém um contexto documental fixo. O cabeçalho compacto e o menu lateral orientam a navegação.

A implementação adota Inter, superfícies claras quentes, contraste em grafite, acentos e gradientes laranja, cartões arredondados e sombras suaves. Os controles segmentados alternam vistas dentro dos módulos. Anatomia e UF combinam formas selecionáveis e rankings. O perfil demográfico combina quatro cartões de sexo e barras etárias. CNAE e CBO usam descrições conciliadas e busca por descrição ou código. Os detalhes completos estão disponíveis em tooltips. Os estilos vigentes estão em `web/premium/style.css` e `web/premium/methodology.css`.

A [proposta integrada](docs/relatorios/fases/fase-6-2-2.md) registra as referências visuais. A [consolidação](docs/relatorios/fases/fase-6-2-3.md) registra os experimentos retirados e o checkpoint de recuperação.

Na Fase 6.3, o usuário reportou a homologação manual da versão definitiva. As correções verificadas no encerramento concentram-se no foco do atalho para o conteúdo principal e no contraste do texto sobre o gradiente do cartão Registros de CAT. As evidências incluem cinco resoluções, navegação por teclado, movimento reduzido e texto completo de classificações. [Homologação Web](docs/relatorios/fases/fase-6-3.md)

O acervo da Fase 6.4 registra os tokens efetivamente usados, guias para remontar layouts e componentes, exemplos com dados fictícios e a evolução de A, B e C até o mockup aprovado. [Inventário e proveniência](docs/relatorios/fases/fase-6-4.md)
