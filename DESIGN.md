# Diretrizes preliminares de design

Este documento orienta a futura interface do painel de acidentes de trabalho. A silhueta anatômica é o ponto de entrada da análise. Filtros, indicadores e tabelas devem ajudar a interpretar os registros de CAT e a cobertura do recorte. Consulte este guia e as referências locais ao iniciar uma tarefa de interface.

## Referências locais

As capturas são de terceiros e ficam em `docs/design/referencias/` para consulta neste workspace. A pasta é ignorada pelo Git enquanto os direitos de redistribuição estiverem pendentes. Os caminhos abaixo seguem a ordem dos anexos e servem para localizar os arquivos nas próximas etapas.

| Referência | Caminho local relativo à raiz | Elementos a considerar |
|---|---|---|
| 01 · Painel educacional Knowvio | `docs/design/referencias/01-knowvio-navegacao-modular.png` | Barra lateral com item ativo, controle de recolhimento e grupos hierárquicos. Separação entre navegação e conteúdo. Indicadores de leitura rápida, módulos bem delimitados e filtros próximos dos dados que controlam. A captura mostra o controle de recolhimento. Seu comportamento fica para validar no protótipo. |
| 02 · Painel financeiro Finexy | `docs/design/referencias/02-finexy-barra-compacta.png` | Barra estreita de ícones como referência para o estado recolhido e indicação clara do item ativo. Alinhamentos regulares, respiro entre módulos e contraste de peso visual entre informação principal e detalhes. |
| 03 · Painel de relatórios semanais | `docs/design/referencias/03-relatorios-semanais-hierarquia.png` | Navegação expandida com ícones e rótulos, seção ativa perceptível, títulos que organizam a leitura e padrões repetidos para cartões. Controles próximos da seção à qual se aplicam. |

## Diretrizes do painel

- **Requisitos.** Interface limpa com identidade própria, componentes reutilizáveis e navegação funcional nos estados recolhido e expandido. A silhueta permanece central. Validar as propostas definitivas com o usuário.
- **Preferências.** Aparência de produto digital, página maior que os protótipos anteriores e uso prioritário da área disponível para análise.
- **Navegação lateral retrátil.** Manter as mesmas rotas e a mesma ordem nos dois estados. No recolhido, usar ícones reconhecíveis, nomes acessíveis e dicas textuais. No expandido, mostrar ícone e rótulo. Destacar a página ativa com mais de um sinal visual e preservar o contexto dos filtros ao alternar o menu.
- **Hierarquia visual.** Deixar visíveis o título, o recorte temporal e os filtros ativos. Dar prioridade à silhueta e à informação necessária para interpretá-la. Usar indicadores de apoio e detalhamento tabular quando fizerem avançar a análise. Manter o denominador e a cobertura legíveis junto aos indicadores que dependem deles.
- **Organização modular.** Alinhar módulos por uma mesma grade e repetir margens, alinhamentos e espaçamentos entre páginas. Reunir título, controle e conteúdo de um visual em uma unidade. Distinguir filtros globais de controles locais e preservar área útil para a figura e os dados.
- **Consistência e limpeza.** Definir padrões de títulos, cartões, filtros, tabelas e estados de seleção, foco, ausência de dados e indisponibilidade. Usar rótulos curtos em português e hierarquia tipográfica discreta. Manter contraste e sinais textuais para estados e seleções.
- **Identidade própria.** Usar as capturas como referência de organização e interação. Escolher gráficos, métricas, arranjos e cores com base no objetivo do painel de CAT e nas características dos dados. Criar composições próprias, sem replicar layouts ou paletas das referências.

## Propostas experimentais da Fase 4.1

As páginas LAB no relatório `powerbi/CAT 2026.pbip` registram três direções experimentais para comparação, com capturas diretas e teste do filtro de tipo. Nenhuma proposta, token, navegação ou dimensão está aprovada como padrão definitivo. Ver [comparação e limitações](docs/design/propostas-identidade-visual.md).

| Proposta | Direção | Tokens PBIR experimentais | Composição e navegação experimental | Captura Desktop |
|---|---|---|---|---|
| A · Editorial contemporânea | Direção editorial, teal e grafite | Canvas `#F2F4F4`; texto `#20282E`; acento `#087E80`; apoio `#59636B`; superfície `#FFFFFF`; borda `#D8DEDF`; ativo `#006A68` | Faixa lateral estática de 64 px; cabeçalho e navegação textual; três cartões; série mensal, espaço anatômico e quatro tabelas analíticas. | [proposta-a.png](docs/design/capturas/proposta-a.png) |
| B · Segurança industrial | Direção modular, laranja e grafite | Canvas `#F3F1EC`; texto `#202B31`; acento `#F26A21`; apoio `#566168`; superfície `#FFFFFF`; borda `#DED8CF`; destaque `#A84200` | Rail de 64 px e painel textual lateral de 220 px; três cartões; série mensal, espaço anatômico e quatro tabelas analíticas. | [proposta-b.png](docs/design/capturas/proposta-b.png) |
| C · Observatório analítico | Direção analítica, azul | Canvas `#071A2B`; texto `#EAF2F7`; azul de superfície/menu `#102B42`; acento `#44B4D2`; apoio `#AFC4D2`; tabela/superfície branca; borda `#29485E` | Rail estático de 70 px e navegação textual no cabeçalho; série mensal, espaço anatômico, três cartões e quatro tabelas analíticas. | [proposta-c.png](docs/design/capturas/proposta-c.png) |

As três páginas declaram 1920 × 1200 px e ajuste à largura. Os PBIR definem canvas, preenchimentos, bordas e cores por página/visual. A tipografia registrada inclui títulos de 32–36 pt, textos a partir de 16 pt e cartões 40/18 pt; conferir escala no Desktop, pois sua legibilidade em resoluções usuais ainda é questão aberta. Esses valores descrevem protótipos experimentais, não tokens globais aprovados. Cada página tem três cartões, uma linha mensal, quatro segmentações e quatro tabelas analíticas. A referência anatômica é provisória, tipográfica e composta por glifos; não representa dados nem permite seleção. Menus são caixas de texto estáticas: não navegam, não expandem/recolhem e não preservam filtros por interação.

As três capturas mostram o PBIP com dados: **624.843 Registros de CAT**, **84,0% de cobertura da silhueta** e **99.781 registros não elegíveis**. O teste do filtro de tipo mostrou 17.605 registros com **Doença** selecionada e 624.843 ao limpar o filtro. As capturas foram feitas a 1366 × 720 px, com o relatório em 39% de zoom; textos e tabelas ficam pequenos nessa escala e a legibilidade em resoluções convencionais permanece limitada. Contraste acessível, foco por teclado, nomes acessíveis, tooltips, comportamento responsivo e interação do menu permanecem pendentes. Não inferir conformidade WCAG somente pelos HEX. O projeto foi salvo, fechado e reaberto, e o modelo atualizado por comando TMSL antes dos últimos ajustes textuais das páginas.

### Referência anatômica complementar

A referência enviada pelo usuário está em `docs/design/referencias/04-manequim-anatomico.jpg`, ignorada pelo Git e fora da exportação documental. Ela serve somente para avaliar proporções, volume aparente, iluminação e acabamento neutro. Os direitos de redistribuição não foram verificados. O placeholder das propostas A/B/C é próprio, baseado em texto e glifos; a referência não foi embutida nas páginas.

## Proposta anatômica para validar depois

### Representação anatômica

Na Fase 4.2, desenvolver uma representação tecnicamente bidimensional com aparência tridimensional: volume aparente, iluminação e sombreamento suave, como um manequim humano neutro, sem detalhes faciais, com proporções naturais e acabamento clean. Considerar vistas frontal e dorsal, preservando a segmentação anatômica, a interação com os demais visuais e a aplicação dinâmica de cores por região. Uma representação bilateral compartilha a contagem da região, sem inventar lateralidade.

Avaliar SVG estilizado, imagem-base com sobreposição de regiões, Deneb, HTML Content ou outra solução adequada; tecnologia e geometria permanecem abertas. Rotação e renderização 3D real não são requisitos. Uma eventual imagem de referência serve apenas para orientar a aparência e deve permanecer junto às referências locais, fora do Git e do ZIP documental enquanto seus direitos de redistribuição não forem verificados. A paleta permanece experimental.

Como ponto de partida experimental, testar uma página de 1920 × 1200 px, barra recolhida de 56 a 72 px, barra expandida de 220 a 250 px, tema claro, cartões discretos e ícones simples. Avaliar Deneb, HTML Content, SVG e visuais nativos conforme licença, desempenho, acessibilidade, interação e publicação. Validar a geometria anatômica em etapa visual própria.

Prototipar os estados recolhido e expandido em uma tela, verificar foco e legibilidade e medir o espaço que sobra para os visuais. Comparar a experiência com painel lateral sobreposto e com espaço reservado. No Power BI, testar marcadores caso sirvam para alternar a visibilidade do menu sem alterar as seleções e os filtros. Paleta, tipografia, dimensões, composição de páginas e componentes definitivos ficam em aberto para validação humana.

Atualize este documento à medida que essas propostas forem testadas e aprovadas. [Contexto e decisões do projeto](docs/projeto.md)
