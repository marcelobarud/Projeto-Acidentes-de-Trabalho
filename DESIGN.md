# Diretrizes preliminares de design

Este documento orienta a futura interface do painel de acidentes de trabalho. A silhueta anatômica é o ponto de entrada da análise. Filtros, indicadores e tabelas devem ajudar a interpretar os registros de CAT e a cobertura do recorte. Consulte este guia e as referências locais ao iniciar uma tarefa de interface.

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

A navegação deve ser compacta e expansível, com iconografia consistente, áreas acessíveis e identificação da página ativa. Estados ou ações ainda não implementados devem ser documentados, sem representação enganosa. A anatomia permanece bidimensional, com aparência tridimensional como objetivo futuro. O conceito de fundo separa estrutura comum de visuais e controles dinâmicos; sua replicação depende de aprovação. Fontes editáveis e documentação estão em `docs/design/consolidacao/`.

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

### Referência anatômica complementar

A referência enviada pelo usuário está em `docs/design/referencias/04-manequim-anatomico.jpg`, ignorada pelo Git e fora da exportação documental. Ela serve somente para avaliar proporções, volume aparente, iluminação e acabamento neutro. Os direitos de redistribuição não foram verificados. O placeholder das propostas A/B/C é próprio, baseado em texto e glifos; a referência não foi embutida nas páginas.

## Proposta anatômica para validar depois

### Representação anatômica

Na Fase 4.2, desenvolver uma representação tecnicamente bidimensional com aparência tridimensional: volume aparente, iluminação e sombreamento suave, como um manequim humano neutro, sem detalhes faciais, com proporções naturais e acabamento clean. Considerar vistas frontal e dorsal, preservando a segmentação anatômica, a interação com os demais visuais e a aplicação dinâmica de cores por região. Uma representação bilateral compartilha a contagem da região, sem inventar lateralidade.

Avaliar SVG estilizado, imagem-base com sobreposição de regiões, Deneb, HTML Content ou outra solução adequada; tecnologia e geometria permanecem abertas. Rotação e renderização 3D real não são requisitos. Uma eventual imagem de referência serve apenas para orientar a aparência e deve permanecer junto às referências locais, fora do Git e do ZIP documental enquanto seus direitos de redistribuição não forem verificados. A paleta permanece experimental.

Como ponto de partida experimental, testar uma página de 1920 × 1200 px, barra recolhida de 56 a 72 px, barra expandida de 220 a 250 px, tema claro, cartões discretos e ícones simples. Avaliar Deneb, HTML Content, SVG e visuais nativos conforme licença, desempenho, acessibilidade, interação e publicação. Validar a geometria anatômica em etapa visual própria.

Prototipar os estados recolhido e expandido em uma tela, verificar foco e legibilidade e medir o espaço que sobra para os visuais. Comparar a experiência com painel lateral sobreposto e com espaço reservado. No Power BI, testar marcadores caso sirvam para alternar a visibilidade do menu sem alterar as seleções e os filtros. Paleta, tipografia, dimensões, composição de páginas e componentes definitivos ficam em aberto para validação humana.

Atualize este documento à medida que essas propostas forem testadas e aprovadas. [Contexto e decisões do projeto](docs/projeto.md)
