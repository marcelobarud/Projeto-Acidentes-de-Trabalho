# Fase 4.1 — propostas experimentais de identidade visual

## Diagnóstico para a Fase 4.1.1

O usuário considerou as versões abaixo excessivamente convencionais: cartões isolados, quatro segmentações tradicionais em linha, menu textual, predomínio de tabelas e integração visual insuficiente. A organização modular e o tamanho das páginas foram aproveitados como pontos de partida, sem aprovação de identidade definitiva.

| Referência local | Características observadas | Oportunidade de refinamento |
|---|---|---|
| Knowvio | Menu lateral agrupado, cartões compactos, série temporal e controle junto ao conteúdo. | Agrupar navegação e controles e criar módulos mais coesos. |
| Finexy | Rail compacto, hierarquia forte, cartões de tamanhos variados e acento cromático pontual. | Variar proporções e hierarquia, sem reproduzir finanças, paleta ou layout. |
| Relatórios semanais | Navegação identificável, indicadores com pequenos gráficos e variedade de painéis analíticos. | Combinar série, distribuição e ranking com propósito analítico e reduzir tabelas. |

A referência anatômica mostra apenas uma vista frontal neutra, com volume e iluminação difusa; a vista dorsal deve ser concebida e validada separadamente. Nenhuma das imagens de terceiros é redistribuída com o projeto.

### Alternativas tecnológicas consideradas

Segmentações e gráficos nativos oferecem integração e manutenção simples, embora exijam atenção ao acabamento e à legibilidade. [Deneb](https://deneb.guide/enterprise) permite compor gráficos em Vega/Vega-Lite e é distribuído sob licença MIT; sua edição AppSource é certificada, mas uma especificação própria ainda exige manutenção e teste de renderização e interação. SVG é apropriado para geometria bidimensional sem interação automática e depende de validação de suporte e acessibilidade. [HTML Content](https://html-content.com/enterprise) oferece edições com restrições distintas: a Secure sanitiza conteúdo e a Regular tem permissões mais amplas. Não é necessário introduzir dependência paga; tampouco se deve presumir que certificação resolve adequação analítica ou visual. A [Microsoft documenta requisitos e limitações para publicação na Web](https://learn.microsoft.com/en-us/power-bi/collaborate-share/service-publish-to-web); a compatibilidade concreta das escolhas deverá ser testada antes de qualquer publicação autorizada.

**Estado:** estrutura PBIR revisada; as três capturas diretas foram geradas e inspecionadas. As identidades seguem experimentais; nenhuma foi aprovada como padrão.

## Relatório, modelo e conteúdo comparável

O relatório `powerbi/CAT 2026.pbip` apresenta as páginas `lab_proposta_a`, `lab_proposta_b` e `lab_proposta_c` (Proposta A · Editorial contemporânea; Proposta B · Segurança industrial; Proposta C · Observatório analítico). Todas declaram 1920 × 1200 px e `FitToWidth`, e referenciam o mesmo modelo semântico `../CAT 2026.SemanticModel`. A página **Início** permanece separada.

Cada proposta usa as medidas existentes em três cartões: **Registros de CAT**, **Cobertura da silhueta** e **Registros não elegíveis à silhueta**. As três incluem uma linha mensal de `DimCalendario[AnoMes]` por `Registros de CAT`; quatro segmentações para mês, tipo de acidente, atividade econômica (CNAE) e ocupação (CBO); e quatro tabelas com Regiões do corpo (`DimAnatomia[grupo_anatomico]`), Tipo de acidente, Atividades · CNAE e Ocupações · CBO, contadas por `Registros de CAT`. O filtro de página limita ocorrência a jan–set/2026. Não há campo de status nas tabelas.

O placeholder anatômico provisório é composto por texto e glifos, identificado como provisório e sem interação ou lateralidade. Não mostra dados e não substitui a visualização anatômica funcional prevista para outra fase. Os menus também são textboxes estáticos e não navegam.

## Proposta A · Editorial contemporânea

- **Dimensão e composição:** 1920 × 1200 px, ajuste à largura; rail à esquerda de 64 px; cabeçalho e faixa textual de navegação; quatro segmentações em y=260; três cartões em y=400; linha mensal e placeholder ao lado em y=565; quatro tabelas em y=840, com larguras iguais de 435 px e espaçamento regular.
- **Cores PBIR:** canvas `#F2F4F4`; texto `#20282E`; acento `#087E80`; apoio `#59636B`; superfície `#FFFFFF`; borda `#D8DEDF`; teal adicional `#006A68`.
- **Tipografia e cartões:** Segoe UI; textos a partir de 16 pt e títulos até 36 pt; valor do cartão em 40 pt, título em 18 pt; superfície branca, borda de 1 px com raio 12 px.
- **Recomendação técnica:** comparar a composição horizontal e a área de quatro tabelas na escala Ajustar à página. A faixa que menciona estados do menu não os implementa.

## Proposta B · Segurança industrial

- **Dimensão e composição:** 1920 × 1200 px, ajuste à largura; rail estático de 64 px e painel textual lateral de 220 px; cabeçalho; três cartões em y=218; quatro segmentações em y=350; linha mensal e placeholder ao lado em y=490; quatro tabelas em y=840, cada uma com 383 px de largura.
- **Cores PBIR:** canvas `#F3F1EC`; texto `#202B31`; acento `#F26A21`; apoio `#566168`; superfície `#FFFFFF`; borda `#DED8CF`; tom adicional `#A84200`.
- **Tipografia e cartões:** Segoe UI; títulos entre 32 e 36 pt, textos a partir de 16 pt; valor do cartão em 40 pt e título em 18 pt; containers com superfície e borda por visual.
- **Recomendação técnica:** avaliar o espaço analítico reservado após o painel lateral. O menu declara 232 px em seu texto, enquanto a caixa visível tem 220 px; essa diferença deve ser reconciliada antes de qualquer interação funcional.

## Proposta C · Observatório analítico

- **Dimensão e composição:** 1920 × 1200 px, ajuste à largura; rail estático de 70 px; faixa textual de navegação no cabeçalho; quatro segmentações em y=210; linha mensal e placeholder ao lado em y=360; três cartões em y=742; quatro tabelas em y=900, cada uma com 410 px de largura.
- **Cores PBIR:** canvas `#071A2B`; texto `#EAF2F7`; azul de superfície/menu `#102B42`; acento `#44B4D2`; apoio `#AFC4D2`; superfícies das tabelas e dos gráficos `#FFFFFF`; borda `#29485E`.
- **Tipografia e cartões:** Segoe UI; títulos entre 32 e 36 pt, textos a partir de 16 pt; valor do cartão em 40 pt e título em 18 pt; bordas definidas por visual.
- **Recomendação técnica:** conferir legibilidade de quatro tabelas em uma tela escura ajustada à página. A faixa textual sugere expansão do menu, mas o rail não expande nem recolhe.

## Navegação, componentes e acessibilidade

Os três menus são representações estáticas em textboxes, sem links, tooltips ou estados interativos; não preservam filtros por navegação e não têm expansão/recolhimento funcional. Embora estejam especificados como possibilidade geral, ainda não foram homologados nomes acessíveis, foco/ordem por teclado ou operação assistiva.

As páginas usam visuais nativos: textboxes, segmentações, cartões, gráfico de linha e tabelas. Os PBIR definem fundos de página, superfície e bordas por visual. Cartões usam valor de 40 pt e título de 18 pt; títulos gerais aparecem especificados entre 32 e 36 pt e há textos de 16 pt. A legibilidade em monitor convencional e nas escalas Ajustar à página e Tamanho real continua sendo uma limitação a avaliar.

A definição estrutural não substitui medição de contraste no render final. Cores, tipografia, componentes e dimensões são tokens experimentais, sem aprovação de identidade definitiva. Bordas, raios e estados de foco/seleção precisam de revisão de acessibilidade e consistência no Power BI Desktop.

O grid é uma composição livre de quatro colunas nas tabelas; os espaçamentos e margens são específicos de cada página, e não uma escala global aprovada. As superfícies claras e bordas discretas substituem sombras marcantes. Estados vazios e selecionados, ícones consistentes e sombras não têm especificação definitiva; o controle nativo apresenta seus próprios estados e precisa de testes. As cores e medidas acima constituem os tokens preliminares, ainda sem tema JSON global, pois o tema do relatório é compartilhado.

Para o conteúdo comparável, cartões, segmentações, linhas e tabelas nativos reduzem dependências e manutenção. Deneb pode ser avaliado para a representação anatômica e interações futuras; SVG é candidato a geometria bidimensional e exige avaliação de acessibilidade e manutenção. HTML Content e outros visuais externos exigiriam análise de licença, segurança e publicação antes de uso. Formas e botões nativos com marcadores são candidatos para navegação; nenhum desses recursos resolve automaticamente a preservação de filtros ou a acessibilidade, que deverão ser testadas na etapa correspondente.

## Homologação e evidências

As três capturas reais do PBIP principal foram geradas e inspecionadas:

- **Proposta A:** [captura Desktop](capturas/proposta-a.png)
- **Proposta B:** [captura Desktop](capturas/proposta-b.png)
- **Proposta C:** [captura Desktop](capturas/proposta-c.png)

Cada captura tem 1366 × 720 px e mostra o Power BI Desktop com zoom de 39%. As páginas exibem os mesmos resultados reais: **624.843 Registros de CAT**, **84,0% de cobertura da silhueta** e **99.781 registros não elegíveis**. O teste do filtro de tipo reportado pelo orquestrador mostrou `Registros de CAT` em **17.605** com **Doença** selecionada e **624.843** após limpar o filtro.

As capturas documentam a aparência do projeto carregado e permitem revisar a composição. A 39% de zoom, especialmente tabelas, filtros e rótulos apresentam texto pequeno; não se deve tratar esse enquadramento como evidência de legibilidade confortável em monitores convencionais. As coordenadas PBIR não indicam sobreposição entre os visuais, mas isso não valida escalas distintas ou operação assistiva. O projeto foi salvo, fechado e reaberto; a atualização completa via TMSL após reabertura ocorreu antes dos últimos ajustes textuais, sem mudanças posteriores no modelo. Somente o filtro de tipo foi testado funcionalmente; mês, CNAE e CBO tiveram seus vínculos verificados estruturalmente.

A revisão independente reportou uma varredura estrutural posterior sem interseções nem visuais fora do canvas e sem pares de contraste abaixo de 4,5:1 entre textos/títulos explicitamente definidos. A análise não cobriu textos e ícones internos de visuais nativos, estados abertos do menu, escala ou truncamento; não substitui capturas nem inspeção visual final.

A referência `docs/design/referencias/04-manequim-anatomico.jpg` foi mantida localmente para proporções, volume aparente, luz e acabamento neutro. Não foi embutida no relatório. Direitos de redistribuição não foram verificados; a imagem permanece fora do Git e do ZIP documental.

## Decisão e próximo passo

Manter A, B e C como propostas para avaliação humana, sem escolher uma identidade vencedora ou consolidar tema global. As capturas foram feitas em condições equivalentes; verificar legibilidade em outras escalas e resolver o rótulo/largura do menu B. Repetir a atualização pela interface após os últimos ajustes e testar os demais filtros. A decisão visual final pertence ao usuário. Esta comparação não autoriza avançar automaticamente para a Fase 4.2.
